set -eu
cd outputs/beta09b2-test-20261213
python3 - <<'PY'
import json
from pathlib import Path
r=[json.loads(x) for x in Path('extracted/ga36-energy/samples.jsonl').read_text().splitlines()]
mah=sum(-(a['current_now']+b['current_now'])*(b['seconds']-a['seconds'])/7200000 for a,b in zip(r,r[1:]))
print(mah,mah*3600/2375,min(a['voltage_now'] for a in r),max(a['voltage_now'] for a in r))
PY
base=/home/lcunha/ga36-build/sync-image-20261212/image-debian-k76eoi5j/root
t=$(mktemp -d /tmp/ga36-nes-probe.XXXXXXXX)
trap 'rm -rf -- "$t"' EXIT
for name in /usr/lib/arm-linux-gnueabihf/libretro/nestopia_libretro.so /usr/bin/retroarch; do
debugfs -R "cat $name" root-after-performance.ext4 2>/dev/null | cmp - "$base$name"
done
cd "$t"
ulimit -c 0
export HOME=$t
cat >retro.cfg <<'END'
video_driver = "null"
audio_driver = "null"
input_driver = "null"
input_joypad_driver = "null"
config_save_on_exit = "false"
END
python3 - <<'PY'
open('test.nes','wb').write(b'NES\x1a\1\1'+bytes(10)+b'\x4c\x00\x80'+bytes(16381-6)+b'\x00\x80'*3+bytes(8192))
PY
timeout 15 qemu-arm-static -L "$base" "$base/usr/bin/retroarch" --verbose --max-frames 30 --config "$PWD/retro.cfg" -L "$base/usr/lib/arm-linux-gnueabihf/libretro/nestopia_libretro.so" "$PWD/test.nes" >log 2>&1
grep -iE 'fps|hz|timing|rate|ntsc|pal' log | head -18
