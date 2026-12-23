import models,health,gzip,shutil
from collections import deque
network=deque(maxlen=1600)
import csv,os,subprocess,sys,threading,time,json,tempfile
from pathlib import Path
from datetime import datetime
from usb_check import compare

base=Path(__file__).resolve().parent
root=base.parent
logs=root/'outputs'/'timing-endurance'
logs.mkdir(parents=True,exist_ok=True)
intent=logs/'requested'
latest=logs/'latest.json'
def now():return datetime.now().isoformat(timespec='seconds')
def save(data):
    tmp=latest.with_suffix('.tmp')
    tmp.write_text(json.dumps(data))
    tmp.replace(latest)
def load():
    if not latest.exists():return {}
    d=json.loads(latest.read_text())
    if d.get('active'):
        d.update(active=False,state='Interrupted · last saved totals')
        (logs/(d['file']+'.interrupted.json')).write_text(json.dumps(d))
        save(d)
    return d
stop=threading.Event()
def run(view,busy,mode='realistic'):
    keys='frames hits complete gaps invalid connections'.split()
    summary=dict(mode=mode,usb_warnings=0,capture=0,transport=0,recognition=0,unresolved=0,profiles={k:dict(passed=0,failed=0,frames=0) for k in models.names},active=True,state='Starting',started=now(),file=time.strftime('runs-%Y%m%d-%H%M%S.csv'),
                 runs=0,failed=0,missing=0,capture_errors=0,local_drops=0,**dict.fromkeys(keys,0))
    def publish(state):
        summary.update(state=state,updated=now())
        view['night']=summary.copy()
        save(summary)
    awake=None
    try:
        publish('Starting')
        awake=subprocess.Popen(['/usr/bin/caffeinate','-i','-w',str(os.getpid())])
        while not stop.is_set():
            if view['status']!='waiting':
                publish('Waiting for Core · '+view['status'])
                stop.wait(3)
                continue
            network.clear()
            first=health.snapshot(logs)
            usb_ids=[]
            damaged=False
            stats={}
            folder_out=logs/summary['file'][:-4]/str(summary['runs']+1)
            folder_out.mkdir(parents=True,exist_ok=True)
            before=view.copy()
            start=now()
            reason=''
            usb=0
            reference=models.empty()
            if view['status']!='waiting':
                reason='Core unavailable'
                if stop.wait(15):break
            else:
                publish('Running')
                view.update(test='Starting C6s · allow 20 seconds')
                try:
                    with tempfile.TemporaryDirectory() as folder:
                        Path(folder,'outputs').mkdir()
                        r=subprocess.run([sys.executable,str(base.parent/'threeboard.py'),mode],cwd=folder,
                            capture_output=True,timeout=90)
                        bench=next(Path(folder,'outputs').glob('bench-*'))
                        for item in bench.iterdir():
                            if item.name!='wire.cobs':shutil.copy2(item,folder_out)
                        (folder_out/'stderr.log').write_bytes(r.stderr)
                        data=(bench/'wire.cobs').read_bytes() if (bench/'wire.cobs').exists() else b''
                        (folder_out/'wire.cobs.gz').write_bytes(gzip.compress(data,1))
                        stats=json.loads((bench/'tap.json').read_text()) if (bench/'tap.json').exists() else {}
                        s,matcher,reference=compare(data,usb_ids)
                        damaged=bool(s.gaps or s.errors or s.buf or not stats or stats.get('error') or stats.get('overflows'))
                        stats.update(errors=s.errors,gaps=s.gaps)
                        usb=sum(v['frames'] for v in reference.values())
                        log=(bench/'combined.log').read_text()
                        sent=[line.split('profile=')[1].split()[0] for line in log.splitlines() if 'TX SENT profile=' in line]
                        if r.returncode or 'TX DONE' not in log or sent!=models.names:reason='Emulator incomplete'
                        elif usb!=800 or s.gaps or s.errors or s.buf or not models.passed(reference,mode):reason='USB reference error'
                except Exception as e:reason=type(e).__name__
            after=view.copy()
            delta={k:after.get(k,0)-before.get(k,0) for k in keys}
            diag=after.get('diag') or {}
            fresh=after.get('boot')!=before.get('boot')
            for k in ('capture_errors','local_drops'):delta[k]=int(diag.get(k) or 0) if fresh else 0
            delta['missing']=max(0,800-delta['frames']) if reason!='Core unavailable' else 0
            last=health.snapshot(logs)
            bridge=health.difference(first,last)
            rx=int(diag['checked_frames']) if fresh and all(k in diag for k in ('checked_frames','capture_errors','local_drops')) else None
            rows=after['profiles'] if fresh else models.empty()
            ids=list(network)
            (folder_out/'evidence.json.gz').write_bytes(gzip.compress(json.dumps(dict(first=first,last=last,diag=diag,tap=stats,usb=usb_ids,core=ids)).encode()))
            result=health.verdict(rx,bridge,delta,usb,damaged,ids==usb_ids and rows==reference,
                models.passed(rows,mode),reason in ('','USB reference error'))
            category={'Pass':'pass','USB monitor only':'usb_warnings','Source or acquisition shortfall':'capture',
                'Capture error':'capture','Bridge queue loss':'transport','Transport anomaly':'transport',
                'Recognition or profile error':'recognition'}.get(result,'unresolved')
            summary.update(lastResult=result,receiver=rx,bridge=bridge.get('frames'),usb=usb,core=delta['frames'],peak=stats.get('peak'),overflows=stats.get('overflows'))
            if category!='pass':summary[category]+=1
            reason='' if category in ('pass','usb_warnings') else result
            detail=dict(receiver=rx,usb_errors=stats.get('errors'),usb_gaps=stats.get('gaps'),usb_overflows=stats.get('overflows'),
                **{'bridge_'+k:bridge.get(k) for k in 'frames drops exhausted flushed send_errors invalid gaps uart_errors upstream_gap offline_frames'.split()})
            totals={}
            for name in models.names:
                entry=rows[name]
                detail[name+'_usb_family']=reference[name]['detected']
                detail[name+'_usb_equal']=entry==reference[name] and fresh
                totals[name]=summary['profiles'][name].copy()
                totals[name]['passed' if entry['passed'] else 'failed']+=1
                totals[name]['frames']+=entry['frames']
                for field in ('detected','frames','hits','passed'):
                    detail[name+'_'+field]=entry[field]
                for metric in ('normal','peak','rows','votes','samples','lead','high','overlap','probes','lock_us','releases'):
                    detail[name+'_'+metric]=entry.get(metric,'')
                detail[name+'_Hz']=entry.get('fps','')
            summary['profiles']=totals
            row=dict(**detail,mode=mode,start=start,end=now(),result=result,usb_frames=usb,**delta)
            with (logs/summary['file']).open('a',newline='') as f:
                writer=csv.DictWriter(f,fieldnames=row)
                if not f.tell():writer.writeheader()
                writer.writerow(row)
                f.flush();os.fsync(f.fileno())
            summary['runs']+=1
            for k,v in delta.items():summary[k]+=v
            if reason:
                summary['failed']+=1
                summary['lastFailure']=now()+' · '+reason
            view['test']=result+f" · {delta['frames']}/800 frames"
            publish('Between runs')
            if stop.wait(5):break
        summary.update(active=False)
        publish('Stopped')
    except Exception as e:
        summary.update(active=False)
        publish('Stopped · '+str(e))
    finally:
        if awake:awake.terminate()
        view.update(busy=False)
        busy.release()
