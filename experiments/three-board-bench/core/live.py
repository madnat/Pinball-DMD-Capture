"""One local dashboard and an outbound PC-006 bench connection."""
import base64, json, socket, threading, time, argparse
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from stream import Stream,packet
from codec import serial_frame
from recognition import Matcher,replay
import subprocess,sys,endurance,models
from usb_check import identity
matcher=Matcher()
busy=threading.Lock()
def test(mode):
    before=view.copy()
    try:
        view.update(test='Starting C6s · allow 20 seconds',busy=True)
        r=subprocess.run([sys.executable,str(base.parent/'threeboard.py'),mode],cwd=base.parent,timeout=90)
        n=view['frames']-before['frames']
        ok=(not r.returncode and view.get("boot")!=before.get("boot") and all((view.get("diag") or {}).get(k)=="0" for k in ("capture_errors","local_drops")) and n==800 and models.passed(view["profiles"],mode) and (view.get("diag") or {}).get("checked_frames")=="800" and view.get('complete',0)-before.get('complete',0)==8
            and all(view[k]==before[k] for k in ('gaps','invalid','connections')))
        view.update(test=('Passed' if ok else 'Check run')+f' · {n}/800 frames')
    except Exception as e:
        view.update(test='Test failed · '+str(e))
    finally:
        view.update(busy=False)
        busy.release()


def readexact(s,n):
    data=bytearray()
    while len(data)<n:
        part=s.recv(n-len(data))
        if not part:raise EOFError
        data.extend(part)
    return bytes(data)

def receive(s):
    while True:
        h=readexact(s,88)
        n=int.from_bytes(h[12:16],'big')
        if h[:6]!=b'PCAP\1\1' or n>3104:raise ValueError('Bad header')
        yield h+readexact(s,n+4)

view=dict(profiles=models.empty(),night={},status='Connecting',frames=0,gaps=0,invalid=0,connections=0,segments=0)
def monitor(host,folder):
    while True:
        try:
            with socket.create_connection((host,6006),timeout=3) as s:
                s.settimeout(12)
                stream=Stream()
                view.update(status='Waiting for status',connections=view['connections']+1)
                print('Connected',flush=True)
                file=None
                try:
                    for raw in receive(s):
                        k,x=packet(raw)
                        previous=stream.source
                        gaps=stream.gaps
                        frame=stream.accept(k,x)
                        view['gaps']+=stream.gaps-gaps
                        if previous!=stream.source:
                            results=models.Results()
                            view.update(profiles=results.rows,boot=str(x['boot']),diag=None)
                            if file:file.close()
                            if folder:
                                file=(folder/(str(time.time_ns())+'.cobs')).open('xb',buffering=0)
                            print('Source boot',x['boot'],flush=True)
                        if file:file.write(serial_frame(raw))
                        if k==3:
                            results.status(x)
                            view.update(profiles=results.rows,status=x['body']['capture_state'])
                        if k==4:view.update(diag=x['body'])
                        if k==7:view.update(status='Signal gap')
                        if frame:
                            if x['boundary']:
                                view['segments']+=1
                                print('Segment',x['width'],x['height'],x['sequence'],flush=True)
                            if view.get('busy'):view.update(test='Receiving live frames')
                            endurance.network.append(identity(x))
                            match=matcher.step(x)
                            view.update(**match,profiles=results.frame(x,match),status='running',frames=view['frames']+1,w=x['width'],h=x['height'],
                                seq=str(x['sequence']),uptime=str(x['timestamp']),pixels=base64.b64encode(raw[120:-4]).decode(),
                                **{key:f"{x[key+'_crc']:08X}" for key in ('image','gray','shape')})
                finally:
                    if file:file.close()
        except (EOFError,OSError,ValueError) as e:
            if isinstance(e,ValueError):view['invalid']+=1
            view.update(status='Disconnected · retrying')
            print(type(e).__name__,str(e),flush=True)
            time.sleep(1)

class Page(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_POST(self):
        if (self.path not in ('/test','/continuous','/stop') or self.headers.get('Host')!='127.0.0.1:8606'
            or self.headers.get('Origin')!='http://127.0.0.1:8606' or self.headers.get('X-Bench')!='run'):
            self.send_error(403);return
        if self.path=='/stop':
            endurance.intent.unlink(missing_ok=True)
            endurance.stop.set()
            self.send_response(202);self.end_headers();return
        mode=self.headers.get('X-Mode','realistic')
        if mode not in ('realistic','stress'):
            self.send_error(400);return
        if view['status']!='waiting' or not busy.acquire(False):
            self.send_error(409);return
        view.update(busy=True,mode=mode)
        if self.path=='/continuous':
            endurance.intent.write_text(mode)
            endurance.stop.clear()
            threading.Thread(target=endurance.run,args=(view,busy,mode),daemon=True).start()
        else:threading.Thread(target=test,args=(mode,),daemon=True).start()
        self.send_response(202);self.end_headers()
    def do_GET(self):
        if self.path=='/runs.csv':
            path=endurance.logs/view['night'].get('file','')
            if not path.is_file():self.send_error(404);return
            data=path.read_bytes();mime='text/csv'
        elif self.path=='/state':data=json.dumps(dict(view,stopping=endurance.stop.is_set())).encode();mime='application/json'
        elif self.path=='/replay':data=recording;mime='application/json'
        elif self.path=='/':data=(base/'live.html').read_text().replace('/*RENDER*/',(base/'dmd.js').read_text()).encode();mime='text/html; charset=utf-8'
        else:self.send_error(404);return
        self.send_response(200)
        self.send_header('Content-Type',mime)
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--host',default='192.168.4.1')
    p.add_argument('--record',type=Path)
    args=p.parse_args()
    if args.record:args.record.mkdir(parents=True,exist_ok=True)
    base=Path(__file__).resolve().parent
    recording=json.dumps(list(replay())).encode()

    server=ThreadingHTTPServer(('127.0.0.1',8606),Page)
    view.update(night=endurance.load())
    threading.Thread(target=monitor,args=(args.host,args.record),daemon=True).start()
    server.serve_forever()
