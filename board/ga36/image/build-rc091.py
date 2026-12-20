"""Build a personal RC1 from the verified panel2 Beta 6.6 regular file."""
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
    assert digest(f)=='c97ea6903698a146d91a638858f1b0cc35abc3ab33ea29f6b32613ad6830c215'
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
    assert all(k in data for k in (b'AUTO',b'CPU',b'ESTAVEL',b'GA36 timing',b'GA36 PCM',b'GA36 KMS',b'GA36 pad ready'))
    put('/usr/local/lib/ga36-drastic.so',data,'0755')
    es='/etc/emulationstation/es_systems.cfg'
    systems=ET.fromstring(fs('cat '+es))
    a=systems.find("system[name='drastic']")
    bcore=systems.find("system[name='nds']")
    assert a.findtext('path')==bcore.findtext('path')=='/roms/nds'
    assert b'GA36_PANEL' in fs('cat /usr/local/lib/ga36-snes.so')
    assert b'RAPIDO' not in data and b'toggle_latency' not in data
    assert list(systems).index(a)<list(systems).index(bcore)
    cfg='/home/player/drastic/config/drastic.cfg'
    settings=fs('cat '+cfg)
    for value in [b'threaded_3d = 1',b'frameskip_type = 0',b'frameskip_value = 0',b'enable_sound = 1',b'show_frame_counter = 1']:
        assert value in settings.splitlines()
    put(cfg,settings.replace(b'show_frame_counter = 1',b'show_frame_counter = 0'))
    for field in ('uid','gid'):
        fs('set_inode_field '+cfg+' '+field+' 1000')
    assert fs('stat '+cfg).count(b'1000')>=2
    assert not fs('stat /home/player/drastic/config/ga36-video63')
    run('mdel','-i','fat','::/FPS-NDS.TXT')
    version=fs('cat /etc/ga36-version')
    assert b'Beta 6.6' in version
    put('/etc/ga36-version',version.replace(b'Beta 6.6',b'RC1'))
    note=run('mtype','-i','fat','::/LEIA-ME.txt').replace(b'Beta 6.6',b'RC1')
    note=note.split(b'NES e DS')[0].replace(b'Para coleta de desempenho crie',b'Coleta ativa. Para desativar, renomeie')
    note+=b'NES e DS configurados para 60 Hz. Use arquivos .nds extraidos na pasta nds.\r\n'
    note+=b'DraStic (preferencial): video AUTO, audio ESTAVEL, ganho TOTAL, sem descarte de quadros.\r\n'
    note+=b'FN + R1 alterna AUTO/CPU. FN + L1 curto alterna TOTAL/BAIXO. Segure para consultar ESTAVEL.\r\n'
    note+=b'L2 alterna uma/duas telas. R3 troca telas. L3 abre o menu. R2 toca. FN + Start sai.\r\n'
    note+=b'Partidas em saves/drastic e estados em states/drastic. DeSmuME alternativo aceita .nds e ZIP.\r\n'
    note+=b'DS-55.TXT na raiz desativa 60 Hz no DraStic. DS-AUDIO.TXT desativa o ajuste adaptativo.\r\n'
    Path('payload').write_bytes(note)
    run('mcopy','-o','-i','fat','payload','::/LEIA-ME.txt')
    assert run('mtype','-i','fat','::/LEIA-ME.txt')==note
    Path('payload').write_bytes(b'Diagnostico RC1. Remova para desativar.\r\n')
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
