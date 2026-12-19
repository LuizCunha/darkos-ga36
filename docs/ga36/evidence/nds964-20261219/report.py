from pathlib import Path
import re,statistics as st,json,collections
out={}
for f in sorted(Path('logs/ga36-drastic').glob('*.log')):
    s=f.read_text(errors='replace')
    def fields(line):
        return {a:int(b) for a,b in re.findall(r'(\w+)=(\d+)',line)}
    audio=[fields(l) for l in s.splitlines() if 'GA36 PCM t=' in l and 'gaps=' in l]
    if not audio: continue
    events=[(a['t'],'g',a['gain']) for i,a in enumerate(audio) if not i or a['gain']!=audio[i-1]['gain']]
    events += [(int(t),'p',p) for t,p in re.findall(r'GA36 video t=(\d+) profile=(\w+)',s)]
    events.sort()
    def key(t):
        state={'p':'?','g':audio[0]['gain']}
        for time,k,v in events:
            if time>t:break
            state[k]=v
        return state['p']+str(state['g'])
    kms=re.findall(r'GA36 KMS t=(\d+) clock=(\d+) totals=(\d+x\d+) sequence_rc=(-?\d+) hz=([\d.]+)',s)
    r=out[f.name]={'pcm_first':audio[0],'pcm_last':audio[-1],'exit':s.count('FN+Start direct'),'retry':s.count('KMS retry'),'kms':dict(collections.Counter(c+' '+d+' rc='+rc for t,c,d,rc,h in kms))}
    rates=collections.defaultdict(list)
    for t,c,d,rc,h in kms:
        if float(h)>0:rates[key(int(t))].append(float(h))
    r['Hz']={k:[len(v),min(v),st.median(v),max(v)] for k,v in rates.items()}
    frames=collections.defaultdict(list)
    for n,dt,p,l,t in re.findall(r'presents=(\d+) span_ms=(\d+) profile=(\w+) layout=(\d+x192) corrected=\d+ t=(\d+)',s):
        t,dt,n=map(int,(t,dt,n))
        if dt and key(t-dt)==key(t-1) and key(t-1).startswith(p):
            frames[key(t-1)+' '+l].append((n,dt))
    r['video']={}
    for k,v in frames.items():
        n,t=map(sum,zip(*v))
        full=[1000*a/b for a,b in v if 1900<=b<=2300]
        r['video'][k]=[t/1000,round(n*1000/t,2),round(st.median(full),2) if full else None,len(full),sum(x<55 for x in full)]
    gains=collections.defaultdict(collections.Counter)
    for a,b in zip(audio,audio[1:]):
        if a['gain']!=b['gain']:continue
        k=key(a['t'])
        if k!=key(b['t']-1):k='transition'
        gains[k].update({x:b[x]-a[x] for x in a if x!='gain'})
    r['pcm']=dict(gains)
    r['compare']={}
    for k in rates:
        rows=[v for name,values in frames.items() if name.startswith(k+' ') for v in values]
        n,t=map(sum,zip(*rows))
        no_peak=sum(b['epipe']-a['epipe'] for a,b in zip(audio,audio[1:]) if key(a['t'])==k==key(b['t']-1) and a['peak']==b['peak'])
        r['compare'][k]=[t/1000,round(1000*n/t,2),round(60000*gains[k]['epipe']/gains[k]['t'],2),no_peak]
    print(r['compare'])
    print([(a['t'],a['gain']) for i,a in enumerate(audio) if not i or a['gain']!=audio[i-1]['gain']])
    print(kms[-1],len(re.findall('PCM recover t=\\d+ err=-32 rc=0',s)))
assert out
Path('metrics.json').write_text(json.dumps(out,indent=2)+'\n')
