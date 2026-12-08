#!/usr/bin/env python3
"""Read-only descriptor associations; common clock for cross-core intervals."""
import argparse,json,re
from pathlib import Path
from power_compare import fields
WRAP=2**32


def callback_bounds(record,cycle,cpu,isr_core,known_near):
    if record['core']!=isr_core or not known_near or not cycle:
        return None
    age_before=(record['anchorBefore']-cycle)%WRAP
    age_after=(record['anchorAfter']-cycle)%WRAP
    # A callback must precede both anchors within a known single-wrap interval.
    if age_after<age_before:
        return None
    return [record['commonUs']-age_after/cpu,
            record['commonUs']+1-age_before/cpu]


def analyse(text):
    header=re.search(r'DESC TRACE begin .*isrCore=(\d+) cyclesPerUs=(\d+)',text)
    records=[]
    for line in text.splitlines():
        if not line.startswith('DESC kind='):continue
        r=fields(line)
        for key in r:
            if key=='kind':continue
            r[key]=int(r[key],16 if key in ('descriptor','next') else 10)
        records.append(r)
    if not header:return dict(verified=False,reason='No descriptor trace header',records=records)
    isr_core,cpu=map(int,header.groups())
    records.sort(key=lambda r:(r['commonUs'],r['core'],r['index']))
    callbacks={}
    for r in records:
        kind=r['kind']; target=None
        if kind=='STARTUP_ARMED' and r['generation'] and r['commonUs']<WRAP/cpu:
            target=(r['descriptor'],r['generation'],r['a'])
        elif kind=='HANDOVER' and r['nextGeneration']==r['generation']+1:
            target=(r['next'],r['nextGeneration'],r['b'])
        elif kind=='DISCARDED' and r['nextGeneration']==r['generation']+1:
            target=(r['next'],r['nextGeneration'],r['c'])
        if target and target[0]:
            bounds=callback_bounds(r,target[2],cpu,isr_core,True)
            if bounds:callbacks.setdefault(target[:2],dict(bounds=bounds,cycle=target[2],anchor_kind=kind,core=isr_core))
    queues=[r for r in records if r['kind']=='QUEUE' and r['c']==0]
    def callback_info(descriptor,generation):
        callback=callbacks.get((descriptor,generation))
        if not callback:return dict(descriptor=f'{descriptor:08X}',generation=generation,callback_common_us_bounds=None)
        lo,hi=callback['bounds']
        # Select most recent queue instance preceding this callback; never pair by slot alone.
        candidates=[q for q in queues if q['descriptor']==descriptor and q['commonUs']<=hi]
        q=max(candidates,key=lambda q:q['commonUs']) if candidates else None
        result=dict(descriptor=f'{descriptor:08X}',generation=generation,callback_common_us_bounds=[lo,hi],callback_anchor=callback['anchor_kind'])
        if q:
            result.update(queue_core=q['core'],queue_entry_common_us=q['commonUs'],queue_return_common_us=q['commonUs']+q['d'],queue_call_us=q['d'],queue_entry_to_callback_us_bounds=[lo-q['commonUs'],hi-q['commonUs']],queue_return_to_callback_us_bounds=[lo-q['commonUs']-q['d'],hi-q['commonUs']-q['d']])
        return result
    alignments=[];handovers=[]
    for r in records:
        if r['kind']=='ALIGNED':
            info=callback_info(r['descriptor'],r['generation'])
            info.update(candidate=r['candidate'],transaction=r['transaction'],aligned_snapshot_common_us=r['commonUs'])
            cb=info.get('callback_common_us_bounds')
            if cb:info['armed_to_alignment_snapshot_us_bounds']=[r['commonUs']-cb[1],r['commonUs']-cb[0]]
            q=info.get('queue_return_common_us')
            if q is not None:info['queue_return_to_alignment_snapshot_us']=r['commonUs']-q
            alignments.append(info)
        if r['kind']=='HANDOVER':
            info=dict(candidate=r['candidate'],transaction=r['transaction'],core=r['core'],completed=callback_info(r['descriptor'],r['generation']),next=callback_info(r['next'],r['nextGeneration']),deadline_start_cycle=r['a'],handover_entry_cycle=r['d'],callback_entry_cycle=r['b'],observation_cycle=r['c'],pre_reopen_cycle=r['e'])
            if r['core']==isr_core:
                for name,key in [('handover_entry','d'),('callback_entry','b'),('observation','c'),('pre_reopen','e')]:
                    info[name+'_us']=((r[key]-r['a'])%WRAP)/cpu if r[key] else None
                info['callback_to_observation_us']=((r['c']-r['b'])%WRAP)/cpu if r['b'] else None
            result=next((v for v in records if v['kind']=='RESULT' and v['candidate']==r['candidate'] and v['transaction']==r['transaction']),None)
            if result:
                info.update(result_descriptor=f"{result['descriptor']:08X}",spi_result=result['a'],bits=result['b'],reopen_error=result['c'],reopened=bool(result['d']),reopen_us=((result['e']-r['a'])%WRAP)/cpu if result['d'] and r['core']==isr_core else None)
            handovers.append(info)
    lost=re.findall(r'DESC TRACE core=\d+ count=\d+ lost=(\d+)',text)
    return dict(verified='DESC TRACE end' in text and len(lost)==2 and all(int(v)==0 for v in lost),isr_core=isr_core,cycles_per_us=cpu,records=records,alignments=alignments,handovers=handovers,validation_faults=[r for r in records if r['kind']=='VALIDATION_FAULT'],discards=[r for r in records if r['kind']=='DISCARDED'],limitations=['Callback common-clock bounds are inferred from same-core cycle/ESP-timer brackets; 1 us timer quantization included.','No cycle differences across cores; queue associations use common ESP timer and descriptor identity.','Armed-to-alignment snapshot is software elapsed time, not proven electrical idle duration.','No driver-dequeue, interrupt-pending or physical SPI-ready timestamp was added.'])


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('log',type=Path);parser.add_argument('--json',type=Path)
    args=parser.parse_args();report=analyse(args.log.read_text(errors='replace'));output=json.dumps(report,indent=2)+'\n'
    if args.json:args.json.write_text(output)
    print(output)
    return 0 if report['verified'] else 1
if __name__=='__main__':raise SystemExit(main())
