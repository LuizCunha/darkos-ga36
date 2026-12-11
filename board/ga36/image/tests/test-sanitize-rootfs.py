import pathlib, runpy, tempfile
sanitize = runpy.run_path(str(pathlib.Path(__file__).resolve().parents[1]/'assemble.py'))['sanitize_rootfs']
with tempfile.TemporaryDirectory() as tmp:
    base = pathlib.Path(tmp); root = base/'root'; root.mkdir()
    (root/'run/systemd').mkdir(parents=True)
    (root/'keep').write_text('preserve')
    for name in ('.dockerenv', 'run/.containerenv', 'run/systemd/container'):
        (root/name).write_text('docker')
    assert len(sanitize(root)) == 3
    assert sanitize(root) == []
    assert (root/'keep').read_text() == 'preserve'
    external = base/'outside'; external.mkdir()
    (external/'.containerenv').write_text('must remain')
    (root/'run/systemd').rmdir(); (root/'run').rmdir()
    (root/'run').symlink_to(external, target_is_directory=True)
    try: sanitize(root)
    except ValueError: pass
    else: raise AssertionError('Escaping parent accepted')
    assert (external/'.containerenv').read_text() == 'must remain'
    (root/'run').unlink(); (root/'run').mkdir()
    (root/'.dockerenv').symlink_to(external/'.containerenv')
    assert sanitize(root) == ['.dockerenv']
    assert (external/'.containerenv').read_text() == 'must remain'
print('PASS: container markers removed, idempotent, unrelated data and external paths preserved')
