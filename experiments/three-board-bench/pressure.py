"""Local bench only. Requires Core's socket to be idle and disconnected."""
import socket,sys,subprocess,time,json
from pathlib import Path
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'core'))
from live import receive
from stream import packet
from codec import serial_frame
from usb_check import compare
from models import passed
out=Path('outputs/network')
out.mkdir(parents=True,exist_ok=True)
s=socket.socket()
s.setsockopt(socket.SOL_SOCKET,socket.SO_RCVBUF,8192)
s.settimeout(14)
s.connect(('192.168.4.1',6006))
p=subprocess.Popen([sys.executable,str(base/'threeboard.py'),'stress'],stdout=subprocess.PIPE,text=True)
bench=Path(p.stdout.readline().strip())
print(bench,flush=True)
seen=0
with s,(out/'slow.cobs').open('wb') as f:
 for raw in receive(s):
  k,x=packet(raw)
  f.write(serial_frame(raw))
  if k==6:
   seen+=1
   if seen==420:
    print('Pausing reads for 285 ms',flush=True)
    time.sleep(.285)
  if seen and k==3 and x['body']['capture_state']=='waiting':break
assert p.wait(timeout=70)==0
def load(path):
 a,m,r=compare(path.read_bytes())
 return dict(gaps=a.gaps,invalid=a.errors,hits=m.hits,complete=m.complete,profiles=r)
usb,net=load(bench/'wire.cobs'),load(out/'slow.cobs')
(out/'slow.json').write_text(json.dumps(dict(bench=str(bench),usb=usb,net=net),indent=2))
print('USB',usb['hits'],'Wi-Fi',net['hits'],'gaps',net['gaps'],'equal',usb==net)
assert usb==net and passed(net['profiles'],'stress') and net['gaps']==net['invalid']==0
