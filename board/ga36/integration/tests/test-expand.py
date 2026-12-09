import hashlib, json, os, pathlib, runpy, struct, subprocess, tempfile

source=os.environ.get('GA36_EXPAND_SCRIPT',str(pathlib.Path(__file__).resolve().parents[1]/'overlay/usr/local/sbin/ga36-expand-roms'))
plan=runpy.run_path(source)['plan']
work=pathlib.Path(tempfile.mkdtemp(prefix='expansion-test-',dir=os.environ.get('GA36_TEST_DIR',tempfile.gettempdir())))
def run(*args):
    subprocess.run([str(a) for a in args],check=True)
mbr=bytearray(512);mbr[510:]=b'\x55\xaa'
for i,typ,start,size in [(0,0x83,262144,4194304),(1,0x0b,4456448,3932160)]:
    struct.pack_into('<B3sB3sII',mbr,446+i*16,0,b'\xfe\xff\xff',typ,b'\xfe\xff\xff',start,size)
assert plan(mbr,4*1024**3)==(3932160,3932160)
old,new=plan(mbr,6*1024**3)
assert new>old
for mode in ['signature','root','third','small']:
    bad=bytearray(mbr);size=6*1024**3
    if mode=='signature':bad[510]=0
    if mode=='root':bad[450]=0
    if mode=='third':bad[478]=1
    if mode=='small':size=3*1024**3
    try:plan(bad,size)
    except ValueError:pass
    else:raise AssertionError(mode)
# Partition-table growth on a regular file, with sentinel data preserved.
disk=work/'disk.img'
with disk.open('wb') as f:
    f.truncate(6*1024**3);f.write(mbr);f.seek(4096);f.write(b'BOOT-PRESERVE');f.seek(134217728);f.write(b'ROOT-PRESERVE')
run('parted','-s',disk,'unit','s','resizepart','2',str(4456448+new-1)+'s')
with disk.open('rb') as f:
    grown=f.read(512);assert plan(grown,6*1024**3)==(new,new)
    f.seek(4096);assert f.read(13)==b'BOOT-PRESERVE'
    f.seek(134217728);assert f.read(13)==b'ROOT-PRESERVE'
# Real FAT32 growth, with content, directory and fsck validation.
fat=work/'games.fat'
with fat.open('wb') as f:f.truncate(old*512)
run('mkfs.vfat','-F','32','-n','EASYROMS',fat)
payload=work/'save.dat';payload.write_bytes(bytes(range(256))*4096)
expected=hashlib.sha256(payload.read_bytes()).hexdigest()
run('mmd','-i',fat,'::/saves')
run('mcopy','-i',fat,payload,'::/saves/test.dat')
with disk.open('r+b') as dst, fat.open('rb') as src:
    dst.seek(4456448*512)
    while True:
        data=src.read(4*1024*1024)
        if not data:break
        dst.write(data)
run('fatresize','-n','2','-s',str(new*512-1024*1024),disk)
run('parted','-s',disk,'unit','s','resizepart','2',str(4456448+new-1)+'s')
with disk.open('rb') as src, fat.open('wb') as dst:
    src.seek(4456448*512);remaining=new*512
    while remaining:
        data=src.read(min(4*1024*1024,remaining));assert data
        dst.write(data);remaining-=len(data)
run('fatlabel',fat,'EASYROMS')
run('fsck.vfat','-n',fat)
restored=work/'restored.dat';run('mcopy','-i',fat,'::/saves/test.dat',restored)
assert hashlib.sha256(restored.read_bytes()).hexdigest()==expected
with fat.open('rb') as f:boot=f.read(512)
total=struct.unpack_from('<I',boot,32)[0]
assert 0<=new*512-total*512<2*1024*1024
report={'status':'PASS','directory':str(work),'old_bytes':old*512,'new_bytes':new*512,'fat_bytes':total*512,'checks':['same-size no-op plan','growth plan','four unsafe layouts rejected','regular-file MBR growth','boot/root sentinel preservation','real FAT32 resize','fsck clean','save hash preserved','retry plan idempotent'],'limitations':['No block device used','Kernel partition refresh and boot service require target validation']}
(work/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
