"""Read only image files. Compare RC1 launchers and cores against the verified base."""
import sys, subprocess as sp, tempfile, xml.etree.ElementTree as ET
from pathlib import Path
if not __debug__: raise RuntimeError("Assertions required")
base,rc=map(Path,sys.argv[1:])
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
    assert b'v0.9 RC1' in get(new,'/etc/ga36-version')
    def same(path):
        data=get(new,path)
        assert data and data==get(old,path),path
        return data
    es=ET.fromstring(same('/etc/emulationstation/es_systems.cfg'))
    expected='nes snes gb gba megadrive psx mastersystem gamegear gbc drastic nds'.split()
    assert [v.findtext('name') for v in es]==expected
    fat=str(rc)+'@@2281701376'
    for node in es:
        folder=node.findtext('path')
        assert folder.startswith('/roms/')
        sp.check_output(['mdir','-i',fat,'::/'+folder[6:]])
        cmd=node.findtext('command').split()
        assert '%ROM%' in cmd
        same(cmd[0])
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
    cfg=get(new,'/home/player/drastic/config/drastic.cfg')
    assert b'show_frame_counter = 0' in cfg.splitlines()
    assert b'RAPIDO' not in get(new,'/usr/local/lib/ga36-drastic.so')
    print('PASS RC1')
