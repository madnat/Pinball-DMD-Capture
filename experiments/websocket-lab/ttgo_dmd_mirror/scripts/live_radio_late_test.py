#!/usr/bin/env python3
"""One bounded live trial; retain raw bytes, verify relay writes, finish OFF."""
import datetime,hashlib,json,re,subprocess,time
from pathlib import Path
import serial
from serial.tools import list_ports
from upload import verify_device
root=Path(__file__).resolve().parents[1]
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d_%H%M%S')
path=root/'diagnostics'/f'radio_late_{stamp}.txt'
meta={'started':now(),'events':[],'outcome':'incomplete'}
p=None;raw=None;buf=b'';waiting=False;ready=False;aligned=None;failed=None;staged=False

def relay(command='Power'):
 from urllib.parse import quote
 command_started=now()
 result=subprocess.run(['curl','--connect-timeout','5','--max-time','10','--fail','--silent','--show-error','http://192.0.2.1/cm?cmnd='+quote(command,safe='')],capture_output=True,text=True)
 meta['events'].append({'time':now(),'command_started':command_started,'command':command,'returncode':result.returncode,'response':result.stdout,'error':result.stderr})
 if result.returncode:raise RuntimeError('Relay query failed: '+result.stderr)
 state=json.loads(result.stdout).get('POWER')
 if state not in ('ON','OFF'):raise RuntimeError('Unrecognized relay response: '+result.stdout)
 return state

def set_relay(state):
 try:relay('Power '+state)
 except Exception as error:meta['events'].append({'time':now(),'write_error':str(error)})
 actual=relay()
 if actual!=state:raise RuntimeError('Relay readback '+actual+' expected '+state)
 print('Relay verified',actual,now(),flush=True)

def pump():
 global buf,waiting,ready,aligned,failed,staged
 data=p.read(min(65536,max(1,p.in_waiting)))
 if not data:return
 raw.write(data);raw.flush();buf+=data
 while b'\n' in buf:
  line,buf=buf.split(b'\n',1);s=line.decode(errors='replace').rstrip('\r')
  if 'WS STAGE state=STREAMING' in s:meta['streaming_marker']=s
  if 'WS RADIO_OFF_START wifiMode=0' in s:staged=True
  if 'WAITING_STARTUP' in s:waiting=True
  if re.search(r'WS STATUS wifi=1 ready=1',s):ready=True
  if 'kind=ALIGNED' in s:
   if aligned is None:aligned=time.monotonic()
  if any(x in s for x in ('Guru Meditation','CONT FATAL','abort() was called','Interrupt wdt','assert failed')):
   if failed is None:failed=time.monotonic();meta['failure_first_line']=s
  if any(x in s for x in ('WS RADIO','WS STAGE','WS STATUS','CONT STATUS','ALIGNED','SIGNAL_RETURN','FATAL','Guru Meditation','resetReason','WAITING_STARTUP')):print(s,flush=True)

try:
 meta['initial_relay']=relay()
 set_relay('OFF');off_since=time.monotonic()
 verify_device('/dev/cu.usbserial-02073BE4',list_ports.comports())
 p=serial.Serial(port=None,baudrate=115200,timeout=.1,exclusive=True);p.port='/dev/cu.usbserial-02073BE4';p.dtr=False;p.rts=False
 raw=path.open('xb');p.open();p.rts=True;time.sleep(.1);p.rts=False
 print('Capture:',path,flush=True)
 deadline=time.monotonic()+45
 while time.monotonic()<deadline:
  pump()
  if failed:raise RuntimeError('Startup firmware failure')
  if waiting and staged and time.monotonic()-off_since>=30:break
 else:raise RuntimeError('Startup prerequisites timed out: waiting='+str(waiting)+' ws_ready='+str(ready))
 meta.update(waiting_verified=waiting,websocket_ready_before_power_on=ready,radio_off_startup_verified=staged)
 set_relay('ON');signal_deadline=time.monotonic()+45
 while True:
  pump();t=time.monotonic()
  if failed:meta['outcome']='firmware_failure';break
  if aligned and t-aligned>=30:
   meta['outcome']='completed_30s_after_alignment' if ready and 'streaming_marker' in meta else 'incomplete_network_transition'
   break
  if aligned is None and t>=signal_deadline:raise RuntimeError('Signal/alignment timeout')
except BaseException as error:
 meta['error']=type(error).__name__+': '+str(error)
 if failed:meta['outcome']='firmware_failure'
 print(meta['error'],flush=True)
finally:
 # Retain bounded panic/reboot output before and after the OFF transition.
 if p and p.is_open and failed:
  drain=time.monotonic()+15
  while time.monotonic()<drain:pump()
 try:set_relay('OFF');meta['final_relay']='OFF'
 except BaseException as error:meta['final_relay']='UNKNOWN';meta['restore_error']=str(error)
 if p and p.is_open:
  drain=time.monotonic()+15
  while time.monotonic()<drain:pump()
  p.close()
 if raw:raw.close()
 meta.update(finished=now(),port_closed=p is None or not p.is_open,raw_path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None)
 path.with_suffix('.json').write_text(json.dumps(meta,indent=2)+'\n')
 print(json.dumps(meta,indent=2),flush=True)
