import json,sys
from pathlib import Path
data=json.loads(Path(sys.argv[1]).read_text())
assert data['mode']==2
def period(t,steps,gaps,subtract=False):
    a=data['trial']
    n=t['count']-(a['count'] if subtract else 1)
    sec=(t['span_ns']-(a['span_ns'] if subtract else 0))/1e9
    if subtract:
        steps-=data['trial_steps']
        gaps-=data['trial_gaps']
    assert n>0 and sec>0
    return dict(seconds=sec,intervals=n,sequence_steps=steps,hz=round(steps/sec,4),
                swaps_s=round(n/sec,3),gaps=gaps,gap_pct=round(100*gaps/n,2))
print(json.dumps(dict(final=data['final'],failed=data['failed'],
preview=period(data['trial'],data['trial_steps'],data['trial_gaps']),
remaining_including_transition=period(data['completions'],data['sequence_steps'],data['sequence_gaps'],True)),indent=2))
