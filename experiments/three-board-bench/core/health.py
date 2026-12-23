"""Conservative attribution. Counts are per sweep, never cumulative."""
import json,time
def snapshot(logs):
    try:
        b=json.loads((logs/'bridge.json').read_text())
        if 0<=time.time()-b['stamp']<4:return b
    except (OSError,ValueError,KeyError):pass
    return {}
def difference(a,b):
    try:
        d={k:b[k]-a[k] for k in 'frames drops exhausted flushed send_errors invalid gaps uart_errors upstream_gap offline_frames'.split()}
        if b['stamp']>a['stamp'] and min(d.values())>=0:return d
    except KeyError:pass
    return {}
def verdict(rx,b,d,usb,damaged,equal,matched,started=True):
    if not started:return 'Emulator incomplete'
    if d['capture_errors'] or d['local_drops']:return 'Capture error'
    if not b or rx is None:return 'Unresolved'
    core=d['frames']
    if rx==800 and (any(v for k,v in b.items() if k!='frames') or
            any(d[k] for k in ('gaps','invalid','connections')) or b['frames']!=core or core!=800):
        if b['frames']==800 and b['exhausted']==800-core>0:return 'Bridge queue loss'
        return 'Transport anomaly'
    if rx!=800:
        if rx==b['frames']==core==usb<800 and not damaged and equal and not any(v for k,v in b.items() if k!='frames') and not any(d[k] for k in ('gaps','invalid','connections')):
            return 'Source or acquisition shortfall'
        return 'Unresolved'
    if not matched or d['hits']!=800 or d['complete']!=8:return 'Recognition or profile error'
    if damaged and usb<=800:return 'USB monitor only'
    return 'Pass' if usb==800 and equal else 'Unresolved'
