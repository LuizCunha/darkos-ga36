"""Check the profile against Linux key-code ordering and the GA36 driver."""
import pathlib,re,xml.etree.ElementTree as ET
base=pathlib.Path(__file__).parent
driver=pathlib.Path('/reference/ga36mb-gamepad.c').read_text()
headers=pathlib.Path('/reference/input-event-codes.h').read_text()
definitions=dict(re.findall(r'^#define\s+(\w+)\s+(\w+)',headers,re.M))
def value(name):
    token=definitions[name]
    return int(token,0) if token[0].isdigit() else value(token)
keys=set(re.findall(r'input_set_capability\(gp->idev, EV_KEY, (\w+)\)',driver))
ordered=sorted(keys,key=value)
expected=['BTN_A','BTN_B','BTN_X','BTN_Y','BTN_TL','BTN_TR','BTN_TL2','BTN_TR2','BTN_SELECT','BTN_START','BTN_MODE','BTN_THUMBL','BTN_THUMBR','BTN_DPAD_UP','BTN_DPAD_DOWN','BTN_DPAD_LEFT','BTN_DPAD_RIGHT']
assert ordered==expected,(ordered,expected)
axes=re.findall(r'input_set_abs_params\(gp->idev, (\w+),',driver)
assert sorted(axes,key=value)==['ABS_X','ABS_Y','ABS_RX','ABS_RY']
es=ET.parse(base/'overlay/home/player/.emulationstation/es_input.cfg').getroot()[0]
assert es.attrib['deviceName']=='GA36-MB Gamepad'
buttons=[n for n in es if n.attrib['type']=='button']
assert sorted(int(n.attrib['id']) for n in buttons)==list(range(17))
cfg=(base/'overlay/usr/share/libretro/autoconfig/udev/GA36-MB.cfg').read_text()
assert 'input_driver = "udev"' in cfg
for key,expected in [('a',1),('b',0),('start',9),('select',8),('l3',11),('r3',12)]:
    assert f'input_{key}_btn = "{expected}"' in cfg
assert len(re.findall(r'_axis = ',cfg))==8
print('PASS: driver declares 17 buttons and four axes; ES profile complete; RetroArch profile matches expected indices')
