"""Summarize raw samples by boot and emulator. No assumptions about real capacity."""
from collections import defaultdict
import json
import sys
from pathlib import Path


def summarize(rows):
    groups=defaultdict(lambda:dict(samples=0,seconds=0,mah=0,mwh=0))
    jumps=[]
    previous=None
    for row in sorted(rows,key=lambda r:(r['boot'],r['seconds'])):
        group=groups[row['context']]
        group['samples']+=1
        old,previous=previous,row
        if not old or row['boot']!=old['boot']:
            continue
        dt=row['seconds']-old['seconds']
        if not 0<dt<=8:
            continue
        if all(r.get('capacity') is not None for r in (old,row)) and abs(row['capacity']-old['capacity'])>=2:
            jumps.append([old,row])
        if row['context']!=old['context']:
            continue
        if any(r['status']!='Discharging' or r['usb']!=0 or
               not r.get('voltage_now') or r.get('current_now') is None or
               r['current_now']>0 for r in (old,row)):
            continue
        group['seconds']+=dt
        group['mah']+=sum(-r['current_now'] for r in (old,row))*dt/7200000
        group['mwh']+=sum(-r['current_now']*r['voltage_now'] for r in (old,row))*dt/7200000000000
    for g in groups.values():
        g['mean_ma']=g['mah']*3600/g['seconds'] if g['seconds'] else None
    return dict(by_context=groups,steps=jumps)


if __name__=='__main__':
    rows=[]
    for arg in sys.argv[1:]:
        for line in Path(arg).read_text().splitlines():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                print('Incomplete sample skipped',file=sys.stderr)
    print(json.dumps(summarize(rows),indent=2))
