import gzip, hashlib, json, pathlib, struct, sys
base=pathlib.Path(sys.argv[1])
manifest=json.loads((base/'image-manifest.json').read_text())
prefix=pathlib.Path('/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/ga36-lab/analysis/stock-first-128MiB.img')
with prefix.open('rb') as src:
    src.seek(512)
    boot_hash=hashlib.sha256(src.read(88080384-512)).hexdigest()
results=[]
for variant in manifest['variants']:
    image=base/variant['file']
    with image.open('rb') as f:
        mbr=f.read(512)
        assert mbr[510:512]==b'\x55\xaa'
        partitions=[struct.unpack_from('<II',mbr,446+i*16+8) for i in range(2)]
        assert partitions==[(262144,4194304),(4456448,3932160)]
        assert hashlib.sha256(f.read(88080384-512)).hexdigest()==boot_hash
        f.seek(88080384); assert f.read(8)==b'ANDROID!'
        for offset,size,key in [(134217728,2147483648,'rootfs_partition_sha256'),(2281701376,2013265920,'games_partition_sha256')]:
            f.seek(offset);h=hashlib.sha256();remaining=size
            while remaining:
                b=f.read(min(4*1024*1024,remaining));assert b
                h.update(b);remaining-=len(b)
            assert h.hexdigest()==manifest[key]
        f.seek(134217728+1024+56);assert f.read(2)==b'\x53\xef'
        f.seek(2281701376+82);assert f.read(8)==b'FAT32   '
    h=hashlib.sha256();size=0
    with gzip.open(base/variant['compressed_file'],'rb') as f:
        for b in iter(lambda:f.read(4*1024*1024),b''):
            h.update(b);size+=len(b)
    assert size==manifest['image_size'] and h.hexdigest()==variant['image_sha256']
    results.append({'panel':variant['panel'],'partition_bounds':'PASS','preserved_boot_region':'PASS','partition_full_hashes':'PASS','gzip_decompress_hash':'PASS','compressed_bytes':(base/variant['compressed_file']).stat().st_size})
report={'status':'file-level-validation-passed-not-hardware-boot-tested','systemd_unit_static_validation':'PASS (--man=no)','variants':results}
(base/'image-validation.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
