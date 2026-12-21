"""Build a personal v0.9.1 from the verified panel2 v0.9 Stable regular file."""
import hashlib, os, shutil, subprocess, sys, tempfile
from pathlib import Path

board=Path(__file__).resolve().parents[1]
src,key,out=map(lambda x:Path(x).absolute(),sys.argv[1:])
if not __debug__: raise RuntimeError('Checks required')
assert src.is_file() and src.stat().st_size==2**32
assert not out.exists() and out.name.endswith('.img')
def digest(f):
    h=hashlib.sha256()
    for block in iter(lambda:f.read(1048576),b''):
        h.update(block)
    return h.hexdigest()

with src.open('rb') as f:
    assert digest(f)=='948bf36b5c3a1db2754d4de560be3915989a11e4251adcfc8ec6229bac2f4733'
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
    u=board/'update'
    pub=key.read_bytes()
    run('openssl','pkey','-pubin','-in',key,'-noout')
    assert pub.startswith(b'-----BEGIN PUBLIC KEY-----')
    put('/etc/ga36-update.pub',pub)
    put('/etc/ga36-version',b'dArkOS-GA36 v0.9.1 Stable | GA36-MB V1.2 panel2\n')
    for name in ('ga36-update','ga36-update-menu'):
        data=(u/name).read_bytes()
        compile(data,name,'exec')
        put('/usr/local/bin/'+name,data,'0755')
    put('/etc/sudoers.d/ga36-update',(u/'sudoers').read_bytes(),'0440')
    system='/etc/systemd/system/'
    put(system+'emulationstation.service.d/update.conf',(u/'update.conf').read_bytes())
    for unit in ('ga36-update-boot.service','ga36-update-health.service'):
        put(system+unit,(u/unit).read_bytes())
        link=system+'multi-user.target.wants/'+unit
        fs('symlink '+link+' ../'+unit)
        assert b'symlink' in fs('stat '+link)
    es='/etc/emulationstation/es_systems.cfg'
    entry='<system><name>settings</name><fullname>Configurações</fullname><path>/opt/ga36-settings</path><extension>.ga36</extension><command>/usr/local/bin/ga36-update-menu</command><platform>ignore</platform><theme>settings</theme></system>'
    fs('mkdir /opt/ga36-settings')
    fs('set_inode_field /opt/ga36-settings mode 040755')
    put('"/opt/ga36-settings/Atualizar sistema.ga36"',b'v0.9.1\n')
    put(es,fs('cat '+es).replace(b'</systemList>',entry.encode()+b'\n</systemList>'))
    run('mmd','-i','fat','::/updates')
    note=run('mtype','-i','fat','::/LEIA-ME.txt').replace(b'v0.9 Stable',b'v0.9.1 Stable')
    note+=b'\r\nAtualizacao: copie um unico ZIP assinado para updates. Nao extraia.\r\n'
    note+=b'Configuracoes > Atualizar sistema. A verifica, START confirma, B cancela.\r\n'
    note+=b'X restaura a versao anterior. Use alimentacao externa. Nao desligue.\r\n'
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
