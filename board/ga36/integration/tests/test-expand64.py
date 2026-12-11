"""Integration test: regular sparse files only, no loop devices or mounts."""
import argparse, contextlib, hashlib, json, os, pathlib, runpy, shlex, struct, subprocess, tempfile

parser = argparse.ArgumentParser()
parser.add_argument('--repo', required=True)
parser.add_argument('--resizer', required=True, help='Command, optionally prefixed by qemu-arm-static -L ROOT')
parser.add_argument('--work-dir', required=True)
parser.add_argument('--stale-fsinfo', action='store_true')
parser.add_argument('--fsck-command', default='fsck.vfat')
args = parser.parse_args()
repo = pathlib.Path(args.repo)
plan = runpy.run_path(str(repo/'board/ga36/integration/overlay/usr/local/sbin/ga36-expand-roms'))['plan']
grow_partition = runpy.run_path(str(repo/'board/ga36/integration/overlay/usr/local/sbin/ga36-expand-roms'))['grow_partition']
check_fat = runpy.run_path(str(repo/'board/ga36/integration/overlay/usr/local/sbin/ga36-expand-roms'))['check_fat']
copy_sparse = runpy.run_path(str(repo/'board/ga36/image/assemble.py'))['copy_sparse']
work = pathlib.Path(tempfile.mkdtemp(prefix='expand64-', dir=args.work_dir))
disk, fat = work/'disk.img', work/'games.fat'
total, start, old = 62534975488, 4456448, 3932160
resizer = shlex.split(args.resizer)
def run(*cmd):
    cmd = list(map(str, cmd))
    with (work/'commands.log').open('a') as log:
        log.write(shlex.join(cmd)+'\n'); log.flush()
        subprocess.run(cmd, check=True, stdout=log, stderr=subprocess.STDOUT)

mbr = bytearray(512); mbr[510:] = b'\x55\xaa'
struct.pack_into('<I', mbr, 440, 0x36474144)
for i, typ, offset, size in [(0, 0x83, 262144, 4194304), (1, 0x0b, start, old)]:
    struct.pack_into('<B3sB3sII', mbr, 446+i*16, 0, b'\xfe\xff\xff', typ, b'\xfe\xff\xff', offset, size)
_, new = plan(mbr, total)
assert new*512 == 60253274112
with fat.open('xb') as f: f.truncate(old*512)
run('mkfs.vfat', '-F', '32', '-n', 'EASYROMS', fat)
run('mmd', '-i', fat, '::/saves', '::/saves/subfolder', '::/nes')
payload = work/'payload.bin'; payload.write_bytes(bytes(range(256))*65537+b'end')
expected = hashlib.sha256(payload.read_bytes()).hexdigest()
paths = ['::/saves/subfolder/save with long filename.srm', '::/nes/test game.bin']
for name in paths: run('mcopy', '-i', fat, payload, name)
empty = work/'empty'; empty.touch()
run('mcopy', '-i', fat, empty, '::/saves/empty.dat')
if args.stale_fsinfo:
    with fat.open('r+b') as f:
        boot = f.read(512)
        offset = struct.unpack_from('<H', boot, 48)[0]*512+488
        f.seek(offset); count = struct.unpack('<I', f.read(4))[0]
        f.seek(offset); f.write(struct.pack('<I', count+1))
with (work/'commands.log').open('a') as log, contextlib.redirect_stdout(log):
    corrected = check_fat(fat, work/'state', shlex.split(args.fsck_command))
assert corrected == args.stale_fsinfo
with disk.open('xb') as f:
    f.truncate(total); f.write(mbr)
    f.seek(4096); f.write(b'BOOT-PRESERVE')
    f.seek(134217728); f.write(b'ROOT-PRESERVE')
    copy_sparse(fat, f, start*512)
grow_partition(disk, bytes(mbr), total)
with disk.open('rb') as f: after_parted = f.read(512)
run(*resizer, '-n', '2', '-s', new*512-1048576, disk)
with disk.open('rb') as f: after_resize = f.read(512)
assert after_resize == after_parted, 'FAT resizer altered the MBR'
grow_partition(disk, after_resize, total)
with disk.open('rb') as f:
    grown = f.read(512)
    assert plan(grown, total) == (new, new)
    assert grown[:474] == mbr[:474] and grown[478:] == mbr[478:]
    f.seek(4096); assert f.read(13) == b'BOOT-PRESERVE'
    f.seek(134217728); assert f.read(13) == b'ROOT-PRESERVE'
    f.seek(start*512); boot = f.read(512)
    fat_bytes = struct.unpack_from('<I', boot, 32)[0]*512
    assert 0 <= new*512-fat_bytes < 2*1048576
# Extract only allocated extents of partition 2, retaining a sparse file.
grown_fat = work/'grown.fat'
with disk.open('rb') as src, grown_fat.open('xb') as dst:
    dst.truncate(new*512); pos = start*512; end = pos+new*512
    while pos < end:
        try: a = os.lseek(src.fileno(), pos, os.SEEK_DATA)
        except OSError as e:
            if e.errno == 6: break
            raise
        if a >= end: break
        b = min(os.lseek(src.fileno(), a, os.SEEK_HOLE), end)
        src.seek(a); dst.seek(a-start*512)
        while a < b:
            data = src.read(min(1048576, b-a)); assert data
            dst.write(data); a += len(data)
        pos = b
run('fatlabel', grown_fat, 'EASYROMS')
with (work/'commands.log').open('a') as log, contextlib.redirect_stdout(log):
    check_fat(grown_fat, work/'state', shlex.split(args.fsck_command))
for index, name in enumerate(paths):
    restored = work/f'restored-{index}.bin'
    run('mcopy', '-i', grown_fat, name, restored)
    assert hashlib.sha256(restored.read_bytes()).hexdigest() == expected
run('mcopy', '-i', grown_fat, '::/saves/empty.dat', work/'restored-empty')
assert (work/'restored-empty').stat().st_size == 0
run('mcopy', '-i', grown_fat, payload, '::/saves/new save after expansion.srm')
run('mcopy', '-i', grown_fat, '::/saves/new save after expansion.srm', work/'new-save')
assert hashlib.sha256((work/'new-save').read_bytes()).hexdigest() == expected
with (work/'commands.log').open('a') as log, contextlib.redirect_stdout(log):
    check_fat(grown_fat, work/'state', shlex.split(args.fsck_command))
report = dict(status='PASS', directory=str(work), disk_bytes=total, partition_bytes=new*512,
              fat_bytes=fat_bytes, reserved_bytes=new*512-fat_bytes,
              resizer=resizer, payload_sha256=expected, stale_fsinfo_corrected=corrected,
              allocated_disk_bytes=disk.stat().st_blocks*512,
              checks=['exact physical-card geometry in sparse regular file', 'ARM or native resizer as requested',
                      'MBR growth and retry plan', 'boot/root sentinels and other MBR entries preserved',
                      'long filename and nested save hashes preserved', 'empty file preserved',
                      'write/read after expansion', 'fsck.vfat clean after resize and new file'],
              limitations=['No physical card accessed', 'Kernel partx refresh and boot service not exercised'])
(work/'report.json').write_text(json.dumps(report, indent=2)+'\n')
print(json.dumps(report, indent=2), flush=True)
