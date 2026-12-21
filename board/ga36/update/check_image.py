"""Read only image files. Compare Stable launchers and cores against the verified base."""
import sys, subprocess as sp, tempfile, xml.etree.ElementTree as ET
from pathlib import Path
if not __debug__: raise RuntimeError("Assertions required")
base,rc=map(Path,sys.argv[1:3])
def get(root,path):
    return sp.check_output(['debugfs','-R','cat '+path,root],stderr=sp.DEVNULL)
with tempfile.TemporaryDirectory(dir='/dev/shm') as tmp:
    roots=[]
    for img in (base,rc):
        assert img.is_file() and img.stat().st_size==2**32
        root=Path(tmp)/str(len(roots))
        sp.run(['dd','if='+str(img),'of='+str(root),'bs=1M','skip=128','count=2048','status=none'],check=True)
        roots.append(root)
    old,new=roots
    assert b'v0.9.1 Stable' in get(new,'/etc/ga36-version')
    def same(path):
        data=get(new,path)
        assert data and data==get(old,path),path
        return data
    path='/etc/emulationstation/es_systems.cfg'
    es=ET.fromstring(get(new,path))
    assert es[-1].findtext('command')=='/usr/local/bin/ga36-update-menu'
    assert get(new,'"/opt/ga36-settings/Atualizar sistema.ga36"')==b'v0.9.1\n'
    es.remove(es[-1])
    assert ET.tostring(es)==ET.tostring(ET.fromstring(get(old,path)))
    update=Path(__file__).resolve().parent
    for n in ('ga36-update','ga36-update-menu'):
        assert get(new,'/usr/local/bin/'+n)==(update/n).read_bytes()
    assert get(new,'/etc/ga36-update.pub')==Path(sys.argv[3]).read_bytes()
    assert get(new,'/etc/sudoers.d/ga36-update')==(update/'sudoers').read_bytes()
    for n in ('ga36-update-boot.service','ga36-update-health.service'):
        assert get(new,'/etc/systemd/system/'+n)==(update/n).read_bytes()
    sp.check_output(['mdir','-i',str(rc)+'@@2281701376','::/updates'])
    expected='nes snes gb gba megadrive psx mastersystem gamegear gbc drastic nds'.split()
    assert [v.findtext('name') for v in es]==expected
    fat=str(rc)+'@@2281701376'
    for node in es:
        folder=node.findtext('path')
        assert folder.startswith('/roms/')
        sp.check_output(['mdir','-i',fat,'::/'+folder[6:]])
        cmd=node.findtext('command').split()
        assert '%ROM%' in cmd
        if node.findtext('name')!='drastic': same(cmd[0])
        if node.findtext('name')=='drastic':
            path='/home/player/drastic/drastic'
        else:
            core=cmd[1]
            prefix='/usr/lib/arm-linux-gnueabihf' if core in ('mgba','gambatte','nestopia') else '/usr/local/lib'
            path=prefix+'/libretro/'+core+'_libretro.so'
        data=same(path)
        assert data[:5]==b'\x7fELF\x01' and data[18:20]==b'\x28\x00'
        print(node.findtext('name'),path,'OK')
    same('/usr/local/bin/ga36-measure-run')
    same('/usr/local/lib/ga36-snes.so')
    same('/usr/local/lib/ga36-drastic.so')
    for n in ('ga36-drastic','ga36-ds-policy','ga36-energy'):
        path='/usr/local/bin/'+n
        board=Path(__file__).resolve().parents[1]
        assert get(new,path)==(board/('power' if n=='ga36-energy' else 'gaming')/('overlay'+path)).read_bytes()
    files=sp.check_output(['mdir','-b','-i',fat,'::/']).upper().splitlines()
    for marker in '60HZ 60HZ-PSX 60HZ-GBA 60HZ-GBC 60HZ-NES 60HZ-NDS'.split():
        assert ('::/'+marker+'.TXT').encode() in files,marker
    for marker in (b'DESEMPENHO',b'DS-55',b'DS-AUDIO',b'FPS-NDS'):
        assert b'::/'+marker+b'.TXT' not in files
    cfg=same('/home/player/drastic/config/drastic.cfg')
    assert b'show_frame_counter = 0' in cfg.splitlines()
    assert b'RAPIDO' not in get(new,'/usr/local/lib/ga36-drastic.so')
    print('PASS 0.9.1')
