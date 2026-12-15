"""Apply the GA36 OSD overlay to a verified regular base image, never a device."""
import hashlib
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

board = Path(__file__).resolve().parents[1]
base_hash = 'a158190ff6e306da22c2a41b8eaaeec38f5752700ea23a46d8aa3f5c90c82392'


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for data in iter(lambda: stream.read(1 << 20), b''):
            h.update(data)
    return h.hexdigest()


def run(*cmd):
    return subprocess.check_output(cmd)


def verify_battery(src):
    # Inspect the appended DTB in the Android kernel, without changing calibration.
    import struct
    with src.open('rb') as source:
        source.seek(88080384)
        header=source.read(2048)
        assert header.startswith(b'ANDROID!')
        kernel=source.read(struct.unpack_from('<I',header,8)[0])
    offset=kernel.rindex(bytes.fromhex('d00dfeed'))
    size=struct.unpack_from('>I',kernel,offset+4)[0]
    Path('panel.dtb').write_bytes(kernel[offset:offset+size])
    for field,expected in [('charge-full-design-microamp-hours',3000000),
                           ('factory-internal-resistance-micro-ohms',119000),
                           ('voltage-min-design-microvolt',3300000),
                           ('voltage-max-design-microvolt',4200000)]:
        value=int(run('fdtget','panel.dtb','/battery',field))
        print(field,value,flush=True)
        assert value==expected


def patch_root(energy):
    def fs(cmd):
        return subprocess.check_output(['debugfs', '-w', '-R', cmd, 'root.ext4'],
                                       stderr=subprocess.DEVNULL)

    def put(name, data, mode='0644', player=False):
        Path('payload').write_bytes(data)
        if fs('stat '+name):
            fs('rm '+name)
        fs('write payload '+name)
        fs('set_inode_field '+name+' mode 010'+mode)
        if player:
            for field in ('uid','gid'):
                fs('set_inode_field '+name+' '+field+' 1000')
        assert fs('cat '+name)==data and ('Mode:  '+mode).encode() in fs('stat '+name), name

    for area, names in [('gaming', ['ga36-osd','ga36-measure-run','ga36-run-core']),
                        ('audio', ['ga36-audio','ga36-volume-keys'])]:
        for name in names:
            path='/usr/local/bin/'+name
            data=(board/area/('overlay'+path)).read_bytes()
            if name=='ga36-run-core':
                run('sh','-n',board/area/('overlay'+path))
            else:
                compile(data,path,'exec')
            put(path,data,'0644' if name=='ga36-osd' else '0755')
    unit='/etc/systemd/system/ga36-volume-keys.service'
    put(unit,(board/'audio'/('overlay'+unit)).read_bytes())
    assert b'ga36-volume-keys.service' in fs('stat /etc/systemd/system/multi-user.target.wants/ga36-volume-keys.service')
    assert b'def battery(' in fs('cat /usr/local/bin/ga36-power')
    assert b'player:x:1000:1000:' in fs('cat /etc/passwd')
    path='/home/player/.config/retroarch/retroarch.cfg'
    merge=runpy.run_path(str(board/'gaming/osd-settings.py'))['merge']
    cfg=merge(fs('cat '+path).decode())
    assert cfg==merge(cfg) and 'input_exit_emulator_btn = "9"' in cfg
    assert 'input_enable_hotkey_btn = "10"' in cfg and 'stdin_cmd_enable = "true"' in cfg
    put(path,cfg.encode(),player=True)
    if energy:
        for area,filename in [('display','ga36-display'),('power','ga36-energy')]:
            path='/usr/local/bin/'+filename
            data=(board/area/('overlay'+path)).read_bytes()
            compile(data,path,'exec')
            put(path,data,'0755')
        unit='/etc/systemd/system/ga36-energy.service'
        put(unit,(board/'power'/('overlay'+unit)).read_bytes())
        link='/etc/systemd/system/multi-user.target.wants/ga36-energy.service'
        if not beta3:
            fs('symlink '+link+' ../ga36-energy.service')
        assert b'../ga36-energy.service' in fs('stat '+link)
        run('arm-linux-gnueabihf-gcc','-O2','-Wall','-Werror','-shared','-fPIC',
            board/'display/energy-banner.c','-ldl','-o','banner.so')
        put('/usr/local/lib/ga36-energy-banner.so',Path('banner.so').read_bytes(),'0755')
    if beta3:
        import xml.etree.ElementTree as ET
        path='/etc/emulationstation/es_systems.cfg'
        original=fs('cat '+path)
        template=ET.parse(board/'gaming'/('overlay'+path))
        nds=next(s for s in template.getroot() if s.findtext('name')=='nds')
        updated=original.replace(b'</systemList>',ET.tostring(nds)+b'</systemList>')
        systems=[s.findtext('name') for s in ET.fromstring(updated)]
        assert len(set(systems))==len(systems)==10 and 'nds' in systems,systems
        put(path,updated)
        for system in ('nes','nds'):
            path='/etc/retroarch/ga36/'+system+'.cfg'
            put(path,(board/'gaming'/('overlay'+path)).read_bytes())
        path='/home/player/.config/retroarch/nds.opt'
        put(path,(board/'gaming'/('overlay'+path)).read_bytes(),player=True)
        so=ds/'desmume2015_libretro.so'
        assert digest(so)=='b932ae2e48af399904c1ff0689281f3b82e5bb7373d6de8c94333662fcab6cb8'
        put('/usr/local/lib/libretro/'+so.name,so.read_bytes(),'0755')
        put('/usr/share/darkos-ga36/desmume2015-COPYING',(ds/'COPYING').read_bytes())
        for name in ('build-nds94.sh','patch-ds.py','ga36-ds.h'):
            put('/usr/share/darkos-ga36/'+name,(board/'gaming'/name).read_bytes())
        for path in ('/usr/local/bin/ga36-ds-policy','/etc/systemd/system/ga36-ds-policy.service'):
            put(path,(board/'gaming'/('overlay'+path)).read_bytes(),'0755' if path.startswith('/usr/') else '0644')
        link='/etc/systemd/system/multi-user.target.wants/ga36-ds-policy.service'
        fs('symlink '+link+' ../ga36-ds-policy.service')
        assert b'../ga36-ds-policy.service' in fs('stat '+link)
        run('arm-linux-gnueabihf-gcc','-static','-Os','-s','-DGA36_SPLASH',board/'display/ga36-screen-test.c','-o','splash')
        run('qemu-arm-static','./splash','--self-test')
        put('/usr/local/sbin/ga36-splash',Path('splash').read_bytes(),'0755')
    version=fs('cat /etc/ga36-version').replace(old,new)
    if beta3:
        version=version.replace(b'2026-12-13', b'2026-12-14')
    assert new in version
    put('/etc/ga36-version',version)
    run('e2fsck','-fn','root.ext4')


def build(src, dest, energy):
    assert src.is_file() and src.stat().st_size==2**32 and digest(src)==base_hash
    assert dest.suffix=='.img' and not dest.exists()
    for name,start,size in [('root.ext4',128,2048),('games.fat',2176,1920)]:
        run('dd','if='+str(src),'of='+name,'bs=1M','skip='+str(start),
            'count='+str(size),'conv=sparse','status=none')
    if energy:
        verify_battery(src)
    patch_root(energy)
    fat='games.fat'
    readme=run('mtype','-i',fat,'::/LEIA-ME.txt').replace(old,new)
    if beta3:
        run('mmd','-i',fat,'::/nds')
        for filename,detail in [('FPS-NDS.TXT','DS Hz = ciclos/s. FPS = quadros novos/s. Renomeie para FPS-OFF.TXT para ocultar.'),('60HZ-NES.TXT','NES'),('60HZ-NDS.TXT','Nintendo DS'),('BATERIA-OFF.TXT','Renomeie para TESTE-BATERIA.TXT para simular alertas acima de 20%.')]:
            Path('payload').write_bytes((detail+'\\r\\n').encode())
            run('mcopy','-i',fat,'payload','::/'+filename)
            assert run('mtype','-i',fat,'::/'+filename)==Path('payload').read_bytes()
        assert 'nds' in run('mdir','-i',fat,'::/').decode().lower()
        readme+=b'NES e DS a 60 Hz. DS: use .nds ou ZIP com um .nds na pasta nds. R3 alterna a tela superior e inferior. Analogico direito move a caneta e R2 toca.\\r\\nRenomeie BATERIA-OFF.TXT para TESTE-BATERIA.TXT para testar os alertas.\\r\\n'
        readme+=b'DS: FPS-NDS.TXT exibe contadores. DESEMPENHO.txt registra medicoes. NDS-ECO.TXT mantem governador normal.\r\nUse apenas um NDS-1.TXT ate NDS-4.TXT para threads. NDS-JIT12.TXT para compatibilidade. NDS-FULL.TXT desativa descarte adaptativo.\r\n'
    elif energy:
        assert b'Bateria fraca em 15%' in readme
        readme=readme.split(b'Bateria fraca em 15%')[0]
        readme+=b'Bateria: avisos 20%, 15%, 10% e 5%. Salve ao receber o aviso.\r\nBrilho: dez niveis. Medicao de energia a cada 5 segundos.\r\n'
    else:
        readme+=b'Volume +/- ajusta som. FN + Volume +/- ajusta brilho. FN + Start sai.\r\nBateria fraca em 15%, critica em 5%. Salve antes de desligar.\r\n'
    Path('payload').write_bytes(readme)
    run('mcopy','-o','-i',fat,'payload','::/LEIA-ME.txt')
    assert new in readme and run('mtype','-i',fat,'::/LEIA-ME.txt')==readme
    run('fsck.vfat','-n',fat)
    h=hashlib.sha256()
    with dest.open('xb') as out:
        for part,size in [(src,128),(Path('root.ext4'),2048),(Path(fat),1920)]:
            with part.open('rb') as f:
                for _ in range(size):
                    block=f.read(1048576)
                    assert len(block)==1048576
                    h.update(block)
                    out.write(block)
    assert dest.stat().st_size==2**32 and digest(dest)==h.hexdigest()
    print(h.hexdigest(),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Checks must be enabled')
    beta3=sys.argv[1:2]==['--beta4']
    energy=beta3 or sys.argv[1:2]==['--energy']
    old,new=b'v0.8 Beta 2',b'v0.9 Beta 1'
    if energy:
        old,new=new,b'v0.9 Beta 2'
        base_hash='f375954f7a0996591836a7c6b59ede45ea474ebde758e293ca26a15e156a03bf'
    if beta3:
        old,new=new,b'v0.9 Beta 4'
        base_hash='577e1309e3b56be1fc815a7059d825c4eb76fe4a94a7e4ae1bdbfe1c4a8b9f91'
        ds=Path(sys.argv[2]).resolve()
    src, dest = [Path(p).absolute() for p in sys.argv[3 if beta3 else 2 if energy else 1:]]
    with tempfile.TemporaryDirectory(prefix='ga36-beta09-') as temp:
        os.chdir(temp)
        build(src,dest,energy)
