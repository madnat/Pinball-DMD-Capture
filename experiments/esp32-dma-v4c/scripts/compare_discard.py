#!/usr/bin/env python3
"""Six alternating connected-idle trials; read-only by default; live always finishes OFF."""
import argparse,csv,hashlib,json,re,signal,subprocess,sys
from pathlib import Path
from types import SimpleNamespace
from power_compare import Tasmota,trial,utc,finish_off,free_port,fields
from analyse_descriptor_log import analyse
ROOT=Path(__file__).resolve().parents[1]
ENV='ttgo_tdisplay_dmd_replica_discard_compare'
TRIAL_PLAN=[(v,n) for n in range(1,4) for v in ('CONTROL','DISCARD_FIRST')]

def blocker(result):
    if result.get('panic'):return 'startup/runtime panic'
    if result.get('outcome')=='INCOMPLETE' or result.get('interrupted'):return result.get('error','incomplete prerequisite')
    fatal=result.get('fatal','').lower()
    if any(s in fatal for s in ('ownership','descriptor mismatch','publication prohibited')):return 'unsafe ownership/publication: '+fatal
    if result.get('outcome')=='FATAL' and not result.get('core1_aligned'):return 'terminal failure before verified ALIGNED'
    return None

def decode_panic(raw,elf):
    text=raw.read_text(errors='replace');addresses=[]
    for line in text.splitlines():
        addresses+=re.findall(r'\bPC\s*:\s*(0x[0-9a-fA-F]{8})(?![0-9a-fA-F])',line)
        if 'Backtrace:' in line:addresses+=re.findall(r'(0x[0-9a-fA-F]{8}):0x[0-9a-fA-F]{8}',line)
    addresses=list(dict.fromkeys(addresses))
    report='Matching ELF '+str(elf)+'\n'
    if addresses:
        result=subprocess.run(['/Users/michaellewis/.platformio/packages/toolchain-xtensa-esp32/bin/xtensa-esp32-elf-addr2line','-pfiaC','-e',str(elf),*addresses],capture_output=True,text=True,check=True)
        report+=result.stdout
    else:report+='No complete PC/backtrace addresses captured.\n'
    report+='\nReset markers:\n'+'\n'.join(s for s in text.splitlines() if 'rst:' in s or 'resetReason=' in s or 'Rebooting' in s)+'\n'
    raw.with_suffix('.decode.txt').write_text(report)
    return str(raw.with_suffix('.decode.txt'))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--live',action='store_true');p.add_argument('--upload',action='store_true')
    p.add_argument('--output',type=Path,required=True);p.add_argument('--elf',type=Path,required=True)
    p.add_argument('--off-seconds',type=float,default=30)
    args=p.parse_args()
    if not 30<=args.off_seconds<=300:p.error('OFF interval must be 30..300 s')
    args.output.mkdir(parents=True,exist_ok=False)
    summary=dict(started=utc(),live=args.live,initial_state='UNKNOWN',final_policy='OFF',plan=TRIAL_PLAN,trials=[],elf=str(args.elf),elf_sha256=hashlib.sha256(args.elf.read_bytes()).hexdigest())
    with (args.output/'relay-events.jsonl').open('x') as events:
        def record(event):events.write(json.dumps(event)+'\n');events.flush()
        relay=Tasmota('192.0.2.1',record)
        try:
            summary['initial_state']=relay.query();print('INITIAL_RELAY '+summary['initial_state'],flush=True)
            if not args.live:print('DRY RUN: queries only; no switching/serial/reset/upload. Plan='+str(TRIAL_PLAN),flush=True)
            else:
                if args.upload:
                    from serial.tools.list_ports import comports
                    from upload import verify_device
                    verify_device('/dev/cu.usbserial-02073BE4',comports());free_port('/dev/cu.usbserial-02073BE4')
                    relay.set('OFF')
                    with (args.output/'upload.log').open('x') as log:
                        result=subprocess.run([sys.executable,'scripts/upload.py','--environment',ENV,'--port','/dev/cu.usbserial-02073BE4','--confirm-upload'],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
                    if result.returncode:raise RuntimeError(f'Upload exit {result.returncode}; see upload.log')
                    print('UPLOAD_SUCCESS',flush=True)
                for variant,number in TRIAL_PLAN:
                    label=variant+str(number)
                    config=SimpleNamespace(port='/dev/cu.usbserial-02073BE4',ready_timeout=90,off_seconds=args.off_seconds,signal_timeout=60,align_timeout=30,observe_seconds=30,variant=variant,label=label,observe_after_accepted=True)
                    result=trial(relay,args.output,'C',number,config);result['variant']=variant;result['label']=label
                    raw=Path(result['log']);text=raw.read_text(errors='replace')
                    descriptor=analyse(text);raw.with_suffix('.descriptors.json').write_text(json.dumps(descriptor,indent=2)+'\n')
                    result['descriptor_verified']=descriptor['verified']
                    result['validation_faults']=[s for s in text.splitlines() if 'CONT EVENT kind=VALIDATION_FAULT ' in s]
                    result['discard_summary']=next((fields(s) for s in text.splitlines() if s.startswith('DISCARD SUMMARY ')),{})
                    if result['panic']:result['panic_decode']=decode_panic(raw,args.elf)
                    raw.with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
                    summary['trials'].append(result)
                    reason=blocker(result)
                    if not reason and (not descriptor['verified'] or not result['discard_summary']):reason='Required descriptor/discard telemetry missing'
                    (args.output/'results.json').write_text(json.dumps(summary,indent=2)+'\n')
                    if reason:summary['blocked']=label+': '+reason;print('BATCH_STOP '+summary['blocked'],flush=True);break
        except BaseException as error:
            summary['error']=repr(error);print('BATCH_ERROR '+repr(error),flush=True)
        finally:
            try:
                summary['final_state']=finish_off(relay) if args.live else relay.query()
                summary['final_verified']=True
            except BaseException as error:summary['final_state']='UNKNOWN';summary['final_error']=repr(error)
            summary['finished']=utc();(args.output/'results.json').write_text(json.dumps(summary,indent=2)+'\n')
            columns=['label','variant','outcome','failing_transaction','callback_entry_us','task_observation_us','worst_handover_us','accepted_refreshes','grayscale_frames','capture_errors','discard_summary','log']
            with (args.output/'results.csv').open('w') as output:
                writer=csv.DictWriter(output,fieldnames=columns,extrasaction='ignore');writer.writeheader();writer.writerows(summary['trials'])
            print('FINAL_RELAY '+summary['final_state'],flush=True)
    return 1 if summary.get('error') or summary.get('blocked') or not summary.get('final_verified') else 0
if __name__=='__main__':
    def interrupted(signum,frame):raise KeyboardInterrupt(f'signal {signum}')
    signal.signal(signal.SIGTERM,interrupted)
    raise SystemExit(main())
