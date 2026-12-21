"""Usage: python3 pack.py PRIVATE_KEY BASE_VERSION TARGET_VERSION OLD_TREE NEW_TREE OUTPUT.zip"""
from pathlib import Path
import runpy, sys, subprocess, tempfile, zipfile, json

def pack(key, base, target, old, new, output):
    api = runpy.run_path(str(Path(__file__).with_name('ga36-update')))
    sha = api['sha']
    files = {}
    payload = {}
    for p in Path(new).rglob('*'):
        if p.is_dir():
            continue
        name = p.relative_to(new).as_posix()
        if p.is_symlink() or name not in api['ALLOWED']:
            raise ValueError(name)
        data = p.read_bytes()
        before = (Path(old)/name).read_bytes()
        if before!=data:
            files[name] = dict(old=sha(before),new=sha(data))
            payload[name] = data
    if not files or sum(map(len,payload.values()))>api['LIMIT']-65536:
        raise ValueError('Empty or excessive update')
    with tempfile.TemporaryDirectory() as d:
        m = Path(d)/'manifest'
        m.write_text(json.dumps(dict(board=api['BOARD'],base=base,target=target,files=files),
                                sort_keys=True))
        signature = subprocess.check_output(['openssl','pkeyutl','-sign','-rawin','-inkey',key,'-in',m])
        with zipfile.ZipFile(output,'x') as z:
            z.writestr('manifest.json',m.read_bytes())
            z.writestr('signature',signature)
            for n,v in payload.items():
                z.writestr(n,v)

if __name__=='__main__':
    pack(*sys.argv[1:])
