#!/usr/bin/env python3
"""Verified Tasmota power-on comparison; default is a read-only dry run."""
import argparse
import csv
from datetime import datetime
import hashlib
import json
from pathlib import Path
import queue
import re
import signal
import subprocess
import threading
import time
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
PORT = '/dev/cu.usbserial-02073BE4'


def utc():
    return datetime.now().astimezone().isoformat()


class RelayError(RuntimeError):
    pass


class Tasmota:
    def __init__(self, address, record=lambda event: None, request=None):
        self.address, self.record, self.request = address, record, request or self._curl

    def _curl(self, command):
        url = f'http://{self.address}/cm?cmnd={quote(command, safe="")}'
        response = subprocess.run(['curl', '--silent', '--show-error', '--fail',
                                   '--connect-timeout', '5', '--max-time', '10', url],
                                  capture_output=True, text=True, timeout=12)
        if response.returncode:
            raise RelayError(f'curl exit {response.returncode}: {response.stderr.strip()}')
        return json.loads(response.stdout)

    def command(self, command):
        event = dict(kind='RELAY', command=command, started=utc(), monotonic=time.monotonic())
        try:
            response = self.request(command)
            event['response'] = response
            return response
        except Exception as error:
            event['error'] = str(error)
            raise RelayError(str(error)) from error
        finally:
            event['finished'] = utc()
            event['finished_monotonic'] = time.monotonic()
            self.record(event)

    def query(self):
        response = self.command('Power')
        state = response.get('POWER')
        if state not in ('ON', 'OFF'):
            raise RelayError(f'Unverifiable relay response: {response!r}')
        return state

    def set(self, state):
        if state not in ('ON', 'OFF'):
            raise ValueError('Only explicit ON or OFF permitted')
        # Never retry a write on an ambiguous response. Always query independently.
        try:
            self.command(f'Power {state}')
        except RelayError:
            pass
        actual = self.query()
        if actual != state:
            raise RelayError(f'Relay requested {state}; fresh readback is {actual}; stopping')
        return time.monotonic()


def fields(line):
    return dict(re.findall(r'(\w+)=([^\s]+)', line))


def summarize(text):
    lines = text.splitlines()
    statuses = [fields(s) for s in lines if s.startswith('CONT STATUS ')]
    first = next((s for s in lines if s.startswith('CONT FIRST_HANDOVER ')), '')
    failure = next((s for s in lines if s.startswith('CONT HANDOVER_FAIL ')), '')
    timing = fields(failure or first)
    cpu = int(timing.get('cyclesPerUs', 240))
    start = int(timing.get('deadlineStartCycle', 0))
    def offset(name):
        if timing.get('callbackSeen') == '0' and name == 'callbackEntryCycle':
            return None
        return ((int(timing[name])-start) % (2**32))/cpu if name in timing else None
    last = statuses[-1] if statuses else {}
    phase = [fields(s) for s in lines if s.startswith('WS PHASE_MAX ')]
    worst_cycles = max((int(v) for p in phase for k,v in p.items() if k.endswith('Cycles')), default=0)
    fatal = next((s for s in lines if s.startswith('CONT FATAL ')), '')
    panic = any(s in text for s in ('Guru Meditation', 'Task watchdog', 'task_wdt:', 'Interrupt wdt', 'Brownout'))
    events = {}
    for line in lines:
        if line.startswith('CONT EVENT '):
            event = fields(line)
            events.setdefault(event.get('kind'), line)
    return dict(failing_transaction=timing.get('transaction') if failure else None,
                callback_entry_us=offset('callbackEntryCycle'),
                task_observation_us=offset('generationSampleCycle'),
                worst_handover_us=max(worst_cycles/cpu, float(last.get('maxReopen',0))),
                accepted_refreshes=int(last.get('frames',0)), grayscale_frames=int(last.get('gray',0)),
                capture_errors=int(last.get('Errors',0)), fatal=fatal, panic=panic,
                first_handover=first, handover_failure=failure, last_status=last,
                core1_signal_return=events.get('SIGNAL_RETURN'), core1_aligned=events.get('ALIGNED'),
                first_accepted_refresh_core1=first if 'outcome=PASS' in first else None,
                core1_fatal=events.get('FATAL'))


class Capture:
    def __init__(self, path, port):
        from serial import Serial
        self.path, self.stop, self.lines = path, threading.Event(), queue.Queue()
        self.serial = Serial(port=None, baudrate=115200, timeout=.1, write_timeout=.5, exclusive=True)
        self.serial.port = port
        self.serial.dtr = self.serial.rts = False
        self.error = None
        self.text = ''
        self.events = path.with_suffix('.events.jsonl').open('x')
        self.started = utc()

    def start(self):
        self.output = self.path.open('xb')
        self.serial.open()
        self.thread = threading.Thread(target=self.read, daemon=True)
        self.thread.start()
        self.note(dict(kind='RESET', at=utc(), monotonic=time.monotonic(), method='RTS/EN; DTR inactive'))
        self.serial.rts = True
        try:
            time.sleep(.1)
        finally:
            self.serial.rts = False

    def note(self, event):
        self.events.write(json.dumps(event)+'\n')
        self.events.flush()

    def read(self):
        pending = b''
        try:
            while not self.stop.is_set():
                chunk = self.serial.read(min(65536, max(1,self.serial.in_waiting)))
                if not chunk:
                    continue
                self.output.write(chunk)
                self.output.flush()
                pending += chunk
                while b'\n' in pending:
                    raw, pending = pending.split(b'\n',1)
                    line = raw.decode(errors='replace').rstrip('\r')
                    self.lines.put((time.monotonic(),utc(),line))
        except Exception as error:
            self.error = repr(error)

    def poll(self):
        try:
            at,stamp,line = self.lines.get(timeout=.1)
        except queue.Empty:
            if self.error:
                raise RuntimeError(self.error)
            return None
        self.text += line+'\n'
        self.note(dict(kind='SERIAL', received=stamp, monotonic=at, line=line))
        if line.startswith(('POWER_COMPARE','CONT EVENT','CONT FIRST_HANDOVER','CONT HANDOVER_FAIL','CONT FATAL','DISCARD')):
            print(line,flush=True)
        return at,line

    def close(self):
        self.stop.set()
        if hasattr(self,'thread'):
            self.thread.join(2)
        self.serial.close()
        if hasattr(self,'output'):
            self.output.close()
        while not self.lines.empty():
            self.poll()
        self.events.close()
        return not self.serial.is_open


def drain_terminal(capture, seconds=15.0, clock=time.monotonic):
    """Keep the UART reader alive for panic/backtrace output without resetting."""
    deadline = clock()+seconds
    while clock()<deadline:
        capture.poll()


def free_port(port):
    aliases = [port,'/dev/cu.SLAB_USBtoUART','/dev/tty.usbserial-02073BE4','/dev/tty.SLAB_USBtoUART']
    response = subprocess.run(['lsof',*aliases], capture_output=True,text=True,timeout=5)
    if response.returncode != 1 or response.stdout.strip():
        raise RuntimeError('Serial port not verified free: '+response.stdout+response.stderr)


def variant_command(variant):
    if variant not in ('CONTROL','DISCARD_FIRST'):
        raise ValueError('Unknown discard variant')
    return 'C' if variant=='CONTROL' else 'D'


def finish_off(relay):
    relay.set('OFF')
    final=relay.query()
    if final!='OFF':raise RelayError('Final OFF not verified')
    return final


def trial(relay, directory, mode, number, args):
    from serial.tools.list_ports import comports
    from upload import verify_device
    verify_device(args.port, comports()); free_port(args.port)
    off_since = relay.set('OFF')
    stamp = datetime.now().astimezone().strftime('%Y%m%d_%H%M%S_%f%z')
    label=getattr(args,'label',f'{mode}{number}')
    path = directory/f'{label}_{stamp}.txt'
    capture = Capture(path,args.port)
    old_record = relay.record
    relay.record = lambda e: (old_record(e),capture.note(e))
    result = dict(mode=mode,trial=number,log=str(path),started=utc(),outcome='INCOMPLETE',off_confirmed_monotonic=off_since)
    print(f'TRIAL {mode}{number} raw={path}',flush=True)
    try:
        capture.start()
        deadline = time.monotonic()+args.ready_timeout
        selected = False; waiting = False; network = False; lcd = False; startup = False; ws_status = None
        expected_variant=getattr(args,'variant',None);variant_ready=not expected_variant
        if expected_variant:result['variant']=expected_variant
        while time.monotonic()<deadline:
            item = capture.poll()
            if item:
                _,line = item
                startup |= '01 setup entered; Serial ready' in line
                lcd |= 'DMD REPLICA enabled: LCD=OFF;' in line
                if line.startswith('POWER_COMPARE SELECT:') and not selected:
                    command=variant_command(expected_variant) if expected_variant else mode
                    capture.serial.write(command.encode()); capture.serial.flush(); selected=True
                    capture.note(dict(kind='SELECT_MODE',mode=mode,at=utc(),monotonic=time.monotonic()))
                if expected_variant and line.startswith(f'DISCARD_COMPARE variant={expected_variant} '):
                    variant_ready=True;result['variant_evidence']=line
                waiting |= 'kind=WAITING_STARTUP ' in line
                if line.startswith(f'POWER_COMPARE selected={mode} '):
                    network = True
                    result['mode_evidence'] = line
                if line.startswith('WS STATUS '):
                    ws_status = fields(line)
                    result['network_evidence'] = line
                if any(s in line for s in ('CONT FATAL','Guru Meditation','watchdog','task_wdt:', 'kind=SIGNAL_RETURN','kind=ALIGNED')):
                    raise RuntimeError('Unexpected activity/fatal during OFF readiness: '+line)
            state_ok = ws_status and ws_status.get('wifi')==('0' if mode=='A' else '1') and ws_status.get('ready')==('1' if mode=='C' else '0') and (mode=='C' or ws_status.get('attempts')=='0')
            if startup and lcd and waiting and network and variant_ready and state_ok and time.monotonic()-off_since>=args.off_seconds:
                break
        else:
            raise RuntimeError('Readiness timeout: fresh startup/WAITING/LCD/network state not all verified')
        # Freshly verify OFF immediately before the single ON write.
        if relay.query()!='OFF':
            raise RelayError('Machine not OFF immediately before ON')
        result['off_interval_seconds'] = time.monotonic()-off_since
        result['power_on_command_at'] = utc()
        relay.set('ON')
        result['power_on_verified_at'] = utc()
        signal_deadline = time.monotonic()+args.signal_timeout
        signal_at = aligned_at = accepted_at = None
        while True:
            item = capture.poll()
            if item:
                at,line=item
                if 'kind=SIGNAL_RETURN ' in line and signal_at is None:
                    signal_at=at; result['signal_return_received_at']=utc()
                if 'kind=ALIGNED ' in line and aligned_at is None:
                    aligned_at=at; result['aligned_received_at']=utc()
                if line.startswith('CONT FIRST_HANDOVER ') and 'outcome=PASS ' in line and accepted_at is None:
                    accepted_at=at;result['first_accepted_received_at']=utc()
                if line.startswith('CONT FATAL ') or any(s in line for s in ('Guru Meditation','watchdog','task_wdt:', 'Interrupt wdt')):
                    result['outcome']='FATAL'; break
            now=time.monotonic()
            origin=accepted_at if getattr(args,'observe_after_accepted',False) else aligned_at
            if origin and now-origin>=args.observe_seconds:
                result['outcome']='OBSERVED'; break
            if signal_at is None and now>=signal_deadline:
                raise RuntimeError('Signal return timeout after verified ON')
            if getattr(args,'observe_after_accepted',False) and aligned_at and accepted_at is None and now-aligned_at>=args.align_timeout:
                raise RuntimeError('First accepted refresh timeout after ALIGNED')
            if signal_at and aligned_at is None and now-signal_at>=args.align_timeout:
                raise RuntimeError('Alignment timeout after SIGNAL_RETURN')
        # Keep bytes through terminal counters/backtrace; no reset or rearm here.
        panic_output=any(marker in capture.text for marker in ('Guru Meditation','watchdog','task_wdt:','Interrupt wdt'))
        drain_terminal(capture,seconds=15.0 if panic_output else 1.5)
        result.update(summarize(capture.text))
        if result['outcome']=='OBSERVED' and (not result['first_accepted_refresh_core1'] or not result['accepted_refreshes'] or result['last_status'].get('eventLost')!='0'):
            result['outcome']='INCOMPLETE'; result['error']='Acceptance/counter telemetry not verified'
    except (Exception,KeyboardInterrupt) as error:
        result['error']=f'{type(error).__name__}: {error}'
        if hasattr(capture,'thread') and not capture.error:
            try:
                drain_terminal(capture)
            except (Exception,KeyboardInterrupt) as drain_error:
                result['drain_error']=repr(drain_error)
        result['interrupted']=isinstance(error,KeyboardInterrupt)
        print(result['error'],flush=True)
    finally:
        relay.record=old_record
        result['port_closed']=capture.close()
        raw=path.read_bytes() if path.exists() else b''
        result['sha256']=hashlib.sha256(raw).hexdigest()
        result['bytes']=len(raw)
        result['finished']=utc()
        result['serial_error']=capture.error
        result.update(summarize(raw.decode(errors='replace')))
        if result['outcome']=='OBSERVED' and (result['fatal'] or result['panic']):
            result['outcome']='FATAL'
        if not result['port_closed'] or capture.error:
            result['outcome']='INCOMPLETE'
        path.with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
    print('TRIAL_RESULT '+json.dumps(result),flush=True)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--live',action='store_true',help='Authorized switching/reset; default only queries relay')
    p.add_argument('--upload-environment',choices=['ttgo_tdisplay_dmd_replica_power_compare','ttgo_tdisplay_dmd_replica_descriptor_trace'])
    p.add_argument('--address',default='192.0.2.1');p.add_argument('--port',default=PORT)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--modes',nargs='+',choices=list('ABC'),default=list('ABC'))
    p.add_argument('--trials',type=int,default=3)
    p.add_argument('--off-seconds',type=float,default=30)
    p.add_argument('--ready-timeout',type=float,default=90)
    p.add_argument('--signal-timeout',type=float,default=60)
    p.add_argument('--align-timeout',type=float,default=30)
    p.add_argument('--observe-seconds',type=float,default=30)
    args=p.parse_args()
    if not 1<=args.trials<=3 or not 30<=args.off_seconds<=300 or not 30<=args.observe_seconds<=120 or not all(0<x<=300 for x in (args.ready_timeout,args.signal_timeout,args.align_timeout)) or args.ready_timeout<args.off_seconds:
        p.error('Invalid bounded trial/timing configuration; off and observation minimum 30 seconds')
    args.output.mkdir(parents=True,exist_ok=True)
    with (args.output/'relay-events.jsonl').open('x') as events:
        def record(event):
            events.write(json.dumps(event)+'\n');events.flush()
        relay=Tasmota(args.address,record)
        initial=relay.query()
        summary=dict(initial_state=initial,started=utc(),dry_run=not args.live,configuration=vars(args)|{'output':str(args.output)},trials=[])
        print('INITIAL_RELAY '+initial,flush=True)
        try:
            if not args.live:
                summary['plan']='No switching, serial opening, reset or upload. Live: verified OFF, reset/select, >=30s OFF+readiness, ON once, observe 30s after ALIGNED or first FATAL.'
                print(summary['plan'],flush=True)
            else:
                if args.upload_environment:
                    from serial.tools.list_ports import comports
                    from upload import verify_device
                    verify_device(args.port,comports());free_port(args.port)
                    relay.set('OFF')
                    print('Verified OFF before firmware upload',flush=True)
                    with (args.output/'upload.log').open('x') as upload_log:
                        upload=subprocess.run(['python3','scripts/upload.py','--environment',args.upload_environment,
                                               '--port',args.port,'--confirm-upload'],cwd=ROOT,
                                              stdout=upload_log,stderr=subprocess.STDOUT)
                    if upload.returncode:
                        raise RuntimeError(f'Upload failed: exit {upload.returncode}; see upload.log')
                    print('Upload succeeded; starting reset-based trials',flush=True)
                for mode in args.modes:
                    for number in range(1,args.trials+1):
                        result=trial(relay,args.output,mode,number,args)
                        summary['trials'].append(result)
                        (args.output/'results.json').write_text(json.dumps(summary,indent=2)+'\n')
                        if result['outcome']=='INCOMPLETE' or result.get('panic') or result.get('interrupted'):
                            summary['blocked']=f'{mode}{number}: '+result.get('error','capture prerequisite incomplete')
                            break
                    if summary.get('blocked'):
                        break
        except BaseException as error:
            summary['error']=f'{type(error).__name__}: {error}'
            print(summary['error'],flush=True)
        finally:
            try:
                if args.live:
                    current=relay.query()
                    if current!=initial:
                        relay.set(initial)
                summary['final_state']=relay.query()
                summary['restored']=summary['final_state']==initial
            except BaseException as error:
                summary['final_state']='UNKNOWN';summary['restore_error']=repr(error)
            summary['finished']=utc()
            (args.output/'results.json').write_text(json.dumps(summary,indent=2)+'\n')
            columns=['mode','trial','outcome','failing_transaction','callback_entry_us','task_observation_us','worst_handover_us','accepted_refreshes','grayscale_frames','capture_errors','log']
            with (args.output/'results.csv').open('w') as out:
                writer=csv.DictWriter(out,fieldnames=columns,extrasaction='ignore');writer.writeheader();writer.writerows(summary['trials'])
            print('FINAL_RELAY '+summary['final_state'],flush=True)
    return 1 if summary.get('blocked') or summary.get('error') or not summary.get('restored') else 0


if __name__=='__main__':
    def interrupted(signum,frame):
        raise KeyboardInterrupt(f'signal {signum}')
    signal.signal(signal.SIGTERM,interrupted)
    raise SystemExit(main())
