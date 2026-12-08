"""Bounded Rigol access and local waveform preservation."""
import socket,time,json,hashlib
class Scope:
 def __init__(self,directory):
  self.directory=directory;self.s=socket.create_connection(('192.0.2.1',5555),5);self.s.settimeout(5);self.report={'idn':self.query('*IDN?'),'captures':{}}
 def cmd(self,c):self.s.sendall((c+'\n').encode());time.sleep(.1)
 def query(self,c):
  self.cmd(c);b=b''
  while not b.endswith(b'\n'):
   part=self.s.recv(4096)
   if not part:raise RuntimeError('Scope disconnected')
   b+=part
  return b.decode().strip()
 def read(self,n):
  b=b''
  while len(b)<n:
   part=self.s.recv(n-len(b))
   if not part:raise RuntimeError('Scope disconnected')
   b+=part
  return b
 def block(self,c):
  self.cmd(c)
  if self.read(1)!=b'#':raise RuntimeError('Bad scope block')
  n=int(self.read(1));data=self.read(int(self.read(n)));self.read(1);return data
 def setup(self):
  self.cmd(':STOP')
  for ch in range(1,5):
   for setting in ('DISP ON','PROB 10','SCAL 1','OFFS -1.5','COUP DC'):self.cmd(f':CHAN{ch}:'+setting)
  for c in (':STOP',':TRIG:MODE EDGE',':TRIG:EDGE:SOUR CHAN1',':TRIG:EDGE:LEV 1.5',':TRIG:SWEEP AUTO',':TIM:SCAL 0.001',':TIM:OFFS 0',':RUN'):self.cmd(c)
 def wave(self,ch,label,raw=False):
  self.cmd(f':WAV:SOUR CHAN{ch}');self.cmd(':WAV:MODE '+('RAW' if raw else 'NORM'));self.cmd(':WAV:FORM BYTE')
  pre=self.query(':WAV:PRE?');p=list(map(float,pre.split(',')));count=int(p[2]);data=bytearray()
  for start in range(1,count+1,200000):
   self.cmd(f':WAV:STAR {start}');self.cmd(f':WAV:STOP {min(count,start+199999)}');data.extend(self.block(':WAV:DATA?'))
  path=self.directory/f'{label}_CH{ch}.bin';path.write_bytes(data);threshold=1.5/p[7]+p[8]+p[9]
  rises=sum(data[i-1]<threshold<=data[i] for i in range(1,len(data)))
  r={'path':str(path),'preamble':pre,'samples':len(data),'rising_edges_1p5V':rises,'minV':(min(data)-p[8]-p[9])*p[7],'maxV':(max(data)-p[8]-p[9])*p[7],'sha256':hashlib.sha256(data).hexdigest()}
  self.report['captures'][f'{label}_CH{ch}']=r;self.save();return r
 def arm(self):
  for c in (':TRIG:EDGE:SOUR CHAN3',':TRIG:EDGE:LEV 1.5',':TRIG:MODE TIM',':TRIG:TIM:SOUR CHAN3',':TRIG:TIM:SLOP POS',':TRIG:TIM:TIM 0.00015',':TRIG:SWEEP NORM',':SING'):self.cmd(c)
  self.report['armed_trigger_status']=self.query(':TRIG:STAT?');self.save()
 def finish(self):
  self.report['final_trigger_status']=self.query(':TRIG:STAT?')
  if self.report['final_trigger_status']=='STOP':
   for ch in range(1,5):self.wave(ch,'event',raw=True)
  else:self.report['event_capture']='no completed single trigger; no synchronized event claimed'
  self.save()
 def save(self):(self.directory/'scope.json').write_text(json.dumps(self.report,indent=2)+'\n')
