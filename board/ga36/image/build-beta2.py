"""Build a private panel2 image from the verified Beta 1 regular file."""
from pathlib import Path
import hashlib, os, runpy, shutil, struct, subprocess, sys, tempfile, zlib

board = Path(__file__).resolve().parents[1]
src, out = map(Path, sys.argv[1:])
src, out = src.resolve(), out.absolute()
assert src.is_file() and src.stat().st_size == 2**32 and not out.exists()
assert out.suffix == '.img' and __debug__
run = lambda *args: subprocess.check_output(args)
def digest(p):
    with p.open('rb') as f:
        h = hashlib.sha256()
        for block in iter(lambda: f.read(1048576), b""):
            h.update(block)
        return h.hexdigest()

def boot(prefix):
    # Android v0, no ramdisk or second stage. Preserve loader, zImage offsets and appended DTB.
    i = 88080384
    assert prefix[i:i+8] == b'ANDROID!'
    size = 6389282
    start = i+2048
    def boot_id(blob):
        return hashlib.sha1(blob[start:start+size]+struct.pack('<III',size,0,0)).digest()
    assert boot_id(prefix) == prefix[i+576:i+596]
    j = prefix.index(b'\x1f\x8b\x08\x00', start)
    stream = zlib.decompressobj(31)
    kernel = stream.decompress(prefix[j:])
    end = len(prefix)-len(stream.unused_data)
    old = b'root=/dev/mmcblk0p1 rootfstype=ext4 rootwait rw init=/sbin/init coherent_pool=4m loglevel=8'
    new = b'root=/dev/mmcblk0p1 init=/sbin/init quiet loglevel=0 rootwait rw coherent_pool=4m'
    assert kernel.count(old)==2 and len(new)<=len(old)
    assert new in (board/'kernel/Dockerfile').read_bytes()
    patched = kernel.replace(old, new.ljust(len(old)))
    gz = subprocess.check_output(['gzip','-9n'],input=patched)
    assert len(gz)==end-j and stream.eof and zlib.decompress(gz,31)==patched
    blob = bytearray(prefix)
    blob[j:end] = gz
    blob[i+576:i+596] = boot_id(blob)
    return blob

def build():
    print('Checking source',flush=True)
    assert digest(src)=='61043126f6eef3ccceeb321963bfd5f69371463fc3ee21afbcf4022ed92c427b'
    with src.open('rb') as f:
        prefix=boot(f.read(134217728))
    root, fat = Path('root.ext4'), Path('games.fat')
    for target,skip,count in [(root,128,2048),(fat,2176,1920)]:
        run('dd','if='+str(src),'of='+str(target),'bs=1M','skip='+str(skip),'count='+str(count),'conv=sparse','status=none')
    def fs(cmd):
        return subprocess.check_output(['debugfs','-w','-R',cmd,root],stderr=subprocess.DEVNULL)
    def put(path, data, mode='0644'):
        Path('payload').write_bytes(data)
        if fs('stat '+path): fs('rm '+path)
        fs('write payload '+path)
        fs('set_inode_field '+path+' mode 010'+mode)
        assert fs('cat '+path)==data and ('Mode:  '+mode).encode() in fs('stat '+path), path
    display=board/'display'
    for flags in [[],['-DGA36_SPLASH']]:
        run('arm-linux-gnueabihf-gcc','-Wall','-Werror','-static','-Os','-s',*flags,display/'ga36-screen-test.c','-o','renderer')
        print(run('qemu-arm-static','./renderer','--self-test','preview.ppm').decode())
    put('/usr/local/sbin/ga36-splash',Path('renderer').read_bytes(),'0755')
    unit='/etc/systemd/system/ga36-splash.service'
    put(unit,(display/('overlay'+unit)).read_bytes())
    link='/etc/systemd/system/sysinit.target.wants/ga36-splash.service'
    fs('symlink '+link+' ../ga36-splash.service')
    assert b'../ga36-splash.service' in fs('stat '+link)
    fs('mkdir /etc/systemd/system.conf.d')
    put('/etc/systemd/system.conf.d/80-ga36.conf',b'[Manager]\nShowStatus=no\nLogTarget=journal\n')
    assert b'name="Language" value="pt"' in fs('cat /home/player/.emulationstation/es_settings.cfg')
    normalize=runpy.run_path(str(board/'runtime/normalize-catalog.py'))['game_count']
    for lang in ['pt','br']:
        path='/opt/emulationstation/resources/locale/'+lang+'/emulationstation2.po'
        text=normalize(fs('cat '+path).decode())
        assert all(s in text for s in ('%i JOGO DISPONÍVEL','%i JOGOS DISPONÍVEIS'))
        assert 'JEU DISPONIBLE' not in text and 'JEUX DISPONIBLES' not in text
        put(path,text.encode())
    put('/etc/ga36-version',fs('cat /etc/ga36-version').replace(b'Beta 1',b'Beta 2'))
    assert b'Beta 2' in fs('cat /etc/ga36-version')
    readme=run('mtype','-i',fat,'::/LEIA-ME.txt').replace(b'Beta 1',b'Beta 2')
    Path('payload').write_bytes(readme)
    run('mcopy','-o','-i',fat,'payload','::/LEIA-ME.txt')
    assert b'Beta 2' in run('mtype','-i',fat,'::/LEIA-ME.txt')
    run('e2fsck','-fn',root)
    run('fsck.vfat','-n',fat)
    print('Writing verified partitions',flush=True)
    h=hashlib.sha256()
    with out.open('xb') as f:
        f.write(prefix)
        h.update(prefix)
        for part in (root,fat):
            with part.open('rb') as source:
                for chunk in iter(lambda:source.read(1048576),b''):
                    f.write(chunk)
                    h.update(chunk)
    assert out.stat().st_size==2**32 and digest(out)==h.hexdigest()
    print(h.hexdigest(),flush=True)

if not __debug__: raise RuntimeError('Checks must be enabled')
with tempfile.TemporaryDirectory(prefix='ga36-beta2-') as temp:
    os.chdir(temp)
    build()
