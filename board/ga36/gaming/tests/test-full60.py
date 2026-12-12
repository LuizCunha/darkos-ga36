from pathlib import Path
import tempfile,runpy,json,os
g=Path(__file__).resolve().parent.parent
api=runpy.run_path(str(g/'overlay/usr/local/bin/ga36-measure-run'))
with tempfile.TemporaryDirectory() as tmp:
 d=Path(tmp)
 foreign=d/'session-private'
 foreign.mkdir()
 (d/'session-link').symlink_to(foreign)
 for i in range(1,28):
  dest,n=api['new_session'](d)
  assert n==i
  (dest/'ga36-session.json').write_text(json.dumps({'sequence':n}))
  os.utime(dest,(10000-i,10000-i))
 assert sorted(json.loads(p.read_text())['sequence'] for p in d.glob('session-*/ga36-session.json'))==list(range(8,28))
 assert foreign.is_dir() and (d/'session-link').is_symlink()
 print('PASS 20 of 27 sessions, reverse clock, unrelated paths preserved')
 (d/'60HZ.TXT').touch()
 for system,core in api['SYSTEM_CORES'].items():
  cmd=['retroarch','-L','/lib/'+core+'_libretro.so','/roms/'+system+'/dir/a b.zip','--verbose']
  assert api['system_for'](cmd)==system
  assert api['panel_option'](system,d)==('60' if system=='snes' else 'original')
  if system!='snes':
   marker=d/('60HZ-'+system.upper()+'.TXT')
   marker.touch()
   assert api['panel_option'](system,d)=='60'
   marker.unlink()
 (d/'PREVIA60.TXT').touch()
 assert api['panel_option']('snes',d)=='preview'
 assert api['system_for'](['-L','mgba_libretro.so','/roms/psx/game']) is None
 print('PASS SNES persistent, preview, eight isolated opt-ins')
