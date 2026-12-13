"""Experiment only: regular FAT images; never installed into firmware."""
import re,hashlib,json,pathlib,runpy,shutil,stat,struct,subprocess,tempfile
import argparse
parser=argparse.ArgumentParser()
parser.add_argument('--work-dir',required=True)
args=parser.parse_args()
r=pathlib.Path(__file__).resolve().parents[4]
api=runpy.run_path(str(r/'board/ga36/integration/overlay/usr/local/sbin/ga36-expand-roms'))
work=pathlib.Path(tempfile.mkdtemp(prefix='reset-fat-',dir=args.work_dir))
base=work/'base.fat'
with base.open('xb') as f:f.truncate(128*1024**2)
def run(*args):return subprocess.run(list(map(str,args)),check=True,capture_output=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
run('mkfs.vfat','-F','32','-n','EASYROMS',base)
payload=work/'save.srm';payload.write_bytes(bytes(range(256))*4096)
run('mmd','-i',base,'::/saves');run('mcopy','-i',base,payload,'::/saves/test.srm')
boot=base.read_bytes()[:512];info=struct.unpack_from('<H',boot,48)[0]*512
backup=struct.unpack_from('<H',boot,50)[0]*512
reserved=struct.unpack_from('<H',boot,14)[0]*512;fatlen=struct.unpack_from('<I',boot,36)[0]*512
def recover_virtual(p):
 assert p.parent==work and not p.is_symlink() and stat.S_ISREG(p.stat().st_mode)
 before=p.read_bytes();check=subprocess.run(['fsck.vfat','-n',str(p)],capture_output=True,text=True)
 (work/(p.stem+'-before.txt')).write_text(check.stdout)
 assert api['check_fat'](p,work/(p.stem+'-state'),allow_reset=True)
 after=p.read_bytes();allowed={65}|set(range(info+488,info+492))|set(range(backup+info+488,backup+info+492))
 assert {i for i,(a,b) in enumerate(zip(before,after)) if a!=b}<=allowed
 run('fsck.vfat','-n',p)
 out=work/(p.stem+'.srm');run('mcopy','-i',p,'::/saves/test.srm',out);assert sha(out)==sha(payload)
 return sha(p)
results=[]
for case in ('dirty-count','dirty-only','dirty-unknown','dirty-unknown-orphan','orphan','bad-backup','dirty-only-orphan','dirty-only-bad-backup','unknown-dirty-flags'):
 p=work/(case+'.fat');shutil.copyfile(base,p)
 with p.open('r+b') as f:
  f.seek(65);f.write(b'\1');f.seek(info+488);count=struct.unpack('<I',f.read(4))[0];f.seek(info+488);f.write(struct.pack('<I',count+(0 if case.startswith('dirty-only') else 2)))
  if case.startswith('dirty-unknown'):
   f.seek(info+488);f.write(b'\xff'*4)
  if case in ('orphan','dirty-only-orphan','dirty-unknown-orphan'):
   for offset in (reserved+10000*4,reserved+fatlen+10000*4):
    f.seek(offset);assert f.read(4)==b'\0'*4;f.seek(offset);f.write(struct.pack('<I',0x0fffffff))
  if case in ('bad-backup','dirty-only-bad-backup'):f.seek(backup+13);f.write(b'\x08')
  if case=='unknown-dirty-flags':f.seek(65);f.write(b'\x03')
 old=sha(p)
 try:result=recover_virtual(p)
 except RuntimeError:
  assert case not in ('dirty-count','dirty-only','dirty-unknown');assert sha(p)==old
  results.append(case+': rejected unchanged')
 else:
  assert case in ('dirty-count','dirty-only','dirty-unknown');assert result!=old
  if case=='dirty-only':assert result==sha(base)
  assert (work/(case+'-state')/'fsinfo-last-correction.json').is_file()
  assert api['check_fat'](p,work/'retry-state') is False;assert sha(p)==result
  results.append(case+': restricted metadata recovery, save preserved, retry unchanged')
report={'status':'PASS','results':results,'physical_devices_used':False,'tested_production_check_fat':True,'directory':str(work)}
(work/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
