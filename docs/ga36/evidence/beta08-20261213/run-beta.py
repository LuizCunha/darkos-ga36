from pathlib import Path
import subprocess as sp,json,tempfile
g=Path('/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36/board/ga36')
b=Path('/home/lcunha/ga36-build/beta08-20261213')
b.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(dir=b) as tmp:
 for n in ('expand','reset-lab','fsinfo'):
  args=['python3',g/f'integration/tests/test-{n}.py']
  if n!='expand':args+=['--work-dir',tmp]
  if n=='fsinfo':args+=['--repo',g.parents[1]]
  with (b/(n+'.log')).open('w') as f:sp.run(args,stdout=f,check=True)
  print(n,'PASS',flush=True)
  for p in Path(tmp).glob('*/report.json'):
   data=json.loads(p.read_text())
   data.pop('directory',None)
   (b/(p.parent.name.rsplit('-',1)[0]+'.json')).write_text(json.dumps(data,indent=2)+'\n')
