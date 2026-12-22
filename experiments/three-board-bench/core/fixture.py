"""Generate deterministic test frames without publishing a USB capture."""
from pathlib import Path
import json
from uuid import UUID
from codec import HEADER,U32,crc32,encode,serial_frame

def images():
    device,boot=UUID(int=1),UUID(int=2)
    record=0
    for i,(w,h) in enumerate([(128,16),(128,32),(192,64)]*2):
        epoch=UUID(int=i+3)
        record+=1
        body=json.dumps(dict(last_generated_tx=str(record),last_generated_frame='0',
            capture_state='running',signal='present',reason=None)).encode()
        data=HEADER.pack(b'PCAP',1,1,3,0,88,0,len(body),device.bytes,boot.bytes,
                         epoch.bytes,record,record*16000,0)+body
        yield serial_frame(data+U32.pack(crc32(data)))
        for f in range(100):
            record+=1
            gray=bytes(((x+f)//5 ^ (y+3*f)//3 ^ (x*y+7*f)//16)&3
                       for y in range(h) for x in range(w))
            yield serial_frame(encode(device,boot,epoch,record,record*16000,f+1,w,h,gray))

if __name__=='__main__':
    Path(__file__).with_name('bench.cobs').write_bytes(b''.join(images()))
