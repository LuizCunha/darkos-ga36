import re,json,statistics as st
from pathlib import Path
base=Path('extracted')
d=next((base/'ga36-performance').glob('session-*'))
log=(d/'retroarch.log').read_text(errors='ignore')
ds=(base/'ga36-drastic/1.log').read_bytes()
def pairs(pattern,data):
    return [tuple(map(int,r)) for r in re.findall(pattern,data)]
p=pairs(rb'GA36 DraStic presents=(\d+) span_ms=(\d+)',ds)
r=pairs(r'GA36 TIME ticks=(\d+) exec_us=(\d+) main_cpu_us=(\d+) raster_us=(\d+) video_us=(\d+)',log)
f=[float(i) for i in re.findall(r'GA36 DS\s+([\d.]+) Hz',log)]
def mean(x):return round(st.mean(x),2)
def compare(a,b,c):
    times=list(map(sum,zip(*b)))
    return dict(present_windows=len(a),seconds=round(sum(y for x,y in a)/1000,2),presents_s=round(1000*sum(x for x,y in a)/sum(y for x,y in a),2),des_windows=len(c),des_cycles_s=mean(c),des_median=st.median(c),ms_per_tick=[round(t/times[0]/1000,2) for t in times[1:]])
n=min(len(p),len(r),len(f))
result=dict(full=compare(p,r,f),same=compare(p[30:n],r[30:n],f[30:n]),fn=ds.count(b'FN+Start'),zeros=ds.count(b'\0'),pcm=json.loads((d/'pcm.json').read_text()),status=json.loads((d/'exit.json').read_text()),config=re.search('GA36 DS threads=.*',log).group())
print(result)
Path('summary.json').write_text(json.dumps(result,indent=2)+'\n')
