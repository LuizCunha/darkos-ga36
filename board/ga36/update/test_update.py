"""Run as root in an isolated Linux build environment. Uses only temporary fixtures."""
import runpy, tempfile, subprocess, zipfile, shutil, os
from pathlib import Path
from unittest.mock import patch
from pack import pack

api = runpy.run_path(str(Path(__file__).with_name('ga36-update')))
ns = api['main'].__globals__
with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    ns['ROOT'] = root
    for p in ('var/lib','etc','run','usr/local/bin','roms/updates','new/usr/local/bin'):
        (root/p).mkdir(parents=True)
    key = root/'key'
    subprocess.run(['openssl','genpkey','-algorithm','ED25519','-out',key],check=True)
    subprocess.run(['openssl','pkey','-in',key,'-pubout','-out',root/'etc/ga36-update.pub'],check=True)
    ver = root/api['VERSION']
    ver.write_text('dArkOS-GA36 v0.9.1 Stable | '+api['BOARD']+'\n')
    name = 'usr/local/bin/ga36-drastic'
    dst = root/name
    dst.write_bytes(b'OLD')
    dst.chmod(0o755)
    (root/'new'/name).write_bytes(b'NEW')
    protected = ('roms/saves/demo','roms/states/demo','roms/bios/demo','roms/nds/demo','home/player/config')
    for p in protected:
        (root/p).parent.mkdir(parents=True,exist_ok=True)
        (root/p).write_bytes(b'KEEP')
    z = root/'roms/updates/test.zip'
    pack(key,'v0.9.1','v0.9.2',root,root/'new',z)
    state = api['state']()
    state.mkdir()
    raw = z.read_bytes()
    def reject():
        try:
            api['package']()
        except (ValueError,zipfile.BadZipFile):
            return
        raise AssertionError('Invalid update accepted')
    with zipfile.ZipFile(z) as f:
        entries = {n:f.read(n) for n in f.namelist()}
    for n,v in [('signature',bytes(64)),(name,b'BAD'),('../escape',b'BAD'),('manifest.json',b'{}')]:
        with zipfile.ZipFile(z,'w') as f:
            for k,b in {**entries,n:v}.items():
                f.writestr(k,b)
        reject()
    z.write_bytes(raw)
    dst.write_bytes(b'CUSTOM')
    reject()
    dst.write_bytes(b'OLD')
    target,digest,data = api['package']()
    assert target=='v0.9.2'
    install,boot,restore,status = [api[n] for n in ('install','boot','restore','status')]
    for error in (OSError,KeyboardInterrupt):
        def faulty(path,b,mode=0o644):
            if path==ver and b==data[api['VERSION']]:
                raise error()
            api['write'](path,b,mode)
        try:
            with patch.dict(ns,write=faulty):
                install(data)
        except error:
            pass
        boot()
        assert dst.read_bytes()==b'OLD' and status()=='restored'
    install(data)
    assert dst.read_bytes()==b'NEW' and api['current']()=='v0.9.2'
    reject()
    boot()
    assert status()=='trial'
    boot()
    assert status()=='restored' and api['current']()=='v0.9.1'
    install(data)
    boot()
    with patch.object(subprocess,'check_output',return_value='0'),patch('time.sleep'),patch.dict(ns,reboot=lambda:None):
        api['health']()
    assert status()=='restored'
    install(data)
    boot()
    with patch.object(subprocess,'check_output',return_value='123'),patch('time.sleep'),patch.object(Path,'resolve',return_value=Path('/opt/emulationstation/emulationstation')):
        api['health']()
    assert status()=='ok'
    with patch.dict(ns,reboot=lambda:None):
        api['main']('restore')
    assert dst.read_bytes()==b'OLD' and dst.stat().st_mode&0o777==0o755
    assert all((root/p).read_bytes()==b'KEEP' for p in protected)
    print('PASS signatures, hashes, paths, base, replay, failure, interruption, boot, health, rollback, user files')
