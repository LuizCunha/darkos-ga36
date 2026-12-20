#!/bin/bash
set -eu
img=$(realpath "$1")
test -f "$img" && test "$(stat -c%s "$img")" = 4294967296 || exit 1
temp=$(mktemp -d /dev/shm/ga36check96.XXXXXXXX)
trap 'rm -rf -- "$temp"' EXIT
cd "$temp"
dd if="$img" of=root bs=1M skip=128 count=2048 status=none
e2fsck -fn root
fs(){ debugfs -R "$1" root 2>/dev/null; }
fs 'cat /etc/ga36-version' | grep -E 'Beta 6|v0[.]9 RC1'
fs 'cat /etc/emulationstation/es_systems.cfg' > es.xml
python3 - <<'PY'
import xml.etree.ElementTree as ET
es=ET.parse('es.xml')
for name,runner in [('drastic','ga36-drastic'),('nds','ga36-run-core')]:
    node=es.find("system[name='%s']"%name)
    assert node.findtext('path')=='/roms/nds'
    assert runner in node.findtext('command') and '%ROM%' in node.findtext('command')
    print(node.findtext('fullname'))
PY
fs 'cat /home/player/.config/retroarch/nds.opt' | grep -F 'desmume_num_cores = "2"'
fs 'stat /home/player/drastic/backup' | grep '/roms/saves/drastic'
fs 'stat /home/player/drastic/savestates' | grep '/roms/states/drastic'
fs 'cat /home/player/drastic/drastic' >drastic
fs 'cat /usr/local/lib/ga36-drastic.so' >bridge
fs 'cat /usr/local/lib/libretro/desmume2015_libretro.so' >core
for f in drastic bridge core; do
 readelf -h "$f" | grep 'Machine:.*ARM'
 sha256sum "$f"
done
fs 'cat /usr/local/bin/ga36-drastic' | sh -n
fs 'cat /usr/lib/arm-linux-gnueabihf/libSDL2-2.0.so.0.3200.4' >sdl
strings sdl | grep -i 'KMSDRM_VideoInit'
for f in drastic bridge; do
 for dep in $(readelf -d "$f" | awk -F'[][]' '/NEEDED/{print $2}'); do
   fs "stat /usr/lib/arm-linux-gnueabihf/$dep" | grep -q Inode || { echo "missing $dep"; exit 1; }
 done
done
mtype -i "$img@@2281701376" ::/DESEMPENHO.txt
echo PASS
