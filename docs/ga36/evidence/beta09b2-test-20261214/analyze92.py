"""Run from the local extraction directory. No game names or identifiers exported."""
import sys, json, re, runpy
from pathlib import Path
from collections import Counter
from itertools import groupby
rows=[]
for p in Path('extracted/ga36-energy').glob('samples.jsonl*'):
    for line in p.read_text().splitlines():
        rows.append(json.loads(line))
assert rows
rows.sort(key=lambda r:(r['boot'],r['seconds']))
summary=runpy.run_path(sys.argv[1])['summarize']
def metric(r):return [r[k] for k in ('seconds','capacity','voltage_now','current_now','brightness','context','usb')]
def clean(d):return {k:round(v,3) if isinstance(v,float) else v for k,v in d.items()}
groups=summary(rows)['by_context']
for name,g in groups.items():
    g.update(brightness_counts=dict(Counter(x['brightness'] for x in rows if x['context']==name)))
    print(name,clean(g))
segments=[]
for (boot,ctx),seq in groupby(rows,lambda r:(r['boot'],r['context'])):
    seq=list(seq)
    seg=[ctx,len(seq),seq[0]['seconds'],seq[-1]['seconds'],seq[0]['capacity'],seq[-1]['capacity']]
    segments.append(seg)
print('segments',segments[:24])
steps=[]
for a,b in zip(rows,rows[1:]):
    if a['boot']==b['boot'] and None not in (a['capacity'],b['capacity']) and a['capacity']!=b['capacity']:
        steps.append([metric(a),metric(b)])
print('steps',len(steps),'largest',sorted(steps,key=lambda s:abs(s[0][1]-s[1][1]),reverse=True)[:3])
journal=Path('journal.txt').read_text(errors='replace')
events=[json.loads(s[s.index('{'):]) for s in journal.splitlines() if 'ga36-volume-keys[' in s and '{' in s]
levels=[e['percent'] for e in events if e['event']=='brightness-key']
counts=Counter((e.get('action'),e.get('result')) for e in events if e['event']=='volume-key')
print('levels',levels[:65],'volume',counts)
stats=dict(samples=len(rows),boots=len(set(r['boot'] for r in rows)),first=metric(rows[0]),last=metric(rows[-1]),status=dict(Counter(r['status'] for r in rows)),usb=dict(Counter(r['usb'] for r in rows)),menu_alerts=sum('menu_alert' in r for r in rows),alerts=journal.count('GA36 battery trigger'),submitted=journal.count('GA36 battery submitted'),banners=journal.count('GA36 menu battery banner'),minimum=min(r['capacity'] for r in rows if r['capacity'] is not None),max_gap=max(b['seconds']-a['seconds'] for a,b in zip(rows,rows[1:]) if a['boot']==b['boot']))
print(stats)
stats.update(by_context={k:clean(v) for k,v in groups.items()},segments=segments,brightness=levels,volume=[list(k)+[v] for k,v in counts.items()],steps=steps)
Path('results.json').write_text(json.dumps(stats,indent=2)+'\n')
