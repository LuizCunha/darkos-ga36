"""Summarize local GA36 journal data without collecting game names."""
from pathlib import Path
import json, re
from collections import Counter

rows=[]
counts=Counter()
for line in Path('journal.txt').read_text(errors='replace').splitlines():
    if 'ga36-volume-keys[' not in line or '{' not in line:
        continue
    event=json.loads(line[line.index('{'):])
    name=event.get('event')
    if name not in ('volume-key','brightness-key','volume-key-error','volume-keys-ready'):
        continue
    counts[name]+=1
    record={'s':float(line.split(']')[0].strip('[ ')), 'event':name}
    for k in ('action','result','percent'):
        if k in event:
            record[k]=event[k]
    rows.append(record)
result={'counts':dict(counts),'events':rows}
Path('keys.json').write_text(json.dumps(result,indent=2)+'\n')
print(counts)
print(Counter((x.get('action'),x.get('result')) for x in rows if x['event']=='volume-key'))
print([(x['s'],x.get('percent',x.get('action'))) for x in rows][:55])
