"""Replay the observed diagnostic and exercise the production boot path on a sparse file."""
from pathlib import Path
import tempfile,subprocess as sp,struct,runpy,json,hashlib
from unittest.mock import patch
g=Path('/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36/board/ga36')
api=runpy.run_path(str(g/'integration/overlay/usr/local/sbin/ga36-expand-roms'))
base=Path('/home/lcunha/ga36-build')
b=base/'beta08-20261213'
root=base/'sync-image-20261212/image-debian-k76eoi5j/root'
src=base/'fat64-20261210/expand64-2hwppx3l/grown.fat'
cmd=['qemu-arm-static','-L',str(root),str(root/'usr/sbin/fsck.fat')]
diagnostic="""fsck.fat 4.2 (2021-01-31)
There are differences between boot sector and its backup.
This is mostly harmless. Differences: (offset:original/backup)
  65:01/00
  Not automatically fixing this.
Dirty bit is set. Fs was not properly unmounted and some data may be corrupt.
 Automatically removing dirty bit.
Leaving filesystem unchanged.
/dev/mmcblk0p2: 29 files, 4805/14681308 clusters"""
assert api['reset_diagnostic'](sp.CompletedProcess([],1,diagnostic),'/dev/mmcblk0p2')==(14676503,14676503,14681308)
results={}
with tempfile.TemporaryDirectory(dir=b) as tmp:
 d=Path(tmp);p=d/'virtual.fat'
 assert src.is_file() and not src.is_symlink()
 sp.run(['cp','--sparse=always',src,p],check=True)
 assert p.is_file() and not p.is_symlink()
 n=117682176
 actual=n*512
 assert p.stat().st_size==actual
 with p.open('rb') as f:boot=f.read(512)
 assert struct.unpack_from('<I',boot,32)[0]*512==actual-1048576
 info=struct.unpack_from('<H',boot,48)[0]*512
 def check(case,expected):
  with patch.object(sp,'run',wraps=sp.run) as calls:
   assert api['ready_volume'](p,d,n,n,actual,cmd)
   assert calls.call_count==expected
   assert all(c.args[0]==cmd+['-n',str(p)] for c in calls.call_args_list)
  results[case]=expected
  with p.open('rb') as f:assert f.read(512)==boot
 assert not api['ready_volume'](p,d,3932160,n,actual,cmd)
 assert not api['ready_volume'](p,d,n,n,actual-512,cmd)
 assert not api['ready_volume'](p,d,n+4096,n+4096,actual+2097152,cmd)
 check('normal',1)
 for case in ['reset','reset-stale','reset-unknown']:
  with p.open('r+b') as f:
   f.seek(65);f.write(b'\1')
   f.seek(info+488);count=struct.unpack('<I',f.read(4))[0]
   if case!='reset':
    f.seek(info+488);f.write(struct.pack('<I',0xffffffff if case=='reset-unknown' else count+1))
  check(case,2)
 check('retry',1)
report=dict(passed=True,physical_devices=False,observed_reset_parsed=True,volume_bytes=actual-1048576,fsck_arm_calls=results)
(b/'boot64.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
