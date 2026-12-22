from pathlib import Path
from stream import Stream
from codec import unframe
import base64

def key(x):
    return x['width'],x['height'],x['gray_crc']

library={}
for i,x in enumerate(Stream().feed(Path(__file__).with_name('bench.cobs').read_bytes())):
    if i>=300:break
    library[key(x)]=(i%100+1,x['gray'])
assert len(library)==300

class Matcher:
    def __init__(self):
        self.previous=None
        self.streak=self.hits=self.animations=self.complete=0
        self.history=[]
    def step(self,x):
        w,h,_=key(x)
        name=f'{w} × {h}'
        index,gray=library.get(key(x),(0,None))
        if gray!=x['gray']:index=0
        if x['boundary'] or self.previous!=(w,h,index-1):self.streak=0
        self.previous=(w,h,index) if index else None
        self.streak=self.streak+1 if index else 0
        self.hits+=bool(index)
        if self.streak==4:
            self.animations+=1
            self.history=[name+' · matched']+self.history[:5]
        if self.streak==100:
            self.complete+=1
            self.history[0]=name+' · 100/100'
        return dict(scene=f'{name} / {index:03}' if index else 'Unknown',
            animation='Pattern sweep' if self.streak>=4 else ('Checking order' if index else 'Unknown'),
            streak=self.streak,hits=self.hits,animations=self.animations,complete=self.complete,history=self.history[:])

def replay():
    m=Matcher()
    s=Stream()
    segments=0
    for part in Path(__file__).with_name('bench.cobs').read_bytes().split(b'\0'):
        for x in s.feed(part+b'\0'):
            segments+=x['boundary']
            yield dict(**m.step(x),w=x['width'],h=x['height'],seq=x['sequence'],uptime=x['timestamp'],
                pixels=base64.b64encode(unframe(part+b'\0')[120:-4]).decode(),segments=segments,
                **{k:f"{x[k+'_crc']:08X}" for k in ('image','gray','shape')})
