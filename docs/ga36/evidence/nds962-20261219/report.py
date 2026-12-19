from pathlib import Path
import re,json,collections,statistics
result=[]
for p in sorted(Path('logs/ga36-drastic').glob('*.log')):
 s=p.read_text(errors='ignore')
 groups=collections.defaultdict(list)
 for n,t,m,l,c in re.findall(r'presents=(\d+) span_ms=(\d+) profile=(\w+) layout=(\d+x\d+) corrected=(\d+)',s):
  groups[m+' '+l].append((int(n),int(t),int(c)))
 info=dict(session=p.name,fn=s.count('FN+Start'),pad=s.count('pad ready'),uploads=re.findall('GA36 upload fmt=(\\w+) pitch=(\\d+)',s),fail=s.count('scale failed'),modes={})
 for k,v in groups.items():
  n,t,c=map(sum,zip(*v))
  info['modes'][k]=[round(t/1000,2),round(1000*n/t,2),round(statistics.median(1000*a/b for a,b,_ in v),2),c]
 print(info)
 result.append(info)
assert result
Path('summary.json').write_text(json.dumps(result,indent=2)+'\n')
