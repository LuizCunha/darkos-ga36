"""Summarize GA36 DRM telemetry without game names or raw logs."""
from pathlib import Path
import sys,json,statistics

def summarize(folder):
    def read(name):
        return json.loads((folder/name).read_text())
    meta=read('ga36-session.json')
    args=meta['argv']
    data=read('flips.json')
    samples=[json.loads(line) for line in (folder/'samples.jsonl').read_text().splitlines()]
    result=dict(core=next(Path(a).name for a in args if a.endswith('_libretro.so')),
                profile=[Path(a).name for a in args if a.endswith('.cfg')],
                final=data['final'],failed=data['failed'],samples=len(samples),
                exit=read('exit.json') if (folder/'exit.json').exists() else None)
    for key in ('frames','egl','requests','completions'):
        if key not in data:continue
        t=data[key]
        hist={i:n for i,n in enumerate(t['intervals_ms_100plus']) if n}
        seconds=t['span_ns']/1e9
        count=t['count']
        assert sum(hist.values())+t['invalid']==max(0,count-1)
        result[key]=dict(count=count,seconds=round(seconds,4),invalid=t['invalid'],
                         per_second=round((count-1)/seconds,3) if seconds else None,
                         ms_100plus=hist)
    result.update(steps=data['sequence_steps'],gaps=data['sequence_gaps'])
    if seconds and count>1 and not t['invalid'] and data['sequence_steps']>=count-1:
        result.update(sequence_hz=round(data['sequence_steps']/seconds,4),
                      gap_pct=round(data['sequence_gaps']*100/(count-1),2))
    for suffix in ('/scaling_cur_freq','/temp','/cur_freq'):
        vals=[int(v) for s in samples for k,v in s.items() if k.endswith(suffix) and v.isdigit()]
        if vals:result[suffix[1:]]=[min(vals),statistics.median(vals),max(vals)]
    ticks=[]
    for s in samples:
        line=s.get('/proc/%s/stat'%s['pid'],'')
        if line:
            fields=line.rsplit(')',1)[1].split()
            ticks.append((s['elapsed_monotonic'],int(fields[11])+int(fields[12])))
    if len(ticks)>1:
        result['cpu_pct_one_core']=round(100*(ticks[-1][1]-ticks[0][1])/meta['clock_ticks']/(ticks[-1][0]-ticks[0][0]),1)
    if 'frames' in data:
        result.update({k:data[k] for k in ('duplicates','egl_failed','swap_ge16ms','pending_at_swap_end')})
        n=data['egl']['count']
        if n:result['avg_swap_ms']=round(data['swap_ns']/1e6/n,3)
        result['frames_minus_egl']=data['frames']['count']-n
        result['egl_minus_requests']=n-data['requests']['count']
    return result

if __name__=='__main__':
    folders=sorted(Path(sys.argv[1]).glob('session-*'))
    if not folders:sys.exit('No sessions')
    print(json.dumps([summarize(d) for d in folders],indent=2))
