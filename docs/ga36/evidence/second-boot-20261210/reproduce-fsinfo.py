import hashlib,json,pathlib,runpy,struct,subprocess
base=pathlib.Path('/home/lcunha/ga36-build/second-boot-fsinfo-20261210');base.mkdir(exist_ok=True)
src=pathlib.Path('/home/lcunha/ga36-build/bootfix-display-20261210-r2/image-debian-ft88uksr/games.fat32')
root=src.parent/'root'
api=runpy.run_path('/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36/board/ga36/image/assemble.py')
dst=base/'counter-drift.fat'
with dst.open('xb') as f:
    f.truncate(src.stat().st_size);api['copy_sparse'](src,f,0)
with dst.open('r+b') as f:
    boot=f.read(512)
    bps=struct.unpack_from('<H',boot,11)[0]
    info_sector=struct.unpack_from('<H',boot,48)[0]
    assert bps==512 and info_sector>0
    f.seek(info_sector*bps);info=f.read(bps)
    assert struct.unpack_from('<I',info,0)[0]==0x41615252
    assert struct.unpack_from('<I',info,484)[0]==0x61417272
    count=struct.unpack_from('<I',info,488)[0]
    assert 0<count<0xfffffffe
    f.seek(info_sector*bps+488);f.write(struct.pack('<I',count+1))
command=['qemu-arm-static','-L',str(root),str(root/'usr/sbin/fsck.vfat'),'-n',str(dst)]
result=subprocess.run(command,capture_output=True,text=True)
assert result.returncode==1 and 'Free cluster summary wrong' in result.stdout,result.stdout
assert 'Leaving filesystem unchanged' in result.stdout
report={'status':'REPRODUCED','changes':'only free-cluster count incremented by one in sparse local copy',
        'command':command,'returncode':result.returncode,'output':result.stdout,
        'physical_card_accessed':False,'path':str(dst)}
(base/'reproduction.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
