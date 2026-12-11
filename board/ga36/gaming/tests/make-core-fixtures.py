from pathlib import Path
import sys
p=Path(sys.argv[1]);p.mkdir(parents=True,exist_ok=True)
for suffix,region in [('sms',0x4c),('gg',0x6c)]:
    rom=bytearray(32768)
    rom[:4]=bytes([0xf3,0xc3,1,0]) # Z80: DI; JP 0001. No commercial game data.
    rom[0x7ff0:0x7ff8]=b'TMR SEGA';rom[0x7fff]=region
    checksum=sum(rom[:0x7ff0])&0xffff
    rom[0x7ffa:0x7ffc]=checksum.to_bytes(2,'little')
    (p/('ga36-test.'+suffix)).write_bytes(rom)
rom=bytearray(32768)
rom[0x100:0x104]=bytes([0,0xc3,0x50,1])
rom[0x134:0x13c]=b'GA36TEST';rom[0x143]=0x80
rom[0x150:0x154]=bytes([0xf3,0xc3,0x51,1]) # LR35902: DI; JP 0151.
rom[0x14d]=(-sum(rom[0x134:0x14d])-25)&255
(p/'ga36-test.gbc').write_bytes(rom)
