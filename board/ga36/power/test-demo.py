"""Replay a late EASYROMS mount and the four optional alerts without hardware."""
from pathlib import Path
import runpy, tempfile, json, os, threading, time
from unittest.mock import patch
board=Path.cwd()/'board/ga36'
m=runpy.run_path(str(board/'power/overlay/usr/local/bin/ga36-energy'))
a=runpy.run_path(str(board/'gaming/overlay/usr/local/bin/ga36-osd'))
class Finished(Exception): pass
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)
    marker=p/'TESTE-BATERIA.TXT'
    now=[0]
    def sleep(seconds):
        now[0]+=seconds
        if now[0]==10: marker.touch()
        if now[0]>80: raise Finished
    def sample():
        return dict(capacity=90,usb=0,status='Discharging')
    def path(name):
        assert name=='/roms/TESTE-BATERIA.TXT'
        return marker
    def handler(name,**kw):return m['RotatingFileHandler'](p/'samples',**kw)
    with patch.dict(m['main'].__globals__,sample=sample,NOTICE=p/'notice',RotatingFileHandler=handler,Path=path,context=lambda:'menu' if now[0]>=15 else 'system'),patch('runpy.run_path',return_value=a),patch('time.sleep',side_effect=sleep),patch('time.monotonic',side_effect=lambda:now[0]):
        try:m['main']()
        except Finished:pass
    records=[json.loads(line) for line in (p/'samples').read_text().splitlines()]
    assert [r['demo_alert'] for r in records if 'demo_alert' in r]==[20,15,10,5]
    assert all(r['capacity']==90 and 'menu_alert' not in r for r in records)
    assert (p/'notice').read_text().split()[1:]==['5','1']
    r,w=os.pipe()
    logs=[]
    monitor=a['monitor']
    start=time.monotonic()
    clock=time.monotonic
    with patch('time.monotonic',side_effect=lambda:(clock()-start)*20):
        t=threading.Thread(target=monitor,args=(w,lambda:dict(available=True,status='Discharging',percent=90,charging=False),p/'last',0,5,logs.append,True),daemon=True)
        t.start()
        time.sleep(5.8)
        os.close(r)
        t.join(1)
        os.close(w)
    assert not t.is_alive()
    triggered=[s for s in logs if s.startswith('trigger TESTE')]
    assert len(triggered)==4,triggered
    print('PASS menu and game demonstration, four alerts, measured charge unchanged')
