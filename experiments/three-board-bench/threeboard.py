import os
tx_id=os.environ["DMD_TX_SERIAL"]
tap_id=os.environ["DMD_TAP_SERIAL"]
rx_id=os.environ["DMD_RX_SERIAL"]
if not all((tx_id,tap_id,rx_id)) or len({tx_id,tap_id,rx_id})!=3:raise ValueError("Use three distinct USB identifiers")
import serial,serial.tools.list_ports,time,datetime
from pathlib import Path
d=Path('outputs')/time.strftime('bench-%Y%m%d-%H%M%S');d.mkdir(parents=True)
print(d,flush=True)
ports={}
import threading
stop=threading.Event()
def tap():
    name=next(p.device for p in serial.tools.list_ports.comports() if p.serial_number==tap_id and 'wchusbserial' in p.device)
    s=serial.Serial(None,2000000,timeout=.02,exclusive=True)
    s.port=name;s.dtr=s.rts=False
    import queue,json
    chunks=queue.Queue(256)
    stats=dict(overflows=0,peak=0,bytes=0)
    def writer():
        with (d/'wire.cobs').open('wb') as out:
            while (block:=chunks.get()) is not None:
                out.write(block)
    w=threading.Thread(target=writer,daemon=True)
    w.start()
    try:
        with s:
            s.rts=True;time.sleep(.15);s.rts=False
            while not stop.is_set():
                block=s.read(4096)
                if not block:continue
                stats.setdefault('first_ns',time.time_ns())
                stats.update(last_ns=time.time_ns(),bytes=stats['bytes']+len(block))
                try:chunks.put_nowait(block)
                except queue.Full:stats['overflows']+=1
                stats['peak']=max(stats['peak'],chunks.qsize())
    except Exception as e:stats['error']=str(e)
    finally:
        chunks.put(None,timeout=3)
        w.join(4)
        (d/'tap.json').write_text(json.dumps(stats))
thread=threading.Thread(target=tap,daemon=True)

armed=False
import sys
mode=sys.argv[1] if len(sys.argv)>1 else "realistic"
if mode not in ("stress","realistic"):raise ValueError(mode)
# Diagnostic only. The earlier 17 us lead is available only by request.
guarded=sys.argv[2:]==["--guarded"]
if sys.argv[2:] not in ([],["--strict"],["--guarded"]):raise ValueError(sys.argv[2:])
with (d/'combined.log').open('w',1) as f:
 def log(r,t):
  print(datetime.datetime.now().isoformat(),r,t,file=f)
 end=time.monotonic()+80
 while time.monotonic()<end:
  if len(ports)<2:
   for p in serial.tools.list_ports.comports():
    r={rx_id:'RX',tx_id:'TX'}.get(p.serial_number)
    if r=='TX' and 'wchusbserial' not in p.device:continue
    if r=='RX' and not armed:continue
    if r and r not in ports:
     try:
      s=serial.Serial(None,115200,timeout=0,exclusive=True);s.port=p.device;s.dtr=(r=="RX");s.rts=False;s.open()
      if r=='TX':s.rts=True;time.sleep(.15);s.rts=False
      ports[r]=(s,b'');log(r,'opened '+p.device)
     except OSError:pass
  for r,(s,b) in list(ports.items()):
   try:
    data=s.read(8192)
    if data:
     with (d/(r+'.raw')).open('ab') as raw:raw.write(data)
     lines=(b+data).split(b'\n');ports[r]=(s,lines.pop())
     for line in lines:log(r,line.decode(errors='replace').strip())
     if r=='TX' and b'TX C6 generator' in b+data and not armed:
      s.write(('PC006:'+mode+'\n'+('PC006:guarded\n' if guarded else 'PC006:strict\n' if sys.argv[2:] else '')).encode());s.flush()
      rx=next(p.device for p in serial.tools.list_ports.comports() if p.serial_number==rx_id)
      log('RX','Reset during quiet interval after SPI initialization')
      thread.start()
      time.sleep(.45)
      armed=True
     if b'TX DONE' in b+data:end=min(end,time.monotonic()+6)
   except OSError:
    log(r,'disconnected');s.close();del ports[r]
  time.sleep(.1)

stop.set();thread.join() if armed else None

# Optional permanent archive for evidence collected in a temporary run.
archive=os.environ.get('DMD_ARCHIVE')
if archive:
    night=Path(archive)
    import shutil, gzip
    dest=night/d.name
    dest.mkdir(parents=True,exist_ok=True)
    for item in d.iterdir():
        if item.name=='wire.cobs':
            with item.open('rb') as src, gzip.open(dest/'wire.cobs.gz','wb',compresslevel=1) as out:
                shutil.copyfileobj(src,out)
        elif item.name in ('TX.raw','RX.raw','combined.log'):
            shutil.copy2(item,dest)
lines=(d/'combined.log').read_text().splitlines()
if not (sum((' TX PARLIO guard_ticks='+('64' if guarded else '0')) in line for line in lines)==(1 if guarded else 3) and
        any(' TX MODE '+mode in line for line in lines) and
        sum(' TX IDLE 2000 ms' in line for line in lines)==(7 if mode=='realistic' else 0) and
        any(' TX TX DONE' in line for line in lines)):
    sys.exit(2)
