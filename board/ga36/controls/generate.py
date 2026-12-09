import pathlib,xml.etree.ElementTree as ET
base=pathlib.Path(__file__).parent/'overlay'
buttons={'b':0,'a':1,'x':2,'y':3,'l':4,'r':5,'l2':6,'r2':7,'select':8,'start':9,'hotkeyenable':10,'l3':11,'r3':12,'up':13,'down':14,'left':15,'right':16}
axes={'leftanalogleft':(0,-1),'leftanalogright':(0,1),'leftanalogup':(1,-1),'leftanalogdown':(1,1),'rightanalogleft':(2,-1),'rightanalogright':(2,1),'rightanalogup':(3,-1),'rightanalogdown':(3,1)}
root=ET.Element('inputList');config=ET.SubElement(root,'inputConfig',type='joystick',deviceName='GA36-MB Gamepad',deviceGUID='1900c621474133362d4d422047616d00')
aliases={'l':'leftshoulder','r':'rightshoulder','l2':'lefttrigger','r2':'righttrigger','l3':'leftthumb','r3':'rightthumb'}
for name,index in buttons.items():ET.SubElement(config,'input',name=aliases.get(name,name),type='button',id=str(index),value='1')
for name,(index,value) in axes.items():ET.SubElement(config,'input',name=name,type='axis',id=str(index),value=str(value))
p=base/'home/player/.emulationstation/es_input.cfg';p.parent.mkdir(parents=True,exist_ok=True);ET.indent(root);ET.ElementTree(root).write(p,encoding='utf-8',xml_declaration=True)
lines=['input_driver = "udev"','input_device = "GA36-MB Gamepad"','input_device_display_name = "GA36-MB Gamepad"']
for name,index in buttons.items():
    if name!='hotkeyenable':lines.append(f'input_{name}_btn = "{index}"')
for stick,axis in [('l_x',0),('l_y',1),('r_x',2),('r_y',3)]:
    for direction,sign in [('minus','-'),('plus','+')]:lines.append(f'input_{stick}_{direction}_axis = "{sign}{axis}"')
p=base/'usr/share/libretro/autoconfig/udev/GA36-MB.cfg';p.parent.mkdir(parents=True,exist_ok=True);p.write_text('\n'.join(lines)+'\n')
