from pathlib import Path
import subprocess as sp, hashlib, json, os, shutil, tempfile
r=Path('/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36')
base=Path('/home/lcunha/ga36-build/sync-image-20261212/image-debian-k76eoi5j')
b=base.parents[1]/'analog60-20261212'
def run(*args):return sp.check_output(args,text=True).strip()
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(2**20),b''):h.update(chunk)
 return h.hexdigest()
m=json.loads((base/'image-manifest.json').read_text())
src=base/m['variants'][0]['file']
assert digest(src)=='c9f0d5cbf6934079d8b52835bd57178f2292dc13a67b217820ac61664b8b58b4'
d=Path(tempfile.mkdtemp(dir=b));os.chdir(d)
print(d,flush=True)
root=d/'root.ext4';fat=d/'games.fat32'
for name,key in [(root,'rootfs_partition_sha256'),(fat,'games_partition_sha256')]:
 assert digest(base/name.name)==m[key]
 sp.run(['cp','--sparse=always',base/name.name,name],check=True)
o=r/'board/ga36/gaming/overlay'
files={n:o/n for n in ['usr/local/bin/ga36-run-core','usr/local/bin/ga36-measure-run','etc/retroarch/ga36/mgba-sync-thread.cfg','etc/retroarch/ga36/sync-audio-thread.cfg']}
files['usr/local/lib/ga36-flip.so']=b.parent/'cadence-20261212/ga36-flip.so'
for extra in ['ga36-snes.so','snes9x2005_libretro.so']:files['usr/local/lib/'+extra]=b.parent/'analog60-20261212'/extra
for profile in ['mgba-sync','mgba-log','sync-audio','snes-dpad']:
 n='etc/retroarch/ga36/'+profile+'.cfg';files[n]=o/n
import runpy
pt='opt/emulationstation/resources/locale/pt/emulationstation2.po'
catalog=d/'pt.po'
catalog.write_text(runpy.run_path(str(r/'board/ga36/runtime/normalize-catalog.py'))['game_count']((base/'root'/pt).read_text()))
assert '%i JOGOS DISPONÍVEIS' in catalog.read_text()
files[pt]=catalog
files['usr/local/sbin/ga36-expand-roms']=r/'board/ga36/integration/overlay/usr/local/sbin/ga36-expand-roms'
def debug(cmd):return run('debugfs','-w','-R',cmd,root)
for n,p in files.items():
 shutil.copyfile(p,'payload')
 if n.startswith(('usr/local/bin/','usr/local/sbin/')) or n==pt or n.endswith(('/mgba-sync.cfg','/mgba-log.cfg','/sync-audio.cfg')):debug('rm /'+n)
 debug('write payload /'+n)
 mode='0755' if n.startswith('usr/') else '0644'
 debug('set_inode_field /'+n+' mode 010'+mode)
 assert 'Mode:  '+mode in run('debugfs','-R','stat /'+n,root)
 assert sp.check_output(['debugfs','-R','cat /'+n,root])==p.read_bytes()
for n in ['usr/local/lib/libretro/snes9x2005_libretro.so','usr/bin/retroarch']:
 assert sp.check_output(['debugfs','-R','cat /'+n,root])==(base/'root'/n).read_bytes()
run('e2fsck','-fn',root)
run('mdel','-i',fat,'::/TESTE-SINCRONIA.txt')
run('mdir','-i',fat,'::/DESEMPENHO.txt')
Path('payload').write_text('SNES 60 Hz preview for 60 s. Renamed to TESTADO.TXT on first SNES launch. Rename TESTADO.TXT to 60HZ.TXT only after a successful preview. Remove 60HZ.TXT to disable. Keep DESEMPENHO.txt.\r\n')
run('mcopy','-i',fat,'payload','::/PREVIA60.TXT')
assert 'SNES 60 Hz preview' in run('mtype','-i',fat,'::/PREVIA60.TXT')
run('fsck.vfat','-n',fat)
image=b/'analog.img'
with image.open('xb') as dst:
 for source,length in [(src,134217728),(root,2147483648),(fat,2013265920)]:
  with source.open('rb') as f:
   for _ in range(length//65536):
    chunk=f.read(65536);assert len(chunk)==65536
    if chunk.count(0)==65536:dst.seek(65536,1)
    else:dst.write(chunk)
 dst.truncate()
assert image.stat().st_size==4294967296
with image.open('rb') as f,src.open('rb') as s:
 assert f.read(134217728)==s.read(134217728)
 for part in (root,fat):
  h=hashlib.sha256()
  for _ in range(part.stat().st_size//1048576):h.update(f.read(1048576))
  assert h.hexdigest()==digest(part)
report=dict(revision=run('git','-c','safe.directory='+str(r),'-C',r,'rev-parse','HEAD'),base_sha256=m['variants'][0]['image_sha256'],sha256=digest(image),size=image.stat().st_size,root_sha256=digest(root),fat_sha256=digest(fat),files={n:digest(p) for n,p in files.items()},boot_prefix_unchanged=True,markers=['DESEMPENHO.txt','PREVIA60.TXT'],physical_test='pending')
(b/'analog.json').write_text(json.dumps(report,indent=2)+'\n')
os.chmod(image,0o600)
shutil.chown(image,'lcunha','lcunha')
print(report['sha256'])
assert d.resolve().parent==b.resolve()
for p in [root,fat,d/'payload',catalog]:p.unlink()
os.chdir(b);d.rmdir()
