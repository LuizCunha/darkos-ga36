from pathlib import Path
from tempfile import TemporaryDirectory
import runpy
apply=runpy.run_path(str(Path(__file__).parent/'overlay/usr/local/bin/ga36-ds-policy'))['apply']
with TemporaryDirectory() as tmp:
    d=Path(tmp)
    gov=d/'scaling_governor'
    temp=d/'temperature'
    apply.__globals__.update(CPU=d,GOV=gov,STATE=d/'saved',TEMP=temp)
    (d/'scaling_available_governors').write_text('performance schedutil')
    gov.write_text('schedutil')
    hot=False
    for val,active,want in [(None,True,False),(43000,True,True),(75000,True,False),
                            (70000,True,False),(64000,True,True),(None,True,False),
                            (51000,True,True),(51000,False,False)]:
        temp.write_text(str(val))
        hot=apply(active,hot)
        assert gov.read_text().strip()==('performance' if want else 'schedutil')
    assert not (d/'saved').exists()
print('PASS missing sensor, stock boost, thermal hysteresis, exit')
