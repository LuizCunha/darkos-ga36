"""Build a personal Beta 6.6 from the verified panel2 Beta 6.5 regular file."""
import hashlib, os, shutil, subprocess, sys, tempfile
from pathlib import Path

board=Path(__file__).resolve().parents[1]
src,b,out=map(lambda x:Path(x).absolute(),sys.argv[1:])
if not __debug__: raise RuntimeError('Checks required')
assert src.is_file() and src.stat().st_size==2**32
bridge=b/'release.so'
assert bridge.is_file() and not out.exists() and out.name.endswith('.img')
def digest(f):
    h=hashlib.sha256()
    for block in iter(lambda:f.read(1048576),b''):
        h.update(block)
    return h.hexdigest()

with src.open('rb') as f:
    assert digest(f)=='a2ed7aed533cb2278a58a3100f517188e4435dfa136de512fcce14e5343a9a85'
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
    import xml.etree.ElementTree as ET
    path='/usr/local/bin/ga36-drastic'
    launcher=(board/('gaming/overlay'+path)).read_bytes()
    subprocess.run(['sh','-n'],input=launcher,check=True)
    put(path,launcher,'0755')
    data=bridge.read_bytes()
    assert data[:5]==b'\x7fELF\x01' and data[18:20]==b'\x28\x00'
    assert all(k in data for k in (b'AUTO',b'CPU',b'ESTAVEL',b'RAPIDO',b'GA36 timing',b'GA36 PCM',b'GA36 KMS',b'GA36 pad ready'))
    put('/usr/local/lib/ga36-drastic.so',data,'0755')
    es='/etc/emulationstation/es_systems.cfg'
    systems=ET.fromstring(fs('cat '+es))
    a=systems.find("system[name='drastic']")
    bcore=systems.find("system[name='nds']")
    assert a.findtext('path')==bcore.findtext('path')=='/roms/nds'
    assert b'GA36_PANEL' in fs('cat /usr/local/lib/ga36-snes.so')
    assert b'threaded_3d = 1' in fs('cat /home/player/drastic/config/drastic.cfg')
    version=fs('cat /etc/ga36-version')
    assert b'Beta 6.5' in version
    put('/etc/ga36-version',version.replace(b'Beta 6.5',b'Beta 6.6').replace(b'2026-12-19',b'2026-12-20'))
    note=run('mtype','-i','fat','::/LEIA-ME.txt').replace(b'Beta 6.5',b'Beta 6.6')
    note=note.split(b'DraStic: FN + R1')[0]
    note+=b'DraStic: FN + R1 salva perfil AUTO ou CPU. FN + L1 curto: TOTAL/BAIXO. Segure FN + L1 por 1 segundo: ESTAVEL/RAPIDO. DS-AUDIO.TXT desativa resgate antecipado e ajuste adaptativo e restaura inicio ALSA original. DS-55.TXT na raiz restaura a frequencia original ao abrir o jogo.\r\n'
    Path('payload').write_bytes(note)
    run('mcopy','-o','-i','fat','payload','::/LEIA-ME.txt')
    assert run('mtype','-i','fat','::/LEIA-ME.txt')==note
    Path('payload').write_bytes(b'Diagnostico Beta 6.6. Remova para desativar.\r\n')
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
