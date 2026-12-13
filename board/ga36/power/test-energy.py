import runpy, tempfile
from pathlib import Path
here=Path(__file__).parent
api=runpy.run_path(str(here/'overlay/usr/local/bin/ga36-energy'))
report=runpy.run_path(str(here/'energy-report.py'))['summarize']
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)
    (p/'uevent').write_text('POWER_SUPPLY_STATUS=Discharging\nPOWER_SUPPLY_CAPACITY=11\nPOWER_SUPPLY_VOLTAGE_NOW=3520000\nPOWER_SUPPLY_CURRENT_NOW=-470000\n')
    (p/'online').write_text('0')
    (p/'brightness').write_text('7')
    (p/'max_brightness').write_text('10')
    row=api['sample'](p,p,p)
    assert row['capacity']==11 and row['current_now']==-470000 and row['brightness']==7
    assert row['charge_now'] is None
    (p/'1').mkdir()
    (p/'1/comm').write_text('emulationstatio\n')
    assert api['context'](p)=='menu'
    (p/'2').mkdir()
    (p/'2/comm').write_text('retroarch\n')
    (p/'2/cmdline').write_bytes(b'retroarch\0-L\0/x/pcsx_rearmed_libretro.so\0/roms/psx/name.pbp\0')
    assert api['context'](p)=='psx/pcsx_rearmed'
    row.update(boot='a',context=api['context'](p))
    result=report([dict(row,seconds=0),dict(row,seconds=5,capacity=6),
                   dict(row,seconds=10,context='menu',capacity=6),
                   dict(row,seconds=15,usb=1,capacity=6),
                   dict(row,seconds=30,capacity=6),dict(row,seconds=35,boot='b')])
    g=result['by_context'][row['context']]
    assert len(result['steps'])==1 and g['seconds']==5
    assert abs(g['mean_ma']-470)<0.001 and abs(g['mwh']-2.29778)<0.001
    print('PASS raw fields, menu, PSX, jumps, integration, USB, gap and reboot')
