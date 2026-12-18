from pathlib import Path
import re,json,statistics
results=[]
for path in sorted(Path('extracted/ga36-drastic').glob('*.log'),reverse=True):
    raw=path.read_bytes()
    rows=[(int(x),int(t)) for x,t in re.findall(rb'GA36 DraStic presents=(\d+) span_ms=(\d+)',raw) if int(t)>0]
    def stats(p):
        if not p:return None
        sec=sum(t for x,t in p)/1000
        rates=[1000*x/t for x,t in p]
        return dict(n=len(p),s=round(sec,3),rate=round(sum(x for x,t in p)/sec,2),median=round(statistics.median(rates),2),min=round(min(rates),2),max=round(max(rates),2))
    results.append(dict(log=path.name,full=stats(rows),after30=stats(rows[30:]),pad=raw.count(b'GA36 pad ready'),exit_direct=raw.count(b'FN+Start direct'),exit_sdl=raw.count(b'FN+Start\n'),config_saved=raw.count(b'Saving directory config'),nul=raw.count(b'\0'),screens=[list(map(int,m)) for m in re.findall(rb'Initializing screen: scale (\d+) orientation (\d+) depth (\d+)',raw)]))

assert len(results)==1 and len(rows)==100
results[0]['segments']=[stats(rows[:53]),stats(rows[53:90]),stats(rows[90:])]
other=[]
for d in Path('extracted/ga36-performance').glob('session-*'):
    seq=json.loads((d/'ga36-session.json').read_text())['sequence']
    lines=(d/'retroarch.log').read_text(errors='replace').splitlines()
    both=changed=False
    rates=[[],[]]
    changes=0
    for line in lines:
        if 'GA36 layout both=' in line:
            both='both=1' in line
            changed=True
            changes+=1
        m=re.search(r'GA36 DS\s+([\d.]+) Hz',line)
        if m:
            if not changed:rates[int(both)].append(float(m[1]))
            changed=False
    other.append(dict(sequence=seq,changes=changes,exit=json.loads((d/'exit.json').read_text())['returncode'],modes=[dict(n=len(v),mean=round(statistics.mean(v),2),median=statistics.median(v)) if v else None for v in rates]))
out=dict(drastic=results,desmume=sorted(other,key=lambda x:x['sequence']))
print(results[0]['segments'],out['desmume'])
Path('summary.json').write_text(json.dumps(out,indent=2)+'\n')
