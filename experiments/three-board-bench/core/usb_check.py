"""Independent profile, timing, image and sequence checks on the C6 UART tap."""
from stream import Stream
from models import Results
from recognition import Matcher

def identity(x):
    return [str(x[k]) for k in ('boot','epoch','sequence','gray_crc')]
def compare(data,manifest=None):
    s,m,r=Stream(),Matcher(),Results()
    for part in data.split(b'\0')[:-1]:
        before=s.records
        frames=list(s.feed(part+b'\0'))
        if s.records!=before and not frames and s.events and 'capture_state' in s.events[-1]['body']:
            r.status(s.events[-1])
        for frame in frames:
            if manifest is not None:manifest.append(identity(frame))
            r.frame(frame,m.step(frame))
    if data and data[-1]:s.errors+=1
    return s,m,r.rows
