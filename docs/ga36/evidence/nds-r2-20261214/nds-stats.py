from pathlib import Path
import json,re,statistics
results=[]
for d in Path('extracted/ga36-performance').glob('session-*'):
    info=json.loads((d/'ga36-session.json').read_text())
    core=Path(info['argv'][info['argv'].index('-L')+1]).name
    flip=json.loads((d/'flips.json').read_text())
    req=flip['requests']
    data=[json.loads(s) for s in (d/'samples.jsonl').read_text().splitlines()]
    cpu=[]
    for x,y in zip(data,data[1:]):
        key='/proc/%s/stat'%x['pid']
        if not all(key in r for r in (x,y)):continue
        def ticks(r):return sum(map(int,r[key].split()[13:15]))
        cpu.append((ticks(y)-ticks(x))*100/info['clock_ticks']/(y['elapsed_monotonic']-x['elapsed_monotonic']))
    stat=dict(core=core,seconds=round(req['span_ns']/1e9,2),request_hz=round((req['count']-1)*1e9/req['span_ns'],2),pcm=json.loads((d/'pcm.json').read_text()) if (d/'pcm.json').exists() else None,mean_cpu_percent=round(statistics.mean(cpu),2),panel=(d/'panel.txt').read_text())
    results.append(stat)
    print(stat)
journal=Path('journal.txt').read_text(errors='ignore')
br=[int(f) for f in re.findall(r'"event": "brightness-key", "percent": (\d+)',journal)]
print(br)
Path('summary.json').write_text(json.dumps(dict(sessions=results,brightness=br),indent=2)+'\n')
