import json,pathlib,subprocess
ra=pathlib.Path('/usr/bin/retroarch');ra.write_text('#!/usr/bin/python3\nimport json,sys\nprint(json.dumps(sys.argv[1:]))\n');ra.chmod(0o755)
rom=pathlib.Path('/tmp/game with spaces.gba');rom.write_bytes(b'local test')
marker=pathlib.Path('/roms/MODO-B.txt')
def launch(core,scope=None):
 args=['/usr/local/bin/ga36-run-core',core,str(rom)]+([scope] if scope else [])
 result=json.loads(subprocess.check_output(args,text=True))
 assert result[-1]==str(rom)
 return result[result.index('--appendconfig')+1] if '--appendconfig' in result else None
assert not marker.exists()
assert launch('mgba')=='/etc/retroarch/ga36/mgba-sync.cfg'
assert launch('snes9x2005')=='/etc/retroarch/ga36/sync-audio.cfg'
marker.touch()
assert launch('mgba')=='/etc/retroarch/ga36/mgba-log.cfg'
assert launch('snes9x2005')=='/etc/retroarch/ga36/snes-dpad.cfg'
thread=marker.with_name('MODO-C.txt')
thread.touch()
assert launch('mgba').endswith('/mgba-sync-thread.cfg')
assert launch('snes9x2005').endswith('/sync-audio-thread.cfg')
assert launch('gambatte') is None
assert launch('picodrive','gamegear').endswith('/gamegear.cfg')
thread.unlink()
marker.unlink()
assert launch('mgba').endswith('/mgba-sync.cfg')
assert launch('snes9x2005').endswith('/sync-audio.cfg')
for name in ('mgba-log','mgba-sync','sync-audio','snes-dpad','mgba-sync-thread','sync-audio-thread'):
 text=pathlib.Path('/etc/retroarch/ga36/'+name+'.cfg').read_text()
 assert [line for line in text.splitlines() if line.startswith('input_')]==['input_player1_analog_dpad_mode = "3"']
 assert 'savefile_' not in text and 'savestate_' not in text
assert 'video_vsync' not in pathlib.Path('/etc/retroarch/ga36/mgba-log.cfg').read_text()
print('PASS: marker selects only GBA/SNES sync test; removal restores baseline; paths with spaces; other systems/saves/hotkeys unchanged')
