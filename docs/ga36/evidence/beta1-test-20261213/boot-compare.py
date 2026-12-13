"""Compare kernel-relative markers from journalctl -o short-monotonic logs."""
from pathlib import Path
import json, re,sys
def analyze(file):
    items=[]
    for boot in re.split(r'^-- Boot .*? --\s*$',Path(file).read_text(errors='replace'),flags=re.M):
        events={}
        checks=[]
        for line in boot.splitlines():
            stamp=re.match(r'^\[\s*(\d+\.\d+)\]',line)
            if not stamp:continue
            t=float(stamp[1])
            for marker,needle in [('check_start','Starting ga36-expand-roms.service'),('check_end','Finished ga36-expand-roms.service'),('ready','"event": "display-ready"'),('es_service','Started emulationstation.service'),('selected','"event": "display-selected"'),('systemd','Startup finished in '),('repair','Verified FAT metadata update reset'),('recovery','"event": "recovery-console"'),('dirty','Dirty bit is set.'),('resize','ga36-fatresize 1.'),('failed','Failed to start ga36-expand-roms.service')]:
                if needle in line and (marker!='systemd' or '(kernel)' in line):events.setdefault(marker,t)
            if 'fsck.fat 4.2' in line and 'ga36-expand-roms[' in line:checks.append(t)
        if events:
            events['checks']=checks
            if 'check_end' in events and 'check_start' in events:events['service_s']=round(events['check_end']-events['check_start'],6)
            items.append(events)
    return items
print(json.dumps([analyze(f) for f in sys.argv[1:]],indent=2))
