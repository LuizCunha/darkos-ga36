"""Measure publication to pipe only, using temporary files and ARM or host Python."""
import os, runpy, select, tempfile, threading, time
from pathlib import Path

board = Path(__file__).resolve().parents[2]
api = runpy.run_path(str(board/'gaming/overlay/usr/local/bin/ga36-osd'))
publish = runpy.run_path(str(board/'audio/overlay/usr/local/bin/ga36-volume-keys'))['publish']
with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    path = root/'level'
    watch = api['watch_levels'](path)
    print('inotify',watch is not None)
    if watch is not None:
        os.close(watch)
    rd,wr = os.pipe()
    thread = threading.Thread(target=api['monitor'],args=(wr,lambda:None,path,60),daemon=True)
    thread.start()
    delays = []
    try:
        time.sleep(.25)
        for level in list(range(10,101,10))+list(range(100,9,-10)):
            time.sleep(.037)
            start = time.monotonic()
            publish('Brilho',level,root)
            assert select.select([rd],[],[],1)[0]
            assert os.read(rd,256).decode() == f'SHOW_MSG Brilho: {level}%\n'
            delays.append(1000*(time.monotonic()-start))
    finally:
        os.close(rd)
        thread.join(1)
        os.close(wr)
    assert not thread.is_alive()
    print('messages',len(delays),'mean ms',sum(delays)/len(delays),'max ms',max(delays))
