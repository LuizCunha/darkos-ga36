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
    result.update(index=meta.get('sequence'),mode=data.get('mode'),system=Path(args[args.index('-L')+2]).parts[2])
    if 'waits' in data:
        result.update(waits=data['waits'],ready=data['ready'])
    rates=[100*(b[1]-a[1])/(b[0]-a[0])/meta['clock_ticks'] for a,b in zip(ticks,ticks[1:]) if b[0]>a[0]]
    if rates:
        result.update(cpu_median=round(statistics.median(rates),1),cpu_max=round(max(rates),1),
                      cpu_ge90=sum(v>=90 for v in rates),cpu_intervals=len(rates))
    import re
    log=(folder/'retroarch.log').read_text(errors='replace')
    pcm=read('pcm.json') if (folder/'pcm.json').is_file() else None
    duration=re.search(r'Content ran for a total of: (\d+) hours, (\d+) minutes, (\d+) seconds',log)
    play=sum(int(n)*k for n,k in zip(duration.groups(),(3600,60,1))) if duration else None
    buf=re.search(r'Buffer size: (\d+) frames',log)
    result.update(pcm=pcm,content_s=play,buffer=int(buf[1]) if buf else None,
                  bios='Loaded BIOS' in log,mode_accepted='KMS state 1' in log,
                  wait_seconds=round(data.get('wait_ns',0)/1e9,3))
    if pcm and pcm['writes']:
        result['recover_epipe_per_10000_writes']=round(pcm['recover_epipe']*10000/pcm['writes'],3)
        if play:result['recover_epipe_per_minute']=round(pcm['recover_epipe']*60/play,3)
    return result

if __name__=='__main__':
    folders=sorted(Path(sys.argv[1]).glob('session-*'))
    if not folders:sys.exit('No sessions')
    data=sorted([summarize(d) for d in folders],key=lambda s:s['index'])
    print(json.dumps(data,indent=2))
