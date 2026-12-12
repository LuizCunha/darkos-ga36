import hashlib,json,os,pathlib,subprocess,sys
base=pathlib.Path('/home/lcunha/ga36-build/sync-image-20261212')
build=pathlib.Path(next(x.split('=',1)[1] for x in (base/'image-build.log').read_text().splitlines() if x.startswith('BUILD_DIRECTORY=')))
root=build/'root'
provenance=json.loads((base/'build-provenance.json').read_text())
manifest=json.loads((build/'image-manifest.json').read_text())
assert manifest['rootfs_input_sha256']==provenance['corrected_export_sha256']
assert '.dockerenv' in manifest['removed_container_markers']
for marker in ('.dockerenv','run/.containerenv','run/systemd/container'):
    assert not (root/marker).exists() and not (root/marker).is_symlink()
    result=subprocess.run(['debugfs','-R','stat /'+marker,str(build/'root.ext4')],capture_output=True,text=True,check=True)
    assert 'File not found' in result.stderr, (marker,result.stderr)
assert provenance['visual_test_enabled'] is False
assert not (root/'etc/darkos-ga36/visual-test-enabled').exists()
result=subprocess.run(['debugfs','-R','stat /etc/darkos-ga36/visual-test-enabled',str(build/'root.ext4')],capture_output=True,text=True,check=True)
assert 'File not found' in result.stderr
unit=(root/'etc/systemd/system/ga36-screen-test.service').read_text()
assert 'ConditionPathExists=/etc/darkos-ga36/visual-test-enabled' in unit
assert (root/'etc/systemd/system/multi-user.target.wants/ga36-screen-test.service').is_symlink()
subprocess.run(['qemu-arm-static','-L',str(root),str(root/'usr/local/sbin/ga36-screen-test'),'--self-test',str(build/'visual-preview.ppm')],check=True)
assert (build/'visual-preview.ppm').read_bytes()==pathlib.Path('/home/lcunha/ga36-build/visual-test-20261210/expected-arm.ppm').read_bytes()
checks=[]
for name,expected in provenance['changed_files'].items():
    current=root/name
    assert hashlib.sha256(current.read_bytes()).hexdigest()==expected['sha256'],name
    assert oct(current.stat().st_mode & 0o777)==expected['mode'],name
    data=subprocess.check_output(['debugfs','-R','cat /'+name,str(build/'root.ext4')],stderr=subprocess.DEVNULL)
    assert hashlib.sha256(data).hexdigest()==expected['sha256'],name
    checks.append(name)
# Never output credentials or their hashes. Only confirm preservation.
assert (root/'etc/shadow').read_bytes()==(base/'root/etc/shadow').read_bytes()
assert (root/'etc/systemd/system/multi-user.target.wants/ga36-display-brightness.service').is_symlink()
enabled=subprocess.check_output(['debugfs','-R','stat /etc/systemd/system/multi-user.target.wants/ga36-display-brightness.service',str(build/'root.ext4')],stderr=subprocess.DEVNULL,text=True)
assert 'symlink' in enabled and 'ga36-display-brightness.service' in enabled
with (base/'systemd-validation.txt').open('w') as log:
    subprocess.run(['qemu-arm-static','-L',str(root),str(root/'usr/bin/systemd-analyze'),'--root='+str(root),'--man=no','verify',
                    'multi-user.target','ga36-screen-test.service','emulationstation.service','ga36-recovery-select.service','ga36-recovery-console.service',
                    'ga36-display-brightness.service','ga36-expand-roms.service','ga36-audio.service','ga36-volume-keys.service','ga36-diagnostics.service','getty@tty2.service'],
                   stdout=log,stderr=subprocess.STDOUT,check=True)
# Safe information query against the existing virtual test file, never a device.
virtual=pathlib.Path('/home/lcunha/ga36-build/fat64-20261210/expand64-2hwppx3l/disk.img')
assert virtual.is_file()
with (base/'resizer-info.txt').open('w') as log:
    subprocess.run(['qemu-arm-static','-L',str(root),str(root/'usr/local/sbin/ga36-fatresize'),'-i','-n','2',str(virtual)],stdout=log,stderr=subprocess.STDOUT,check=True)
assert '60252225536' in (base/'resizer-info.txt').read_text()
workspace=pathlib.Path('/mnt/c/Users/Luiz Henrique/Documents/Codex/2026-12-08/referenced-chatgpt-conversation-this-is-an')
subprocess.run(['python3',str(workspace/'work/verify-image-path.py'),str(build)],check=True)
report={'status':'PASS-offline','rootfs_changed_files_verified_in_ext4':checks,
        'container_markers_absent_in_ext4':True,'recovery_credentials_preserved':True,
        'brightness_service_enabled_in_ext4':True,'arm_systemd_verify':'PASS',
        'arm_resizer_on_virtual_file':'PASS-info-only-same-binary-as-64GB-test',
        'physical_card_accessed':False,'visual_test_enabled':False,'visual_pattern_selftest':'PASS','hardware_boot_test':'pending'}

assert provenance['player_home_owner']==[1000,1000]
for name in ['home/player','home/player/.cache','home/player/.emulationstation']:
    p=root/name
    assert (p.stat().st_uid,p.stat().st_gid)==(1000,1000),name
    saved=subprocess.check_output(['debugfs','-R','stat /'+name,str(build/'root.ext4')],stderr=subprocess.DEVNULL,text=True)
    import re
    assert re.search(r'User:\s+1000\s+Group:\s+1000',saved),saved
assert provenance['emulationstation_sha256']=='172a90442971be9ff2814230557329f94caf7f72236d0ab27cfea0d852fce43a'
assert provenance['mesa_manifest_sha256']=='9ea5f1f82bf449d92e71d5fa75b673537b146596808c02017287a53e6a1a024f'
for name,target in provenance['mesa_links'].items():
    assert (root/name).is_symlink() and str((root/name).readlink())==target
    saved=subprocess.check_output(['debugfs','-R','stat /'+name,str(build/'root.ext4')],stderr=subprocess.DEVNULL,text=True)
    assert 'symlink' in saved and target in saved
assert 'GALLIUM_DRIVER' not in (root/'etc/systemd/system/emulationstation.service.d/mesa.conf').read_text()
assert (base/'player-permissions.txt').read_text().startswith('PASS:')
assert (base/'rootfs-smoke-status.txt').read_text().splitlines()==['empty exit=124','fixture exit=124']
for scenario in ['empty','fixture']:
    smoke=(base/('rootfs-'+scenario+'.txt')).read_text()
    assert 'GA36: GL version=OpenGL ES-CM 1.1' in smoke
    assert 'EmulationStation cleanly shutting down' in smoke
    assert 'Permission denied' not in smoke and 'Segmentation fault' not in smoke
report.update({'player_home_and_cache_writable':True,'mesa_gles1_arm_smoke':'PASS-softpipe',
               'es_empty_and_fixture_smoke':'PASS-25s-each-clean-stop','hardware_gpu_test':'pending',
               'panel_profile':2})


import xml.etree.ElementTree as ET
esm=ET.fromstring(subprocess.check_output(['debugfs','-R','cat /home/player/.emulationstation/es_input.cfg',str(build/'root.ext4')],stderr=subprocess.DEVNULL))[0]
mapping={node.attrib['name']:node.attrib['id'] for node in esm}
assert [mapping[k] for k in ['select','start','hotkeyenable']]==['8','9','10']
ra=subprocess.check_output(['debugfs','-R','cat /home/player/.config/retroarch/retroarch.cfg',str(build/'root.ext4')],stderr=subprocess.DEVNULL,text=True)
values=dict(re.findall(r'^\s*(\w+)\s*=\s*"([^"\n]*)"',ra,re.M))
assert values['input_enable_hotkey_btn']=='10' and values['input_exit_emulator_btn']=='9'
auto=subprocess.check_output(['debugfs','-R','cat /usr/share/libretro/autoconfig/udev/GA36-MB.cfg',str(build/'root.ext4')],stderr=subprocess.DEVNULL,text=True)
assert 'input_select_btn = "8"' in auto and 'input_start_btn = "9"' in auto
enabled=subprocess.check_output(['debugfs','-R','stat /etc/systemd/system/multi-user.target.wants/ga36-volume-keys.service',str(build/'root.ext4')],stderr=subprocess.DEVNULL,text=True)
assert 'symlink' in enabled and 'ga36-volume-keys.service' in enabled
assert (root/'usr/local/bin/ga36-volume-keys').stat().st_mode & 0o111
report.update({'select_mapped_es_and_retroarch':8,'exit_hotkey':'FN + Start','volume_service_enabled':True,'90_second_test_skipped':True})


assert provenance['frontend_catalog_sha256']=='2fc4293502c161a10d1bb6f2019ced4e6510a48a48123917258403da827fcc29'
assert [variant['panel'] for variant in manifest['variants']]==[2]
for scenario in ['empty','fixture']:
    assert 'GA36 locale: MENU PRINCIPAL' in (base/('rootfs-'+scenario+'.txt')).read_text()
assert 'user_language = "7"' in (root/'home/player/.config/retroarch/retroarch.cfg').read_text()
assert 'value="pt"' in (root/'home/player/.emulationstation/es_settings.cfg').read_text()
report.update({'portuguese_runtime':'PASS-MENU PRINCIPAL','retroarch_portuguese':True,'brightness_battery_audio_hardware':'pending'})


systems=ET.fromstring(subprocess.check_output(['debugfs','-R','cat /etc/emulationstation/es_systems.cfg',str(build/'root.ext4')],stderr=subprocess.DEVNULL))
assert len(systems)==9 and len({s.findtext('name') for s in systems})==9
for name,core,extension in [('mastersystem','picodrive','.sms'),('gamegear','picodrive','.gg'),('gbc','gambatte','.gbc')]:
    system=next(s for s in systems if s.findtext('name')==name)
    assert system.findtext('path')=='/roms/'+name
    assert extension in system.findtext('extension').split()
    assert system.findtext('command')==f'/usr/local/bin/ga36-run-core {core} %ROM% {name}'
    subprocess.run(['mdir','-i',str(build/'games.fat32'),'::/'+name],stdout=subprocess.DEVNULL,check=True)
    profile=subprocess.check_output(['debugfs','-R','cat /etc/retroarch/ga36/'+name+'.cfg',str(build/'root.ext4')],stderr=subprocess.DEVNULL,text=True)
    assert '/roms/saves/'+name in profile and '/roms/states/'+name in profile
    assert 'input_' not in profile
report.update({'systems':9,'new_systems':['mastersystem','gamegear','gbc'],'new_save_directories_isolated':True,'physical_gameplay_test':'pending'})

assert manifest['performance_test_enabled'] is True
link=subprocess.check_output(['debugfs','-R','stat /etc/emulationstation/es_input.cfg',str(build/'root.ext4')],stderr=subprocess.DEVNULL,text=True)
assert 'symlink' in link and '/home/player/.emulationstation/es_input.cfg' in link
assert provenance['input_mapping_link']=='/home/player/.emulationstation/es_input.cfg'
subprocess.run(['mdir','-i',str(build/'games.fat32'),'::/DESEMPENHO.txt'],check=True,stdout=subprocess.DEVNULL)
assert (root/'usr/local/bin/ga36-measure-run').stat().st_mode & 0o111
report.update({'input_mapping_link_verified':True,'performance_marker_enabled':True,'fat_recovery_automatic':False})

assert manifest['sync_test_enabled'] and manifest['performance_test_enabled']
subprocess.run(['mdir','-i',str(build/'games.fat32'),'::/TESTE-SINCRONIA.txt'],check=True)
for filename in ('mgba-log','mgba-sync','sync-audio'):
    cfg=(root/'etc/retroarch/ga36'/(filename+'.cfg')).read_text()
    assert ('libretro_log_level = "2"' in cfg)==filename.startswith('mgba')
    assert ('video_vsync = "false"' in cfg)==('sync' in filename)
    assert ('audio_sync = "true"' in cfg)==('sync' in filename)
assert '/roms/TESTE-SINCRONIA.txt' in (root/'usr/local/bin/ga36-run-core').read_text()
report.update(sync_marker_enabled=True,mgba_filter_verified=True,sync_profiles_verified=True)
(build/'correction-validation.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
