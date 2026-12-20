"""Build a personal Stable from the verified panel2 RC1 regular file."""
import hashlib, os, shutil, subprocess, sys, tempfile
from pathlib import Path

board=Path(__file__).resolve().parents[1]
src,out=map(lambda x:Path(x).absolute(),sys.argv[1:])
if not __debug__: raise RuntimeError('Checks required')
assert src.is_file() and src.stat().st_size==2**32
assert not out.exists() and out.name.endswith('.img')
def digest(f):
    h=hashlib.sha256()
    for block in iter(lambda:f.read(1048576),b''):
        h.update(block)
    return h.hexdigest()

with src.open('rb') as f:
    assert digest(f)=='d95231223ad604c9ee9efcacd6d3a9a0de6de13432854c715184d4e1d4abf38c'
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
    assert hashlib.sha256(fs('cat /usr/local/lib/ga36-drastic.so')).hexdigest()=='058b17d707895efb4dd1bf9d6038829d3ab7fd9c8b73c692834959bd462785fa'
    for name in ('ga36-drastic','ga36-ds-policy','ga36-energy'):
        path='/usr/local/bin/'+name
        data=(board/('power' if name=='ga36-energy' else 'gaming')/('overlay'+path)).read_bytes()
        if name=='ga36-drastic':
            subprocess.run(['sh','-n'],input=data,check=True)
        else:
            compile(data,path,'exec')
        assert b'/roms/DESEMPENHO.txt' in data
        put(path,data,'0755')
    version=fs('cat /etc/ga36-version')
    assert b'v0.9 RC1' in version
    put('/etc/ga36-version',version.replace(b'v0.9 RC1',b'v0.9 Stable'))
    run('mdel','-i','fat','::/DESEMPENHO.txt')
    note=run('mtype','-i','fat','::/LEIA-ME.txt').replace(b'v0.9 RC1',b'v0.9 Stable')
    note=note.replace(b'Coleta ativa. Para desativar, renomeie',b'Coleta opcional. Para ativar, crie')
    assert b'Coleta opcional' in note
    Path('payload').write_bytes(note)
    run('mcopy','-o','-i','fat','payload','::/LEIA-ME.txt')
    assert run('mtype','-i','fat','::/LEIA-ME.txt')==note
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
