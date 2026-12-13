from pathlib import Path
import runpy, tempfile, os, json
from unittest.mock import patch
board=Path.cwd()/'board/ga36'
m=runpy.run_path(str(board/'power/overlay/usr/local/bin/ga36-energy'))
a=runpy.run_path(str(board/'gaming/overlay/usr/local/bin/ga36-osd'))
class Finished(Exception):pass
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)
    rows=iter([('menu',20),('menu',15),('psx/pcsx_rearmed',11),('menu',6),('menu',5)])
    def nap(n):
        assert 0 < n <= 5
    def sample():
        global scene
        try: scene,level=next(rows)
        except StopIteration: raise Finished
        return dict(capacity=level,usb=0,status='Discharging')
    original=m['RotatingFileHandler']
    def handler(name,**kw):return original(p/'samples',**kw)
    with patch.dict(m['main'].__globals__,sample=sample,NOTICE=p/'notice',RotatingFileHandler=handler,context=lambda:scene),patch('runpy.run_path',return_value=a),patch('time.sleep',side_effect=nap),patch('time.monotonic',side_effect=[0,0,0,0,5,5,5,10,10,10,15,15,15,20,20,20,25]):
        try:m['main']()
        except Finished:pass
    records=[json.loads(line) for line in (p/'samples').read_text().splitlines()]
    assert [r['seconds'] for r in records]==[0,5,10,15,20]
    assert [r['capacity'] for r in records if 'menu_alert' in r]==[20,15,6,5]
    print('PASS ARM service: menu -> PSX -> menu, 5 s, log and notices')
