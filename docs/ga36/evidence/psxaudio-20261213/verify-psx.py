from pathlib import Path
import tempfile,subprocess as sp,os,shutil,hashlib
r=Path('/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36')
games=r.parent/'ga36-lab/jogos-extraidos-20261211/EASYROMS'
base=Path('/home/lcunha/ga36-build')
root=base/'sync-image-20261212/image-debian-k76eoi5j/root'
b=base/'psxaudio-20261213'
b.mkdir(exist_ok=True)
bios=games/'bios/scph10011.bin'
assert hashlib.md5(bios.read_bytes()).hexdigest()=='924e392ed05558ffdb115408c263dccf'
with tempfile.TemporaryDirectory(dir=b) as tmp:
 d=Path(tmp)
 (d/'bios').mkdir()
 shutil.copyfile(bios,d/'bios/scph1001.bin')
 import json
 game=d/'test.PBP'
 shutil.copyfile(games/'psx/Gran Turismo.PBP',game)
 (d/'alsa.conf').write_text('pcm.!default { type null }\n')
 for name in ('base','psx-buffer','psx-sync'):
  cfg=d/'test.cfg'
  cfg.write_text(f'video_driver = "null"\naudio_driver = "alsa"\ninput_driver = "null"\ninput_joypad_driver = "null"\nconfig_save_on_exit = "true"\nsystem_directory = "{d}/bios"\n')
  args=['qemu-arm-static','-L',root,'-E','GA36_PANEL=60','-E','GA36_FLIP_REPORT='+str(d/'flips.json'),'-E','GA36_PCM_REPORT='+str(d/'pcm.json'),'-E','LD_PRELOAD='+str(base/'analog60-20261212/ga36-snes.so')+':'+str(b/'ga36-psx-audio.so'),root/'usr/bin/retroarch','--config',cfg,'--verbose','--max-frames','240']
  if name!='base':
   args+=['--appendconfig',r/f'board/ga36/gaming/overlay/etc/retroarch/ga36/{name}.cfg']
  (d/'pcm.json').unlink(missing_ok=True)
  res=sp.run(args+['-L',root/'usr/local/lib/libretro/pcsx_rearmed_libretro.so',game],cwd=d,env=dict(os.environ,HOME=tmp,ALSA_CONFIG_PATH=str(d/'alsa.conf')),stdout=sp.PIPE,stderr=sp.STDOUT,timeout=90)
  log=res.stdout.decode(errors='replace')
  (b/(name+'.log')).write_text(log)
  print(name,res.returncode,[l for l in log.splitlines() if 'ALSA' in l or 'Loaded BIOS' in l][:9],flush=True)
  assert not res.returncode and 'Loaded BIOS' in log
  settings=[l for l in cfg.read_text().splitlines() if l.startswith(('audio_latency =','audio_sync =','video_vsync ='))]
  info=json.loads((d/'pcm.json').read_text())
  print(settings,info)
  assert info['writes']>0 and not info['recovery_failures']
  if name!='base':
   assert 'audio_latency = "96"' in settings and 'audio_sync = "true"' in settings
   assert ('video_vsync = "false"' in settings)==(name=='psx-sync')
