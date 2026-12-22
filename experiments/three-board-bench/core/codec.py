"""Proposed PCAP 1.1 FULL records, including the optional serial envelope."""
from struct import Struct
from uuid import UUID
from zlib import crc32

HEADER = Struct(">4sBBBBHHI16s16s16sQQQ")
META = Struct(">BBHHH6I")
U32 = Struct(">I")
SIZES = {(128,16), (128,32), (192,64)}
MAX = 3196

def require(condition):
    if not condition:
        raise ValueError("invalid PCAP 1.1 frame")

def encode(device, boot, epoch, record, timestamp, sequence, width, height, gray, planes=()):
    require((width,height) in SIZES and len(gray)==width*height and max(gray)<=3)
    require(all(isinstance(u,UUID) and u.int for u in (device,boot,epoch)))
    require(0<record<2**64 and 0<sequence<2**64 and 0<=timestamp<2**64)
    require(len(planes) in (0,3) and all(len(p)*8==len(gray) for p in planes))
    if planes:
        require(all(v==sum((p[i//8]>>(7-i%8))&1 for p in planes) for i,v in enumerate(gray)))
    packed=bytes((a<<6)|(b<<4)|(c<<2)|d for a,b,c,d in zip(gray[::4],gray[1::4],gray[2::4],gray[3::4]))
    pc=list(map(crc32,planes)) if planes else [0]*3
    body=META.pack(2,1,width,height,len(packed),crc32(packed),crc32(gray),
                   crc32(bytes(v!=0 for v in gray)),*pc)+packed
    raw=HEADER.pack(b'PCAP',1,1,6,int(bool(planes)),88,0,len(body),device.bytes,boot.bytes,
                    epoch.bytes,record,timestamp,sequence)+body
    return raw+U32.pack(crc32(raw))

def decode(raw):
    require(124<=len(raw)<=MAX)
    magic,major,minor,kind,flags,size,res,n,dev,boot,epoch,record,ts,seq=HEADER.unpack_from(raw)
    require((magic,major,minor,kind,size,res)==(b'PCAP',1,1,6,88,0))
    require(flags in (0,1) and n+92==len(raw) and record and seq)
    require(all(any(u) for u in (dev,boot,epoch)))
    require(crc32(raw[:-4])==U32.unpack(raw[-4:])[0])
    fmt,q,w,h,length,img,g,s,*pc=META.unpack_from(raw,88)
    require((fmt,q)==(2,1) and (w,h) in SIZES and length==w*h//4 and length+32==n)
    require(flags or not any(pc))
    packed=raw[120:-4]
    require(crc32(packed)==img)
    gray=bytes((v>>shift)&3 for v in packed for shift in (6,4,2,0))
    require(crc32(gray)==g and crc32(bytes(v!=0 for v in gray))==s)
    return dict(device=UUID(bytes=dev),boot=UUID(bytes=boot),epoch=UUID(bytes=epoch),
                record=record,timestamp=ts,sequence=seq,width=w,height=h,gray=gray,
                image_crc=img,gray_crc=g,shape_crc=s,plane_crcs=pc if flags else None)

def serial_frame(raw):
    require(0<len(raw)<=MAX)
    out=bytearray([0]); pos=0
    for b in raw:
        if b:out.append(b)
        if not b or len(out)-pos==255:
            out[pos]=len(out)-pos;pos=len(out);out.append(0)
    out[pos]=len(out)-pos
    return bytes(out)+b'\0'

def unframe(buf):
    require(2<=len(buf)<=3210 and buf[-1]==0 and 0 not in buf[:-1])
    data=buf[:-1]; pos=0; out=bytearray()
    while pos<len(data):
        code=data[pos];end=pos+code
        require(end<=len(data))
        out.extend(data[pos+1:end]);pos=end
        if code!=255 and pos<len(data):out.append(0)
    require(0<len(out)<=MAX)
    return bytes(out)
