import datetime,json,subprocess,time
from pathlib import Path
from probe_scope import Scope
r=Path(__file__).resolve().parents[1];d=r/'diagnostics'/('rd_shifter_compare_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d_%H%M%S'));d.mkdir()
report={'started':datetime.datetime.now(datetime.timezone.utc).isoformat(),'events':[],'channels':{'1':'RCLK GPIO25','2':'RD 5V input, J603 pin3','3':'RD 3.3V output, GPIO26','4':'DCLK GPIO33'},'serial_opened':False,'reset':False}
def relay(cmd='Power'):
 from urllib.parse import quote
 p=subprocess.run(['curl','--connect-timeout','5','--max-time','10','--fail','--silent','--show-error','http://192.0.2.1/cm?cmnd='+quote(cmd,safe='')],capture_output=True,text=True)
 report['events'].append({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cmd':cmd,'returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
 if p.returncode:raise RuntimeError(p.stderr)
 return json.loads(p.stdout)['POWER']
def setrelay(state):
 try:relay('Power '+state)
 except Exception as e:report.setdefault('write_errors',[]).append(repr(e))
 if relay()!=state:raise RuntimeError('Relay state mismatch')
s=None
try:
 report['initial_relay']=relay();s=Scope(d);s.setup();s.cmd(':TIM:SCAL 0.002');s.cmd(':TIM:OFFS 0');s.cmd(':CHAN2:SCAL 2');s.cmd(':CHAN2:OFFS -2.5')
 report['channel_settings']={str(ch):{key:s.query(f':CHAN{ch}:{key}?') for key in ('PROB','SCAL','OFFS','COUP')} for ch in (1,2,3,4)}
 setrelay('ON');time.sleep(10);s.cmd(':STOP');report['scope_stop_at']=datetime.datetime.now(datetime.timezone.utc).isoformat()
 setrelay('OFF');report['off_before_download']=True
 for ch in (1,2,3,4):
  record=s.wave(ch,'rd_compare',raw=True);print('Saved',ch,record['samples'],flush=True)
 report['outcome']='captured'
except BaseException as e:report['error']=repr(e)
finally:
 try:setrelay('OFF');report['final_relay']='OFF'
 except BaseException as e:report['final_relay']='UNKNOWN';report['cleanup_error']=repr(e)
 if s:s.s.close()
 report['finished']=datetime.datetime.now(datetime.timezone.utc).isoformat();(d/'results.json').write_text(json.dumps(report,indent=2)+'\n');print(d,flush=True);print(json.dumps(report,indent=2),flush=True)
