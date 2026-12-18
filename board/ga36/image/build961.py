"""Build a personal Beta 6.1 from the verified panel2 Beta 6 regular file."""
import hashlib, os, shutil, subprocess, sys, tempfile
from pathlib import Path

board=Path(__file__).resolve().parents[1]
src,b,out=map(lambda x:Path(x).absolute(),sys.argv[1:])
if not __debug__: raise RuntimeError('Checks required')
assert src.is_file() and src.stat().st_size==2**32
core=b/'ds/desmume/desmume2015_libretro.so'
assert core.is_file() and not out.exists() and out.name.endswith('.img')
def digest(f):
    h=hashlib.sha256()
    for block in iter(lambda:f.read(1048576),b''):
        h.update(block)
    return h.hexdigest()

with src.open('rb') as f:
    assert digest(f)=='28df20f1ce8d287971c1efbe60d0e98e53c23f5104fdfc2ee582f2999c172276'
assert shutil.disk_usage('/dev/shm').free>5*1024**3
with tempfile.TemporaryDirectory(dir='/dev/shm') as d:
    os.chdir(d)
    def run(*args):
        return subprocess.check_output(args)
    def fs(cmd):
        return subprocess.check_output(['debugfs','-w','-R',cmd,'root'],stderr=subprocess.DEVNULL)
    def put(path,data,mode='0644'):
        Path('payload').write_bytes(data)
        if fs('stat '+path): fs('rm '+path)
        fs('write payload '+path)
        fs('set_inode_field '+path+' mode 010'+mode)
        assert fs('cat '+path)==data and mode.encode() in fs('stat '+path)
    with src.open('rb') as f:
        for name,size in [('boot',128),('root',2048),('fat',1920)]:
            with open(name,'wb') as dest:
                for _ in range(size):
                    block=f.read(1048576)
                    assert len(block)==1048576
                    dest.write(block)
    put('/usr/local/lib/libretro/desmume2015_libretro.so',core.read_bytes(),'0755')
    launcher='/usr/local/bin/ga36-measure-run'
    put(launcher,(board/('gaming/overlay'+launcher)).read_bytes(),'0755')
    import xml.etree.ElementTree as ET
    import ast
    for name in ('ga36-drastic','ga36-ds-policy'):
        path='/usr/local/bin/'+name
        data=(board/('gaming/overlay'+path)).read_bytes()
        if name=='ga36-ds-policy': ast.parse(data)
        else: subprocess.run(['sh','-n'],input=data,check=True)
        put(path,data,'0755')
    put('/usr/local/lib/ga36-drastic.so',(b/'release.so').read_bytes(),'0755')
    def player(path):
        for field in ('uid','gid'):
            fs('set_inode_field '+path+' '+field+' 1000')
    home='/home/player/drastic'
    put(home+'/config/drastic.cfg',(board/'gaming/drastic.cfg').read_bytes())
    player(home+'/config/drastic.cfg')
    es='/etc/emulationstation/es_systems.cfg'
    assert len(ET.fromstring(fs('cat '+es)).findall("system[path='/roms/nds']"))==2
    version=fs('cat /etc/ga36-version')
    assert b'Beta 6' in version
    put('/etc/ga36-version',version.replace(b'Beta 6',b'Beta 6.1'),'0644')
    note=run('mtype','-i','fat','::/LEIA-ME.txt').replace(b'Beta 6',b'Beta 6.1')
    note+=b'\r\nL2 alterna entre uma e duas telas. R3 troca a tela ativa ou a ordem. FN + Start sai.\r\nDS-FILTRO.TXT solicita filtro linear e sincronizacao SDL no DraStic.\r\n'
    Path('payload').write_bytes(note)
    run('mcopy','-o','-i','fat','payload','::/LEIA-ME.txt')
    assert run('mtype','-i','fat','::/LEIA-ME.txt')==note
    Path('payload').write_bytes(b'Diagnostico Beta 6. Remova para desativar.\r\n')
    run('mcopy','-o','-i','fat','payload','::/DESEMPENHO.txt')
    run('e2fsck','-fn','root')
    run('fsck.fat','-n','fat')
    h=hashlib.sha256()
    out.parent.mkdir(parents=True,exist_ok=True)
    temp=out.with_suffix('.partial')
    with temp.open('xb') as stream:
        for part in ['boot','root','fat']:
            with open(part,'rb') as f:
                for block in iter(lambda:f.read(1048576),b''):
                    h.update(block)
                    stream.write(block)
    with temp.open('rb') as f:
        assert digest(f)==h.hexdigest() and f.tell()==2**32
    assert not out.exists()
    temp.rename(out)
    print(h.hexdigest(),out.name)
