from pathlib import Path
from stream import Stream
from recognition import Matcher
from models import Results,passed,names
import sys
s=Stream()
m=Matcher()
r=Results()
path=Path(sys.argv[1])
for part in path.read_bytes().split(b'\x00'):
    before=s.records
    frames=list(s.feed(part+b'\x00'))
    if s.records!=before and not frames and s.events and 'capture_state' in s.events[-1]['body']:
        r.status(s.events[-1])
    for x in frames:r.frame(x,m.step(x))
print('Records',s.records,'gaps',s.gaps,'invalid',s.errors,'hits',m.hits,'sweeps',m.complete)
for name,row in r.rows.items():print(name,row)
assert passed(r.rows) and m.complete==8 and m.hits==800 and not (s.gaps or s.errors or s.buf)
assert [line.split('profile=')[1].split()[0] for line in path.with_name('combined.log').read_text().splitlines() if 'TX SENT profile=' in line]==names
