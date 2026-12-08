#!/usr/bin/env python3
"""One bounded live trial; retain raw bytes, verify relay writes, finish OFF."""
import datetime,hashlib,json,re,subprocess,time,threading
from pathlib import Path
import serial
from serial.tools import list_ports
from upload import verify_device
root=Path(__file__).resolve().parents[1]
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d_%H%M%S')
path=root/'diagnostics'/f'probed_baseline_{stamp}.txt'
scope=None
scope_dir=root/'diagnostics'/f'probed_baseline_{stamp}_scope';scope_dir.mkdir()
meta={'started':now(),'events':[],'outcome':'incomplete'}
p=None;raw=None;buf=b'';waiting=False;ready=False;aligned=None;failed=None;staged=False;wifi=False;status={};ws_status={};control=None;stage_events=[]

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
 global buf,waiting,ready,aligned,failed,staged,wifi,status,control,ws_status
 data=p.read(min(65536,max(1,p.in_waiting)))
 if not data:return
 raw.write(data);raw.flush();buf+=data
 while b'\n' in buf:
  line,buf=buf.split(b'\n',1);s=line.decode(errors='replace').rstrip('\r')
  if 'WS STAGE state=STREAMING' in s:meta['streaming_marker']=s
  if 'WS RADIO_OFF_START wifiMode=0' in s:staged=True
  if 'WAITING_STARTUP' in s:waiting=True
  if 'WS STATUS ' in s:
   wifi='wifi=1' in s;ready='ready=1' in s
   ws_status={k:int(v) for k,v in re.findall(r'(\w+)=(\d+)',s)}
  if 'CONT STATUS ' in s:status={'line':s,'time':now()}
  if 'WS CONTROL ' in s:control=s
  if 'kind=VALIDATION_FAULT' in s and failed is None:
   failed=time.monotonic();meta['failure_first_line']=s

  if 'kind=ALIGNED' in s:
   if aligned is None:aligned=time.monotonic()
  if any(x in s for x in ('Guru Meditation','CONT FATAL','abort() was called','Interrupt wdt','assert failed')):
   if failed is None:failed=time.monotonic();meta['failure_first_line']=s
  if any(x in s for x in ('WS CONTROL','WS RADIO','WS STAGE','WS STATUS','CONT STATUS','ALIGNED','SIGNAL_RETURN','FATAL','Guru Meditation','resetReason','WAITING_STARTUP')):print(s,flush=True)

try:
 from probe_scope import Scope
 scope=Scope(scope_dir);scope.setup()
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
 while aligned is None:
  pump()
  if failed:raise RuntimeError('Firmware/capture failure before baseline')
  if time.monotonic()>=signal_deadline:raise RuntimeError('Signal/alignment timeout')
 def observe(stage,seconds):
  start_frames=int(re.search(r'frames=(\d+)',status.get('line','frames=0')).group(1))
  start_sent=ws_status.get('sent',0)
  record={'stage':stage,'started':now(),'start_status':dict(status),'outcome':'running'}
  meta.setdefault('stages',[]).append(record)
  print('STAGE',stage,'observe_seconds',seconds,flush=True)
  deadline=time.monotonic()+seconds
  while time.monotonic()<deadline:
   pump()
   if failed:
    record.update(outcome='failure',finished=now(),end_status=dict(status))
    raise RuntimeError('Failure in '+stage)
  end_frames=int(re.search(r'frames=(\d+)',status.get('line','frames=0')).group(1))
  if end_frames<=start_frames:raise RuntimeError('No capture progress in '+stage)
  if stage in ('A_WIFI_OFF','A_WIFI_OFF_PROBED') and (wifi or ready):raise RuntimeError('Unexpected network activity in OFF baseline')
  if stage=='B_WIFI_ASSOCIATED' and (not wifi or ready):raise RuntimeError('Unexpected network state in Wi-Fi-only stage')
  if stage in ('C_WEBSOCKET_IDLE','D_STREAMING') and not ready:raise RuntimeError('WebSocket readiness lost')
  if stage!='D_STREAMING' and ws_status.get('sent',0):raise RuntimeError('Unexpected image transmission in '+stage)
  if stage=='D_STREAMING' and ws_status.get('sent',0)<=start_sent:raise RuntimeError('No transmission progress')
  record.update(outcome='passed',finished=now(),end_status=dict(status))
 def transition(command,condition):
  global control
  control=None;p.write(command.encode());p.flush()
  meta['events'].append({'time':now(),'serial_command':command})
  deadline=time.monotonic()+30
  while time.monotonic()<deadline:
   pump()
   if failed:raise RuntimeError('Failure during transition '+command)
   if control and 'accepted=0' in control:raise RuntimeError('Command rejected: '+control)
   if control and 'accepted=1' in control and condition():return
  raise RuntimeError('Readiness timeout for command '+command)
 # Confirm local CS activity before arming a timeout trigger.
 verification_end=time.monotonic()+2
 while time.monotonic()<verification_end:
  pump()
  if failed:raise RuntimeError('Capture fault before CS verification')
 scope.cmd(':STOP')
 cs=scope.wave(3,'active_cs')
 meta['cs_probe_switching_verified']=cs['rising_edges_1p5V']>0 and cs['minV']<1 and cs['maxV']>2.5
 if not meta['cs_probe_switching_verified']:raise RuntimeError('CS probe switching could not be verified')
 scope.arm()
 if scope.report['armed_trigger_status']=='STOP':raise RuntimeError('Scope triggered before baseline observation; preserve early record')
 observe('A_WIFI_OFF_PROBED',120)
 meta['outcome']='completed_120s_wifi_off'

except BaseException as error:
 meta['error']=type(error).__name__+': '+str(error)
 if failed:meta['outcome']='firmware_failure'
 print(meta['error'],flush=True)
finally:
 # Retain bounded panic/reboot output before and after the OFF transition.
 if p and p.is_open and failed:
  drain=time.monotonic()+15
  while time.monotonic()<drain:pump()
 if scope:
  def download_scope():
   try:scope.finish()
   except BaseException as error:meta['scope_error']=repr(error)
  worker=threading.Thread(target=download_scope,daemon=True);worker.start()
  download_deadline=time.monotonic()+120
  while worker.is_alive() and time.monotonic()<download_deadline:
   if p and p.is_open:pump()
   else:time.sleep(.1)
  if worker.is_alive():meta['scope_error']='Scope download exceeded 120 seconds'
  scope.s.close();worker.join(timeout=6)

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
