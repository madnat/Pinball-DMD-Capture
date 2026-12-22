import models
import csv,os,subprocess,sys,threading,time,json,tempfile
from pathlib import Path
from datetime import datetime
from usb_check import compare

base=Path(__file__).resolve().parent
root=base.parent
logs=root/'outputs'/'timing-endurance'
logs.mkdir(parents=True,exist_ok=True)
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
        save(d)
    return d
stop=threading.Event()
def run(view,busy,mode='realistic'):
    keys='frames hits complete gaps invalid connections'.split()
    summary=dict(mode=mode,profiles={k:dict(passed=0,failed=0,frames=0) for k in models.names},active=True,state='Starting',started=now(),file=time.strftime('runs-%Y%m%d-%H%M%S.csv'),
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
                        s,matcher,reference=compare((bench/'wire.cobs').read_bytes())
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
            if not reason and (not fresh or str(diag.get('checked_frames'))!='800'):reason='Incomplete C6 diagnostics'
            if not reason and (delta['frames']!=800 or delta['hits']!=800 or delta['complete']!=8 or
                    any(delta[k] for k in ('gaps','invalid','connections','capture_errors','local_drops'))):
                reason='Capture or recognition mismatch'
            rows=after['profiles'] if fresh else models.empty()
            if not reason and not models.passed(rows,mode):reason='Profile mismatch'
            if not reason and rows!=reference:reason='USB and Core disagree'
            detail={}
            totals={}
            for name in models.names:
                entry=rows[name]
                detail[name+'_usb_family']=reference[name]['detected']
                detail[name+'_usb_equal']=entry==reference[name] and fresh
                totals[name]=summary['profiles'][name].copy()
                totals[name]['passed' if entry['passed'] and entry==reference[name] else 'failed']+=1
                totals[name]['frames']+=entry['frames']
                for field in ('detected','frames','hits','passed'):
                    detail[name+'_'+field]=entry[field]
                for metric in ('normal','peak','rows','votes','samples','lead','high','overlap','probes','lock_us','releases'):
                    detail[name+'_'+metric]=entry.get(metric,'')
                detail[name+'_Hz']=entry.get('fps','')
            summary['profiles']=totals
            row=dict(**detail,mode=mode,start=start,end=now(),result=reason or 'Pass',usb_frames=usb,**delta)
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
            view['test']=(reason or 'Passed')+f" · {delta['frames']}/800 frames"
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
