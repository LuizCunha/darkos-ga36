import argparse, hashlib, json, os, pathlib, subprocess
parser=argparse.ArgumentParser()
parser.add_argument('--report', required=True)
parser.add_argument('--arm-root', required=True)
parser.add_argument('--output', required=True)
args=parser.parse_args()
report=json.loads(pathlib.Path(args.report).read_text())
disk=pathlib.Path(report['directory'])/'disk.img'
def digest_allocated():
    h=hashlib.sha256();size=disk.stat().st_size;pos=0
    with disk.open('rb') as f:
        while pos<size:
            try:a=os.lseek(f.fileno(),pos,os.SEEK_DATA)
            except OSError as e:
                if e.errno==6:break
                raise
            b=min(os.lseek(f.fileno(),a,os.SEEK_HOLE),size)
            h.update(str((a,b)).encode());f.seek(a)
            while a<b:
                buf=f.read(min(1048576,b-a));assert buf;h.update(buf);a+=len(buf)
            pos=b
    return h.hexdigest()
before=digest_allocated()
cases=[('wrong-partition',['-n','1','-s','60252225536']),
       ('shrink',['-n','2','-s','2013265920']),
       ('past-partition-boundary',['-n','2','-s','60253274624']),
       ('unaligned',['-n','2','-s','60252225537'])]
results=[]
for name,resize_args in cases:
    p=subprocess.run(report['resizer']+resize_args+[str(disk)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    assert p.returncode>0,(name,p.returncode)
    assert digest_allocated()==before,name
    results.append({'case':name,'returncode':p.returncode,'output':p.stdout.strip(),'allocated_extents_unchanged':True})
root=args.arm_root
p=subprocess.run(['qemu-arm-static','-L',root,root+'/usr/sbin/fsck.vfat','-n',str(disk.parent/'grown.fat')],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
assert p.returncode==0,p.stdout
out={'status':'PASS','rejections':results,'arm_fsck':p.stdout.strip()}
pathlib.Path(args.output).write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
