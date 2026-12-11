"""Real FAT32 fixtures only; no mount, loop or physical device."""
import argparse, contextlib, hashlib, io, json, pathlib, runpy, shlex, struct, subprocess, tempfile
parser=argparse.ArgumentParser()
parser.add_argument('--repo',required=True)
parser.add_argument('--work-dir',required=True)
parser.add_argument('--fsck-command',default='fsck.vfat')
args=parser.parse_args(); repo=pathlib.Path(args.repo)
api=runpy.run_path(str(repo/'board/ga36/integration/overlay/usr/local/sbin/ga36-expand-roms'))
copy=runpy.run_path(str(repo/'board/ga36/image/assemble.py'))['copy_sparse']
work=pathlib.Path(tempfile.mkdtemp(prefix='fsinfo-tests-',dir=args.work_dir))
base=work/'base.fat'
with base.open('xb') as f:f.truncate(128*1024**2)
def run(*cmd):return subprocess.run(list(map(str,cmd)),check=True,capture_output=True)
run('mkfs.vfat','-F','32','-n','EASYROMS',base)
payload=work/'save.dat';payload.write_bytes(bytes(range(256))*4096)
run('mmd','-i',base,'::/saves');run('mcopy','-i',base,payload,'::/saves/long filename.srm')
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
with base.open('rb') as f:boot=f.read(512)
info=struct.unpack_from('<H',boot,48)[0]*512
backup=(struct.unpack_from('<H',boot,50)[0]*512)+info
reserved=struct.unpack_from('<H',boot,14)[0]*512
fat_length=struct.unpack_from('<I',boot,36)[0]*512
def fixture(name,delta=0):
    p=work/(name+'.fat')
    with p.open('xb') as f:f.truncate(base.stat().st_size);copy(base,f,0)
    if delta:
        with p.open('r+b') as f:
            f.seek(info+488);old=struct.unpack('<I',f.read(4))[0]
            f.seek(info+488);f.write(struct.pack('<I',old+delta))
    return p
def check(p):
    with (work/'checks.txt').open('a') as log,contextlib.redirect_stdout(log):
        return api['check_fat'](p,work/(p.stem+'-state'),shlex.split(args.fsck_command))
results=[]
p=fixture('clean');before=digest(p);assert check(p) is False;assert digest(p)==before
results.append('clean volume unchanged')
for delta in (1,-1):
    p=fixture('drift-'+str(delta),delta)
    old=p.read_bytes();assert check(p) is True;new=p.read_bytes()
    allowed=set(range(info+488,info+492))|set(range(backup+488,backup+492))
    changes={i for i,(a,b) in enumerate(zip(old,new)) if a!=b}
    assert changes and changes<=allowed,changes
    restored=work/(p.stem+'-save.dat')
    run('mcopy','-i',p,'::/saves/long filename.srm',restored)
    assert digest(restored)==digest(payload)
    after=digest(p);assert check(p) is False;assert digest(p)==after
    results.append('count '+str(delta)+': only count fields changed, save preserved, retry no-op')
for case in ('orphan','dirty','bad-signature','bad-backup'):
    p=fixture(case,1)
    with p.open('r+b') as f:
        if case=='orphan':
            for offset in (reserved+10000*4,reserved+fat_length+10000*4):
                f.seek(offset);assert f.read(4)==b'\0'*4
                f.seek(offset);f.write(struct.pack('<I',0x0fffffff))
        elif case=='dirty':
            f.seek(65);f.write(b'\x01')
        elif case=='bad-signature':
            f.seek(info);f.write(b'BAD!')
        else:
            f.seek(backup);f.write(b'BAD!')
    before=digest(p)
    try:check(p)
    except RuntimeError:pass
    else:raise AssertionError('Unsafe volume accepted: '+case)
    assert digest(p)==before,case
    results.append(case+': refused without writing')
report={'status':'PASS','directory':str(work),'fsck_command':shlex.split(args.fsck_command),
        'checks':results,'save_sha256':digest(payload),'physical_devices_used':False}
(work/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
