"""Guard and retry checks; no mounts or block devices."""
import pathlib, runpy, struct, tempfile
api = runpy.run_path(str(pathlib.Path(__file__).resolve().parents[1]/'overlay/usr/local/sbin/ga36-expand-roms'))
plan, grow = api['plan'], api['grow_partition']
mbr = bytearray(512); mbr[510:] = b'\x55\xaa'
for i, typ, start, size in [(0, 0x83, 262144, 4194304), (1, 0x0b, 4456448, 3932160)]:
    struct.pack_into('<B3sB3sII', mbr, 446+i*16, 0, b'\xfe\xff\xff', typ, b'\xfe\xff\xff', start, size)
assert plan(mbr, 4*1024**3) == (3932160, 3932160)
for mode in ['signature', 'root', 'third', 'small']:
    bad = bytearray(mbr); size = 62534975488
    if mode == 'signature': bad[510] = 0
    if mode == 'root': bad[450] = 0
    if mode == 'third': bad[478] = 1
    if mode == 'small': size = 3*1024**3
    try: plan(bad, size)
    except ValueError: pass
    else: raise AssertionError(mode)
with tempfile.TemporaryDirectory() as tmp:
    p = pathlib.Path(tmp)/'disk.img'
    p.write_bytes(mbr)
    changed = bytearray(mbr); changed[440] = 1
    p.write_bytes(changed)
    try: grow(p, mbr, 62534975488)
    except RuntimeError: pass
    else: raise AssertionError('Concurrent MBR change accepted')
    assert p.read_bytes() == changed
    p.write_bytes(mbr); grow(p, mbr, 62534975488)
    grown = p.read_bytes()
    assert grown[:474] == mbr[:474] and grown[478:] == mbr[478:]
    assert plan(grown, 62534975488) == (117682176, 117682176)
    grow(p, grown, 62534975488)
    assert p.read_bytes() == grown
print('PASS: unsafe layouts refused, concurrent change refused, exact MBR preservation, retry idempotent')
