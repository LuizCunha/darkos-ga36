import pathlib,subprocess,xml.etree.ElementTree as ET
p=pathlib.Path('/etc/emulationstation/es_input.cfg')
target=pathlib.Path('/home/player/.emulationstation/es_input.cfg')
assert not p.exists()
p.symlink_to(target)
script='''import xml.etree.ElementTree as ET
from pathlib import Path
p=Path('/etc/emulationstation/es_input.cfg')
for i in range(5):
 tree=ET.parse(p)
 cfg=tree.getroot().find('inputConfig')
 assert cfg.attrib['deviceName']=='GA36-MB Gamepad'
 buttons={x.attrib['name']:x.attrib['id'] for x in cfg}
 assert buttons['select']=='8' and buttons['start']=='9' and buttons['hotkeyenable']=='10'
 tree.write(p,encoding='utf-8',xml_declaration=True)
 assert ET.parse(p).getroot().find('inputConfig').attrib['deviceGUID']=='1900c621474133362d4d422047616d00'
print('PASS: player reads, saves and reloads ES mapping five times via actual /etc path; Select/Start/FN preserved')
'''
for _ in range(2):
 subprocess.run(['runuser','-u','player','--','python3','-c',script],check=True)
assert p.is_symlink() and target.stat().st_uid==1000
