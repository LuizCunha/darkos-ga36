from pathlib import Path
from collections import Counter,defaultdict
import json,re,statistics as st
out={}
for f in sorted(Path('logs/ga36-drastic').glob('*.log')):
    s=f.read_text(errors='replace')
    pcm=[]
    for line in re.findall('GA36 PCM t=.*?avail_errors=[0-9]+',s):
        a={k:int(v) for k,v in re.findall(r'(\w+)=(-?\d+)',line)}
        a['mode']=re.search(r'mode=(\w+)',line)[1]
        pcm.append(a)
    if not pcm:
        print('no PCM',f.name)
        continue
    events=[(a['t'],a['mode']) for i,a in enumerate(pcm) if not i or a['mode']!=pcm[i-1]['mode']]
    def mode(t):
        return next((m for start,m in reversed(events) if start<=t),pcm[0]['mode'])
    r=out[f.name]=dict(events=events,first=pcm[0],last=pcm[-1],exit=s.count('FN+Start direct'),retry=s.count('KMS retry'),recoveries=s.count('PCM recover t='))
    stats=defaultdict(Counter)
    q=defaultdict(list)
    for a,b in zip(pcm,pcm[1:]):
        k=a['mode']
        stats[k].update({x:b[x]-a[x] for x in a if x not in ('mode','gain','queue','adaptive')})
        if b['t']>a['t'] and b['queue']>=0:q[k].append(b['queue'])
    r['pcm']=dict(stats)
    r['settings']=sorted(set((a['gain'],a['adaptive']) for a in pcm))
    r['queue']={k:[len(v),min(v),st.median(v),max(v)] for k,v in q.items()}
    kms=re.findall(r'GA36 KMS t=(\d+) clock=(\d+) totals=(\d+x\d+) sequence_rc=(-?\d+) hz=([\d.]+)',s)
    r['kms']=dict(Counter(c+' '+d+' rc='+rc for t,c,d,rc,h in kms))
    rates=defaultdict(list)
    for t,c,d,rc,h in kms:
        if float(h)>0:rates[mode(int(t))].append(float(h))
    r['Hz']={k:[len(v),min(v),st.median(v),max(v)] for k,v in rates.items()}
    frames=defaultdict(list)
    for n,dt,p,l,t in re.findall(r'presents=(\d+) span_ms=(\d+) profile=(\w+) layout=(\d+x192) corrected=\d+ t=(\d+)',s):
        t,dt,n=map(int,(t,dt,n))
        if dt and not any(t-dt<start<t for start,_ in events[1:]):
            frames[mode(t-1)+' '+p+' '+l].append((n,dt))
    r['video']={}
    for k,v in frames.items():
        n,t=map(sum,zip(*v))
        full=[1000*a/b for a,b in v if 9900<=b<=10300]
        r['video'][k]=[t/1000,round(n*1000/t,3),round(st.median(full),3) if full else None,len(full),sum(x<55 for x in full)]
    changes=[(int(t),p) for t,p in re.findall(r'GA36 video t=(\d+) profile=(\w+)',s)]
    def key(t):
        a=next(a for a in reversed(pcm) if a['t']<=t)
        return next(p for start,p in reversed(changes) if start<=t)+' '+a['mode']+' '+str(a['gain'])
    split=defaultdict(Counter)
    times=sorted(set([a['t'] for a in pcm]+[t for t,p in changes if pcm[0]['t']<t<pcm[-1]['t']]))
    for a,b in zip(times,times[1:]):split[key(a)]['ms']+=b-a
    for t in re.findall(r'PCM recover t=(\d+) err=-32 rc=0',s):split[key(int(t))]['recover']+=1
    rescues=re.findall(r'PCM rescue t=(\d+) stage=(\w+) gap_ms=(\d+) queue=(-?\d+) mode=(\w+)',s)
    for t,stage,gap,level,m in rescues:split[key(int(t))][stage]+=1
    r['rescues']=dict(Counter(stage for t,stage,gap,level,m in rescues))
    r['unmatched']=pcm[-1]['epipe']-len(rescues)-r['recoveries']
    timing=[dict((k,int(v)) for k,v in re.findall(r'(\w+)=(\d+)',line)) for line in re.findall(r'GA36 timing .*?replayed=\d+',s)]
    if timing:
        r['timing']=timing[-1].copy()
        for label in ('max_gap','max_write'):r['timing'][label]=max(row[label] for row in timing)
    print(f.name,r)
    r['split']=dict(split)
    print(r['split'])
    for m,v in stats.items():
        values=[a for k,rows in frames.items() if k.startswith(m+' ') for a in rows]
        if not values or not v['samples'] or not v['t']:continue
        n,t=map(sum,zip(*values))
        print(m,n*1000/t,v['epipe']*60000/v['t'],100*v['low']/v['samples'])
assert out
Path('metrics.json').write_text(json.dumps(out,indent=2)+'\n')
