"""Core bench input. One ordered, local PC-006 v1.1 stream per instance."""
import json,struct,base64
from uuid import UUID
from codec import HEADER,unframe,decode,crc32,require
import wire_v10 as old

def packet(raw):
    require(92<=len(raw)<=3196)
    m,major,minor,k,flags,h,r,n,d,b,c,t,u,f=HEADER.unpack_from(raw)
    require((m,major,minor,h,r)==(b'PCAP',1,1,88,0) and n+92==len(raw) and t>0)
    require(crc32(raw[:-4])==int.from_bytes(raw[-4:],'big'))
    if k==6:
        x=decode(raw)
        return k,x
    require(k in (3,4,5,7) and not flags and not f and n<=2048)
    # Control schemas are shared with the earlier Core simulator.
    msg=raw[:5]+bytes([0])+raw[6:-4]
    rec=old.decode(msg+struct.pack('>I',crc32(msg)))
    return k,dict(device=rec.device,boot=rec.boot,epoch=rec.capture,record=t,timestamp=u,body=rec.body)

class Stream:
    def __init__(self):
        self.buf=bytearray();self.skip=False;self.errors=self.gaps=self.records=0
        self.last=0;self.source=None;self.epoch=None;self.seq=self.ts=0;self.size=None
        self.events=[];self.break_next=True
    def feed(self,data):
        for v in data:
            if v:
                if not self.skip:
                    if len(self.buf)>=3209:
                        self.skip=True;self.errors+=1;self.break_next=True
                    else:self.buf.append(v)
                continue
            buf=self.buf;self.buf=bytearray()
            if self.skip or not buf:
                self.skip=False;continue
            try:
                k,x=packet(unframe(bytes(buf)+b'\0'))
                frame=self.accept(k,x)
                if frame:yield frame
            except (ValueError,old.WireError,struct.error,RecursionError):
                self.errors+=1;self.break_next=True
    def accept(self,k,x):
        source=(x['device'],x['boot'])
        if source!=self.source:
            require(k==3)
            self.source=source;self.epoch=None;self.last=0;self.break_next=True
        t=x['record']
        require(t>self.last)
        if self.last and t!=self.last+1:self.gaps+=1;self.break_next=True
        self.last=t;self.records+=1
        if k!=6:
            self.events.append(x)
            self.events=self.events[-64:]
            if k==7:self.gaps+=1;self.break_next=True
            if k==3:
                ep=x['epoch'] if x['body']['capture_state']=='running' else None
                if ep!=self.epoch:
                    self.seq=self.ts=0;self.size=None;self.epoch=ep;self.break_next=True
            return
        size=x['width'],x['height']
        require(x['epoch']==self.epoch and self.size in (None,size))
        require(x['sequence']>self.seq and (not self.seq or x['timestamp']>self.ts))
        if x['sequence']!=self.seq+1:self.gaps+=1;self.break_next=True
        self.size=size;self.seq=x['sequence'];self.ts=x['timestamp']
        x['boundary']=self.break_next;self.break_next=False
        return x
