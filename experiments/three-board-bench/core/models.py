# This expected schedule is used only for comparison after C6 classification.
names=['DE16','DE32','WPC','SEGA32','GTS3','WHITESTAR','SAM','SEGA64']
families=['DE16','LONG32','WPC','LONG32','GTS3','EVEN','SAM','SEGA64']
def empty():
    return {n:dict(expected=f,detected='',frames=0,hits=0,passed=False) for n,f in zip(names,families)}
def passed(rows,mode=None):
    if set(rows)!=set(names) or not all(x['passed'] for x in rows.values()):return False
    return mode is None or all(row.get('lock_us',0)>0 and
        row.get('probes')==(3 if mode=='stress' else 0) and
        row.get('releases')==(0 if mode=='stress' else i)
        for i,row in enumerate(rows[name] for name in names))
class Results:
    def __init__(self):
        self.rows=empty()
        self.epoch=None
        self.slot=-1
    def status(self,x):
        if x['body']['capture_state']!='running':return
        parts=(x['body']['reason'] or 'Unknown').split('|')
        if x['epoch']!=self.epoch:
            self.epoch=x['epoch']
            self.slot+=1
            self.key=names[self.slot] if self.slot<len(names) else 'extra'
            self.rows={**self.rows,self.key:dict(expected=families[self.slot] if self.slot<len(names) else '?',
                       detected=parts[0],frames=0,hits=0,passed=False)}
        if len(parts)==4 and all(p.isascii() and p.isdecimal() for p in parts[1:]):
            self.rows[self.key].update(zip(('lock_us','probes','releases'),map(int,parts[1:])))
        if len(parts) in (6,7,10) and all(p.isascii() and p.isdecimal() for p in parts[1:]):
            row=self.rows[self.key].copy()
            row.update(zip(('normal','peak','rows','votes','samples','lead','high','overlap','probes'),map(int,parts[1:])))
            self.rows={**self.rows,self.key:row}
    def frame(self,x,result):
        key=self.key
        row=self.rows[key].copy()
        row['frames']+=1
        if row['frames']==1:self.first=x.get('timestamp',0)
        dt=x.get('timestamp',0)-self.first
        if dt>0:row['fps']=round((row['frames']-1)*1000000/dt,1)
        row['hits']+=int(result['scene']!='Unknown' and result['scene'].endswith('/ %03d'%row['frames'])
                and x['sequence']==row['frames'] and (x['width'],x['height'])==
                {'DE16':(128,16),'SEGA64':(192,64)}.get(key,(128,32)))
        row['passed']=row['frames']==row['hits']==result['streak']==100 and row['detected']==row['expected']
        if row['expected'] in ('LONG32','EVEN'):
            row['passed'] &= row.get('samples')==100 and row.get('votes',0)>=97
            row['passed'] &= (row.get('overlap')==int(row['expected']=='EVEN') and
                              320<=row.get('high',0)<=470 and row.get('probes') in (0,3))
        self.rows={**self.rows,key:row}
        return self.rows
