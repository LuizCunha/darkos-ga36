import runpy,subprocess as sp,tempfile,pathlib,shutil,struct,os
P=pathlib.Path
r=P('/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36')
b=P('/home/lcunha/ga36-build/cadence-20261212')
root=b.parent/'sync-image-20261212/image-debian-k76eoi5j/root'
api=runpy.run_path(str(r/'board/ga36/integration/overlay/usr/local/sbin/ga36-expand-roms'))
cmd=['qemu-arm-static','-L',str(root),str(root/'usr/sbin/fsck.fat')]
with tempfile.TemporaryDirectory(dir=b) as tmp:
 d=P(tmp);p=d/'expanded.fat'
 sp.run(['cp','--sparse=always',b.parent/'fat64-20261210/expand64-2hwppx3l/grown.fat',p],check=True)
 assert p.is_file() and not p.is_symlink()
 api['check_fat'](p,d,cmd)
 with p.open('r+b') as f:
  boot=f.read(512);f.seek(65);f.write(b'\1')
 assert api['check_fat'](p,d,cmd,allow_reset=True)
 with p.open('rb') as f:assert f.read(512)==boot
 assert not api['check_fat'](p,d,cmd,allow_reset=True)
 print('PASS expanded virtual FAT32 with ARM fsck, reset and clean retry',p.stat().st_size)
