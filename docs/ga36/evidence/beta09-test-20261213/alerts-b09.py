"""Reproduce alert decisions using a diagnostic snapshot and simulated levels."""
from pathlib import Path
import subprocess, runpy, tempfile, json
snapshot=dict(line.removeprefix('POWER_SUPPLY_').split('=',1)
              for line in Path('extracted/ga36/boot-1.txt').read_text().split('POWER_SUPPLY_NAME=axp20x-usb')[0].splitlines()
              if line.startswith('POWER_SUPPLY_'))
with tempfile.TemporaryDirectory() as d:
    p=Path(d)
    for name in ('ga36-power','ga36-osd'):
        (p/name).write_bytes(subprocess.check_output(['debugfs','-R','cat /usr/local/bin/'+name,'root-after-performance.ext4']))
    read=runpy.run_path(str(p/'ga36-power'))['battery']
    alerts=runpy.run_path(str(p/'ga36-osd'))['Alerts']()
    for field in ('type','status'):
        (p/field).write_text(snapshot[field.upper()]+'\n')
    result=[]
    for value in [int(snapshot['CAPACITY']),11,6,5]:
        (p/'capacity').write_text(str(value))
        result.append([value,alerts.check(read(p))])
    print(result)
    assert [bool(m) for _,m in result]==[True,False,False,True]
    Path('simulated-alerts.json').write_text(json.dumps(result, ensure_ascii=False,indent=2)+'\n')
