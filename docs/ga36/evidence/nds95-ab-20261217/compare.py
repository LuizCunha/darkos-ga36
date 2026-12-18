from pathlib import Path
import json,re,statistics
results=[]
for d in sorted(Path(__import__('sys').argv[1]).glob('session-*')):
    def read(name):return json.loads((d/name).read_text())
    info=read('ga36-session.json')
    if 'desmume' not in str(info['argv']):continue
    data=[json.loads(s) for s in (d/'samples.jsonl').read_text().splitlines()]
    cpu=[]
    for x,y in zip(data,data[1:]):
        key='/proc/%s/stat'%x['pid']
        if not all(key in r for r in (x,y)):continue
        def ticks(r):return sum(map(int,r[key].split()[13:15]))
        cpu.append((ticks(y)-ticks(x))*100/info['clock_ticks']/(y['elapsed_monotonic']-x['elapsed_monotonic']))
    log=(d/'retroarch.log').read_text(errors='ignore')
    rows=[list(map(float,m)) for m in re.findall(r'DS\s+([\d.]+) Hz\s+([\d.]+) FPS ticks=(\d+) draws=(\d+) low=(\d+) fill=(-?\d+)',log)]
    def stats(v):
        return [round(f(v),2) for f in (min,statistics.mean,max)] if v else []
    item=dict(session=d.name,cpu=stats(cpu),windows=len(rows),hz=stats([r[0] for r in rows]),fps=stats([r[1] for r in rows]),low=sum(r[4] for r in rows),fill=stats([r[5] for r in rows]))
    for key in data[0]:
        if key.endswith(('scaling_cur_freq','/temp','/cur_freq')):
            item[key]=stats([float(x[key]) for x in data if str(x.get(key)).strip().isdigit()])
    if (d/'flips.json').exists():
        f=read('flips.json')
        req=f['requests']
        sec=req['span_ns']/1e9
        item.update(seconds=round(sec,2),requests_s=round((req['count']-1)/sec,2),panel_hz=round(f.get('sequence_steps',req.get('sequence_steps',0))/sec,2))
    item['pcm']=read('pcm.json')
    item['skip_percent']=round(100*(1-sum(r[3] for r in rows)/sum(r[2] for r in rows)),2)
    item['no_skip_windows']=sum(r[2]==r[3] for r in rows)
    item['under30']=sum(r[0]<30 for r in rows)
    item['median']=statistics.median(r[0] for r in rows)
    item['first30_rest']=[stats([r[0] for r in part]) for part in [rows[:30],rows[30:]]]
    item['config']=re.search(r'GA36 DS threads=.*',log).group().strip()
    item['recoveries_min']=round(item['pcm']['recoveries']*60/sec,2)
    item['minute_means']=[stats([r[0] for r in rows[i:i+30]])[1] for i in range(0,len(rows),30)]
    tail=rows[30:76]
    item['steady']=dict(windows=len(tail),hz=stats([x[0] for x in tail]),fps=stats([x[1] for x in tail]),median=statistics.median(x[0] for x in tail) if tail else None)
    item['recoveries_per_1000_writes']=round(1000*item['pcm']['recoveries']/max(1,item['pcm']['writes']),2)
    item['steady']['skip_percent']=round(100*(1-sum(r[3] for r in tail)/sum(r[2] for r in tail)),2) if tail else None
    results.append(item)
print(json.dumps(results))
Path('summary.json').write_text(json.dumps(results,indent=2)+'\n')
