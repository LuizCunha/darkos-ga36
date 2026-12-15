set -eu
ulimit -c 0
img=$(realpath "$1")
root=/home/lcunha/ga36-build/sync-image-20261212/image-debian-k76eoi5j/root
t=$(mktemp -d /tmp/ga36-final93.XXXXXXXX)
trap 'rm -rf -- "$t"' EXIT
cd "$t"
export HOME=$t
dd if="$img" of=r.ext4 bs=1M skip=128 count=2048 conv=sparse status=none
fs(){ debugfs -R "cat $1" r.ext4 2>/dev/null; }
fs /etc/ga36-version
fs /etc/emulationstation/es_systems.cfg >systems.xml
fs /usr/local/bin/ga36-run-core >launcher
fs /usr/local/bin/ga36-measure-run >wrapper
fs /home/player/.config/retroarch/nds.opt >nds.opt
fs /usr/local/lib/libretro/desmume2015_libretro.so >desmume2015_libretro.so
fs /usr/lib/arm-linux-gnueabihf/libretro/nestopia_libretro.so >nestopia_libretro.so
fs /usr/bin/retroarch >retroarch
chmod +x retroarch
fs /home/player/.config/retroarch/retroarch.cfg >base.cfg
fs /etc/retroarch/ga36/nes.cfg >nes.cfg
fs /etc/retroarch/ga36/nds.cfg | sed "s|/home/player/.config/retroarch|$t|g;s|/roms/|$t/|g" >nds.cfg
python3 - <<'PY'
from pathlib import Path
import xml.etree.ElementTree as E,struct,subprocess,runpy
systems=E.parse('systems.xml').getroot()
api=runpy.run_path('wrapper')
for s in systems:
    name=s.findtext('name')
    command=s.findtext('command').split()
    print(name,command[1])
    assert api['SYSTEM_CORES'][name]==command[1]
    assert api['system_for'](['retroarch','-L','/usr/local/lib/libretro/'+command[1]+'_libretro.so','/roms/'+name+'/test.rom'])==name
    if name in ('nds','nes'):
        assert name+'.cfg' in [p.name for p in Path('.').glob('*.cfg')]
        assert command[1] in Path('launcher').read_text()
assert len(systems)==10
rom=bytearray(131072)
rom[:12]=b'GA36TEST    '
rom[12:16]=b'####'
for off,src,addr in [(32,4096,0x02000000),(48,8192,0x03800000)]:
    struct.pack_into('<4I',rom,off,src,addr,addr,512)
    struct.pack_into('<I',rom,src,0xeafffffe)
struct.pack_into('<II',rom,128,len(rom),512)
Path('probe.nds').write_bytes(rom)
import zipfile
with zipfile.ZipFile('probe.zip','w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('Game with spaces.nds',rom)
Path('probe.nes').write_bytes(b'NES\x1a\1\1'+bytes(10)+b'\x4c\x00\x80'+bytes(16381-6)+b'\x00\x80'*3+bytes(8192))
PY
if grep -q 'quick switch' nds.opt; then
    grep -q '.zip .ZIP' systems.xml
    grep -q 'desmume_num_cores = "2"' nds.opt
fi
for pair in nes:nestopia nds:desmume2015 zip:desmume2015; do
 system=${pair%:*}
 ext=$system
 if [ "$system" = zip ]; then system=nds; fi
 core=${pair#*:}
 cat >test.cfg <<'EOF'
video_driver = "null"
audio_driver = "null"
input_driver = "null"
input_joypad_driver = "null"
menu_driver = "rgui"
config_save_on_exit = "true"
video_vsync = "true"
EOF
 timeout 35 qemu-arm-static -L "$root" ./retroarch --verbose --max-frames 60 --config "$PWD/test.cfg" --appendconfig "$PWD/$system.cfg" -L "$PWD/${core}_libretro.so" "$PWD/probe.$ext" >log 2>&1 || { tail -15 log; exit 1; }
 grep -E 'Geometry:|CPU mode|Unloading game|Saved core options' log
 grep -E '^(video_vsync|audio_sync|audio_latency|core_options_path) =' test.cfg
 grep -q 'video_vsync = "false"' test.cfg
 grep -q 'audio_sync = "true"' test.cfg
 latency=96
 if [ "$system" = nds ] && grep -q 'desmume_jit_block_size = "24"' nds.opt; then latency=128; fi
 grep -q "audio_latency = \"$latency\"" test.cfg
done
grep -E 'desmume_(pointer_device_r|frameskip|cpu_mode|screens_layout)' nds.opt
if grep -q 'quick switch' nds.opt; then
    grep -q 'Geometry: 256x192' log
    grep -q 'desmume_num_cores = "2"' nds.opt
fi
grep -q 'CPU mode: JIT' log
grep -q 'desmume_pointer_device_r = "emulated"' nds.opt
if grep -q 'desmume_jit_block_size = "24"' nds.opt; then
 grep -q 'desmume_frameskip = "0"' nds.opt
 grep 'GA36 DS threads=' log
else
 grep -q 'desmume_frameskip = "1"' nds.opt
fi
