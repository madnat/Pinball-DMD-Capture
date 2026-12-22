from pathlib import Path
import time,serial,json,datetime,urllib.request as u,os,threading
out=Path(os.environ['DMD_ARCHIVE']).resolve()
out.mkdir(exist_ok=True,parents=True)
port=os.environ['DMD_BRIDGE_PORT']
url='http://127.0.0.1:8606/'
def state():return json.load(u.urlopen(url+'state',timeout=5))
def log(msg):print(datetime.datetime.now().isoformat(),msg,flush=True)
def read():
 while True:
  try:
   s=serial.Serial(None,115200,timeout=1,exclusive=True)
   s.port=port;s.dtr=s.rts=False
   with s:
    log('USB opened')
    while True:
     b=s.readline()
     if b:log(b.decode(errors='replace').strip())
     if b.startswith(b'NET ') and b'online=1' in b:ready.set()
  except OSError as e:log(str(e));time.sleep(3)
if state().get('busy') or (out/'runs.csv').is_symlink():
 raise RuntimeError('Use an idle Core and a new archive directory')
ready=threading.Event()
threading.Thread(target=read,daemon=True).start()
if not ready.wait(90):raise RuntimeError('Bridge not online')
for i in range(60):
 s=state()
 if s['status']=='waiting' and not s.get('busy'):break
 time.sleep(1)
else:raise RuntimeError('Core not idle')
if state().get('busy'):raise RuntimeError('Core is busy')
try:
 req=u.Request(url+'continuous',data=b'',headers={'Origin':url[:-1],'X-Bench':'run','X-Mode':'realistic'})
 log('START '+str(u.urlopen(req,timeout=5).status))
 name=None
 while True:
  time.sleep(3)
  try:
   n=state()['night']
   if not n.get('active'):break
   if not name:
    name=n['file'];log('RUN '+name)
    (out/'runs.csv').symlink_to(Path(__file__).resolve().parent/'outputs'/'timing-endurance'/name)
   if n['file']!=name:break
   (out/'status.tmp').write_text(json.dumps(n,indent=2))
   (out/'status.tmp').replace(out/'status.json')
  except (OSError,ValueError) as e:log(str(e))
 if n.get('file')==name:(out/'status.json').write_text(json.dumps(n,indent=2))
finally:

 log('END')
