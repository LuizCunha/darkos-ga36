from pathlib import Path
import collections,json,re,statistics
result={}
for f in sorted(Path('logs/ga36-drastic').glob('*.log')):
    s=f.read_text(errors='replace')
    groups=collections.defaultdict(list)
    diag=collections.defaultdict(list)
    mode='unknown'
    for line in s.splitlines():
        m=re.search(r'presents=(\d+) span_ms=(\d+) profile=(\w+) layout=(\d+x192) corrected=(\d+) t=(\d+)',line)
        if m:
            n,t,p,l,c,end=m.groups()
            groups[p+' '+l].append(tuple(map(int,(n,t,c,end))))
        if 'GA36 upload' in line and 'profile=' in line:
            mode=line.split('profile=')[-1].strip()
        m=re.search(r'dark_edges=(\d+)',line)
        if m:diag[mode].append(int(m[1]))
    result[f.name]=r=dict(kms=re.findall(r'KMS state (-?\d+)',s),exit=s.count('FN+Start direct'),edges=dict(diag),modes={})
    for k,v in groups.items():
        n,t,c,end=map(sum,zip(*v))
        full=[round(1000*a/b,2) for a,b,_,_ in v if 1900<=b<=2300]
        r['modes'][k]=dict(seconds=t/1000,rate=round(n*1000/t,2),corrected=c,full=len(full),below55=sum(x<55 for x in full),minimum=min(full,default=None),median=statistics.median(full) if full else None)
    print(f.name,r)
assert result
Path('metrics.json').write_text(json.dumps(result,indent=2)+'\n')
