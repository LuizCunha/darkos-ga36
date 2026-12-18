"""Build a personal Beta 6 from the verified panel2 Beta 5 regular file."""
import hashlib, os, shutil, subprocess, sys, tempfile
from pathlib import Path

board=Path(__file__).resolve().parents[1]
src,b,out=map(lambda x:Path(x).absolute(),sys.argv[1:])
if not __debug__: raise RuntimeError('Checks required')
assert src.is_file() and src.stat().st_size==2**32
core=b/'ds/desmume/desmume2015_libretro.so'
package=b/'package/drastic'
assert core.is_file() and not out.exists() and out.name.endswith('.img')
def digest(f):
    h=hashlib.sha256()
    for block in iter(lambda:f.read(1048576),b''):
        h.update(block)
    return h.hexdigest()

with src.open('rb') as f:
    assert digest(f)=='36b46fe1baf9f8d24efabdbdb195624f9d26a037fbbaeb8582444a2b97a12897'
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
    assert not fs('stat '+home)
    for sub in ('','/system','/config'):
        fs('mkdir '+home+sub)
        player(home+sub)
    with (package/'drastic').open('rb') as f:
        assert digest(f)=='caecd505c79ebb56701906e64bc9f487d9fcb03c06cb8b113a9165e2ca7c016d'
    for name in ('drastic','drastic_logo_0.raw','drastic_logo_1.raw','drastic_readme.txt',
                 'game_database.xml','system/drastic_bios_arm7.bin','system/drastic_bios_arm9.bin'):
        put(home+'/'+name,(package/name).read_bytes(),'0755' if name=='drastic' else '0644')
    put(home+'/config/drastic.cfg',(board/'gaming/drastic.cfg').read_bytes())
    player(home+'/config/drastic.cfg')
    for name,target in [('backup','saves'),('savestates','states')]:
        link=home+'/'+name
        dest='/roms/'+target+'/drastic'
        fs('symlink '+link+' '+dest)
        assert dest.encode() in fs('stat '+link)
    es='/etc/emulationstation/es_systems.cfg'
    systems=ET.fromstring(fs('cat '+es))
    nds=systems.find("system[name='nds']")
    assert nds.findtext('path')=='/roms/nds'
    nds.find('fullname').text='Nintendo DS - DeSmuME'
    alt=ET.fromstring(ET.tostring(nds))
    for tag,value in dict(name='drastic',fullname='Nintendo DS - DraStic (experimental)',
                          extension='.nds .NDS',command='/usr/local/bin/ga36-drastic %ROM%').items():
        alt.find(tag).text=value
    systems.append(alt)
    put(es,ET.tostring(systems,encoding='utf-8',xml_declaration=True)+b'\n')
    assert len(ET.fromstring(fs('cat '+es)).findall("system[path='/roms/nds']"))==2
    version=fs('cat /etc/ga36-version')
    assert b'Beta 5' in version
    put('/etc/ga36-version',version.replace(b'Beta 5',b'Beta 6').replace(b'2026-12-15',b'2026-12-17'),'0644')
    note=run('mtype','-i','fat','::/LEIA-ME.txt').replace(b'Beta 5',b'Beta 6')
    note=note.split(b'DS: FPS-NDS.TXT')[0]
    note+=b'\r\nDS: jogos .nds em nds. Escolha DeSmuME ou DraStic experimental no menu. FN + Start sai.\r\nDraStic: R3 troca telas, L3 menu, R2 toque. Saves em saves/drastic, estados em states/drastic.\r\nDeSmuME: 2 threads, sem descarte. NDS-JIT32.TXT opcional. DESEMPENHO.txt ativa registros.\r\n'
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
