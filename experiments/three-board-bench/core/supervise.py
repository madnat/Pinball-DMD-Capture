"""Independent bridge recorder and local Core watchdog."""
import datetime,json,os,re,serial,subprocess,sys,threading,time,urllib.request as http
from pathlib import Path
base=Path(__file__).resolve().parent
out=base.parent/'outputs/timing-endurance'
out.mkdir(parents=True,exist_ok=True)
intent=out/'requested'
url='http://127.0.0.1:8606'
def log(*a):print(datetime.datetime.now().isoformat(),*a,flush=True)
def record():
 while True:
  try:
   port=serial.Serial(None,115200,timeout=2,exclusive=True)
   port.port=os.environ['DMD_BRIDGE_PORT']
   port.dtr=port.rts=False
   batch=[]
   with port:
    while True:
     line=port.readline().decode(errors='replace').strip()
     if not line:raise OSError('silent bridge')
     log(line)
     if line.startswith('NET '):batch=[line]
     elif line.startswith('FLOW ') and len(batch)==1:batch.append(line)
     elif line.startswith('BRIDGE ') and len(batch)==2:
      values={k:int(v) for k,v in re.findall(r'(\w+)=(\d+)', ' '.join(batch+[line]))}
      batch=[]
      tmp=out/'bridge.tmp'
      tmp.write_text(json.dumps(dict(values,stamp=time.time())))
      tmp.replace(out/'bridge.json')
  except Exception as e:log(e);time.sleep(3)
batch=[]
threading.Thread(target=record,daemon=True).start()
while True:
 p=subprocess.Popen([sys.executable,'-u',str(base/'live.py')],start_new_session=True)
 last=time.monotonic()
 while p.poll() is None:
  time.sleep(3)
  try:
   s=json.load(http.urlopen(url+'/state',timeout=3))
   n=s['night']
   if n.get('active') and time.time()-datetime.datetime.fromisoformat(n['updated']).timestamp()>125:
    log('Interrupted: stale cycle');break
   last=time.monotonic()
   if intent.exists() and not n.get('active') and not s.get('busy') and s['status']=='waiting':
    bridge=json.loads((out/'bridge.json').read_text())
    if time.time()-bridge['stamp']<4 and bridge['online']:
     req=http.Request(url+'/continuous',data=b'',headers={'Origin':url,'X-Bench':'run','X-Mode':intent.read_text().strip()})
     log('Resume',http.urlopen(req,timeout=4).status)
  except Exception as e:
   log(e)
   if time.monotonic()-last>30:break
 log('Interrupted Core',p.poll())
 if p.poll() is None:
  import signal
  os.killpg(p.pid,signal.SIGKILL)
 p.wait()
 time.sleep(5)
