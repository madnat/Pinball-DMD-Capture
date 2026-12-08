#!/usr/bin/env python3
"""Fish Tales OFF-only startup observation; dry-run default; never sends Power ON."""
import argparse,hashlib,json,re,signal,subprocess,sys,time
from pathlib import Path
from power_compare import Capture,Tasmota,finish_off,free_port,utc
from upload import verify_device
ROOT=Path(__file__).resolve().parents[1]
ENV='ttgo_tdisplay_dmd_replica_startup_gpio'
TOOL='/Users/michaellewis/.platformio/packages/toolchain-xtensa-esp32/bin/xtensa-esp32-elf-addr2line'

def is_panic(line):
    return any(s in line for s in ('Guru Meditation','watchdog','task_wdt:','Interrupt wdt','Brownout'))

def decode(raw,elf):
    text=raw.read_text(errors='replace');addresses=[]
    for line in text.splitlines():
        addresses+=re.findall(r'\b(?:PC|EPC\d)\s*:\s*(0x[0-9a-fA-F]{8})(?![0-9a-fA-F])',line)
        if 'Backtrace:' in line:addresses+=re.findall(r'(0x[0-9a-fA-F]{8}):0x[0-9a-fA-F]{8}',line)
    addresses=[a for a in dict.fromkeys(addresses) if int(a,16)!=0]
    digest=hashlib.sha256(elf.read_bytes()).hexdigest()
    printed=re.findall(r'ELF file SHA256:\s*([0-9a-fA-F]+)',text)
    matched=all(digest.startswith(value.lower()) for value in printed) if printed else None
    report=f'Matching ELF: {elf}\nSHA-256: {digest}\nPrinted ELF hashes: {printed}\nMatched: {matched}\n'
    if addresses:report+=subprocess.run([TOOL,'-pfiaC','-e',str(elf),*addresses],capture_output=True,text=True,check=True).stdout
    report+='\nReset markers:\n'+'\n'.join(s for s in text.splitlines() if 'rst:' in s or 'resetReason=' in s or 'Rebooting' in s)+'\n'
    raw.with_suffix('.decode.txt').write_text(report)
    return dict(addresses=addresses,elf_hash_matches=matched,decode=str(raw.with_suffix('.decode.txt')))

def observe(relay,directory,number,args,off_since):
    from serial.tools.list_ports import comports
    verify_device(args.port,comports());free_port(args.port)
    if relay.query()!='OFF':raise RuntimeError('OFF prerequisite lost')
    elapsed=time.monotonic()-off_since
    if elapsed<30:raise RuntimeError('Confirmed OFF interval shorter than 30 s')
    stamp=time.strftime('%Y%m%d_%H%M%S')
    path=directory/f'startup{number}_{stamp}.txt'
    capture=Capture(path,args.port)
    old=relay.record;relay.record=lambda event:(old(event),capture.note(event))
    result=dict(trial=number,started=utc(),log=str(path),confirmed_off_seconds=elapsed,reset='explicit RTS/EN; GPIO0/DTR inactive',outcome='INCOMPLETE',panic=False)
    print(f'STARTUP_TRIAL {number} raw={path}',flush=True)
    try:
        capture.start();deadline=time.monotonic()+30
        boot=False;selected=False;startup=False;diagnostic=False;reset_markers=0
        while time.monotonic()<deadline:
            item=capture.poll()
            if not item:continue
            _,line=item
            if is_panic(line):
                result['panic']=True;result['outcome']='PANIC';result['panic_detected_at']=utc();break
            if 'rst:' in line:
                reset_markers+=1;boot=True
                if reset_markers>1:result['outcome']='UNEXPECTED_REBOOT';break
            startup |= boot and '01 setup entered; Serial ready' in line
            diagnostic |= boot and 'GPIO_DIAG enabled:' in line
            if boot and line.startswith('POWER_COMPARE SELECT:') and not selected:
                capture.serial.write(b'C');capture.serial.flush();selected=True
                capture.note(dict(kind='SELECT_NETWORK',mode='C',at=utc(),monotonic=time.monotonic()))
            if 'kind=SIGNAL_RETURN ' in line or 'kind=ALIGNED ' in line:
                result['error']='Unexpected source signal while machine verified OFF';break
        else:
            result['outcome']='NO_PANIC_OBSERVED' if startup and diagnostic and selected else 'INCOMPLETE'
            if result['outcome']=='INCOMPLETE':result['error']='Fresh boot/startup/diagnostic/selection unverified'
        if result['panic'] or result['outcome']=='UNEXPECTED_REBOOT':
            # Fixed bound from first detection. Never reset/reselect after automatic reboot.
            result['terminal_drain_seconds']=15
            end=time.monotonic()+15
            while time.monotonic()<end:capture.poll()
    except (Exception,KeyboardInterrupt) as error:
        result['error']=repr(error);result['outcome']='INCOMPLETE'
    finally:
        relay.record=old;result['port_closed']=capture.close()
        raw=path.read_bytes() if path.exists() else b'';text=raw.decode(errors='replace')
        result.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),serial_error=capture.error,finished=utc(),reset_markers=[s for s in text.splitlines() if 'rst:' in s or 'resetReason=' in s],network_status=[s for s in text.splitlines() if s.startswith('WS STATUS ')],stages=[s for s in text.splitlines() if s.startswith('GPIO_STAGE ')])
        if result['panic']:result.update(decode(path,args.elf))
        if capture.error or not result['port_closed']:result['outcome']='INCOMPLETE'
        path.with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
    print('STARTUP_RESULT '+json.dumps(result),flush=True)
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--live',action='store_true');p.add_argument('--upload',action='store_true')
    p.add_argument('--output',type=Path,required=True);p.add_argument('--elf',type=Path,required=True)
    p.add_argument('--port',default='/dev/cu.usbserial-02073BE4');args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    summary=dict(started=utc(),initial_state='UNKNOWN',final_policy='OFF',trials=[],live=args.live)
    with (args.output/'relay-events.jsonl').open('x') as eventfile:
        def record(event):eventfile.write(json.dumps(event)+'\n');eventfile.flush()
        relay=Tasmota('192.0.2.1',record)
        try:
            summary['initial_state']=relay.query();print('INITIAL_RELAY '+summary['initial_state'],flush=True)
            if not args.live:print('DRY RUN: query only; no switching/serial/reset/upload',flush=True)
            else:
                relay.set('OFF');off_since=time.monotonic();summary['off_confirmed_at']=utc()
                print('OFF verified; waiting >=30 s before upload/reset',flush=True)
                while time.monotonic()-off_since<30:time.sleep(max(0,min(1,30-(time.monotonic()-off_since))))
                if relay.query()!='OFF':raise RuntimeError('OFF not maintained')
                if args.upload:
                    from serial.tools.list_ports import comports
                    verify_device(args.port,comports());free_port(args.port)
                    summary['upload_off_seconds']=time.monotonic()-off_since
                    with (args.output/'upload.log').open('x') as log:
                        upload=subprocess.run([sys.executable,'scripts/upload.py','--environment',ENV,'--port',args.port,'--confirm-upload'],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
                    if upload.returncode:raise RuntimeError(f'Upload exit {upload.returncode}')
                    print('UPLOAD_SUCCESS',flush=True)
                for number in range(1,4):
                    result=observe(relay,args.output,number,args,off_since);summary['trials'].append(result)
                    (args.output/'results.json').write_text(json.dumps(summary,indent=2)+'\n')
                    if result['outcome']!='NO_PANIC_OBSERVED':summary['stopped_on']=number;break
        except BaseException as error:summary['error']=repr(error);print('BATCH_ERROR '+repr(error),flush=True)
        finally:
            try:summary['final_state']=finish_off(relay) if args.live else relay.query();summary['final_verified']=True
            except BaseException as error:summary['final_state']='UNKNOWN';summary['final_error']=repr(error)
            summary['finished']=utc();(args.output/'results.json').write_text(json.dumps(summary,indent=2)+'\n')
            print('FINAL_RELAY '+summary['final_state'],flush=True)
    return 1 if summary.get('error') or not summary.get('final_verified') else 0
if __name__=='__main__':
    def interrupted(signum,frame):raise KeyboardInterrupt(f'signal {signum}')
    signal.signal(signal.SIGTERM,interrupted)
    raise SystemExit(main())
