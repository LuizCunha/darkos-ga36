import os,runpy,sys
from pathlib import Path
from unittest.mock import patch
g=Path('/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36/board/ga36')
api=runpy.run_path(str(g/'gaming/overlay/usr/local/bin/ga36-measure-run'))
class Done(Exception):pass
for system,core in api['SYSTEM_CORES'].items():
 for fast in [True,False]:
  marker='/roms/'+('60HZ.TXT' if system=='snes' else '60HZ-'+system.upper()+'.TXT')
  allowed={'/usr/local/lib/ga36-snes.so'}
  if fast:allowed.add(marker)
  cmd=['/usr/bin/retroarch','-L','/lib/'+core+'_libretro.so','/roms/'+system+'/game one.zip']
  with patch.object(Path,'is_file',lambda p:str(p) in allowed),patch.object(sys,'argv',['run']+cmd),patch.dict(os.environ,{},clear=True),patch.object(os,'execve',side_effect=Done) as execute:
   try:api['main']()
   except Done:pass
   else:raise AssertionError()
   _,args,env=execute.call_args.args
   assert cmd==args and not any('REPORT' in k for k in env)
   assert (env.get('GA36_PANEL')=='60')==fast and ('LD_PRELOAD' in env)==fast
print('PASS 18 daily launch combinations without reports')
