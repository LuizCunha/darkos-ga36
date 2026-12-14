import pathlib,subprocess,json,xml.etree.ElementTree as ET
p=pathlib.Path('/usr/bin/retroarch')
p.write_text('#!/usr/bin/python3\nimport json,sys\nprint(json.dumps(sys.argv[1:]))\n');p.chmod(0o755)
rom=pathlib.Path('/tmp/game with spaces.gg');rom.write_bytes(b'test launcher arguments only')
systems=ET.parse('/etc/emulationstation/es_systems.cfg').getroot()
assert len(systems)==10 and len({s.findtext('name') for s in systems})==10
expected={'mastersystem':('picodrive','.sms'),'gamegear':('picodrive','.gg'),'gbc':('gambatte','.gbc')}
for name,(core,extension) in expected.items():
    s=next(s for s in systems if s.findtext('name')==name)
    assert s.findtext('path')=='/roms/'+name
    assert extension in s.findtext('extension').split()
    assert s.findtext('command')==f'/usr/local/bin/ga36-run-core {core} %ROM% {name}'
    result=subprocess.run(['/usr/local/bin/ga36-run-core',core,str(rom),name],check=True,capture_output=True,text=True)
    args=json.loads(result.stdout)
    assert args[-1]==str(rom)
    assert args[args.index('--appendconfig')+1]=='/etc/retroarch/ga36/'+name+'.cfg'
    profile=pathlib.Path(args[args.index('--appendconfig')+1]).read_text()
    assert f'/roms/saves/{name}' in profile and f'/roms/states/{name}' in profile
    assert 'input_' not in profile
    assert pathlib.Path('/roms/saves/'+name).is_dir()
for args in [('gambatte',str(rom),'mastersystem'),('picodrive',str(rom),'../../tmp'),('invalid',str(rom))]:
    assert subprocess.run(['/usr/local/bin/ga36-run-core',*args],capture_output=True).returncode==64
legacy=subprocess.run(['/usr/local/bin/ga36-run-core','gambatte',str(rom)],capture_output=True,text=True,check=True)
assert '--appendconfig' not in json.loads(legacy.stdout)
cfg=pathlib.Path('/home/player/.config/retroarch/retroarch.cfg').read_text()
assert 'input_enable_hotkey_btn = "10"' in cfg and 'input_exit_emulator_btn = "9"' in cfg
print('PASS: 10 systems; new save directories isolated; legacy launches and FN + Start preserved; paths with spaces and invalid scope checked')
