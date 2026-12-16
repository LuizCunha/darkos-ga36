"""Build a personal Beta 5 from the verified panel2 Beta 4 regular file."""
import hashlib, lzma, os, shutil, subprocess, sys, tempfile
from pathlib import Path

board=Path(__file__).resolve().parents[1]
src,core,out=map(lambda x:Path(x).absolute(),sys.argv[1:])
if not __debug__: raise RuntimeError('Checks required')
assert src.is_file() and src.stat().st_size==2**32
assert core.is_file() and not out.exists() and out.name.endswith('.img.xz')
def digest(f):
    h=hashlib.sha256()
    for block in iter(lambda:f.read(1048576),b''):
        h.update(block)
    return h.hexdigest()

with src.open('rb') as f:
    assert digest(f)=='b2061048712d46bdcb20e4f69facc7d40f87d513a224ca846477637ffe9661db'
assert shutil.disk_usage('/dev/shm').free>5*1024**3
with tempfile.TemporaryDirectory(dir='/dev/shm') as d:
    os.chdir(d)
    def run(*args):
        return subprocess.check_output(args)
    def fs(cmd):
        return run('debugfs','-w','-R',cmd,'root')
    def put(path,data,mode):
        Path('payload').write_bytes(data)
        assert fs('stat '+path)
        fs('rm '+path)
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
    version=fs('cat /etc/ga36-version')
    assert b'Beta 4' in version
    put('/etc/ga36-version',version.replace(b'Beta 4',b'Beta 5').replace(b'2026-12-14',b'2026-12-15'),'0644')
    note=run('mtype','-i','fat','::/LEIA-ME.txt').replace(b'Beta 4',b'Beta 5')
    note+=b'\r\nDS: descarte adaptativo por padrao. Use apenas um NDS-SKIP1.TXT, NDS-SKIP2.TXT ou NDS-SKIP3.TXT para descarte fixo. NDS-FULL.TXT tem prioridade.\r\n'
    Path('payload').write_bytes(note)
    run('mcopy','-o','-i','fat','payload','::/LEIA-ME.txt')
    assert run('mtype','-i','fat','::/LEIA-ME.txt')==note
    run('e2fsck','-fn','root')
    run('fsck.fat','-n','fat')
    h=hashlib.sha256()
    out.parent.mkdir(parents=True,exist_ok=True)
    with lzma.open(out,'xb',preset=1) as stream:
        for part in ['boot','root','fat']:
            with open(part,'rb') as f:
                for block in iter(lambda:f.read(1048576),b''):
                    h.update(block)
                    stream.write(block)
    with lzma.open(out,'rb') as f:
        assert digest(f)==h.hexdigest() and f.tell()==2**32
    print(h.hexdigest(),out.stem)
    with out.open('rb') as f:
        print(digest(f),out.name)
