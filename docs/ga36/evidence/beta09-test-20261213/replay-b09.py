"""Exercise the installed brightness functions on temporary files only."""
import runpy, tempfile, subprocess, json
from pathlib import Path
from unittest.mock import patch

result=[]
with tempfile.TemporaryDirectory() as d:
    folder=Path(d)
    for script in ('ga36-volume-keys','ga36-power'):
        source=subprocess.check_output(['debugfs','-R','cat /usr/local/bin/'+script,'root-after-performance.ext4'])
        assert source.startswith(b'#!/usr/bin/python3')
        (folder/script).write_bytes(source)
    adjust=runpy.run_path(str(folder/'ga36-volume-keys'))['adjust']
    brightness=runpy.run_path(str(folder/'ga36-power'))['brightness']
    (folder/'max_brightness').write_text('10')
    for start in range(1,11):
        row={'raw':start}
        for action in ('down','up'):
            (folder/'brightness').write_text(str(start))
            with patch.dict(adjust.__globals__,fn_held=lambda:True,publish=lambda *args:None),patch('runpy.run_path',return_value={'brightness':lambda value=None:brightness(value,folder)}),patch('builtins.print'):
                adjust(action)
            row[action]=int((folder/'brightness').read_text())
        result.append(row)
print(result)
assert all(r['down']==r['raw'] and r['up']==min(10,r['raw']+1) for r in result)
Path('brightness.json').write_text(json.dumps(result,indent=2)+'\n')
