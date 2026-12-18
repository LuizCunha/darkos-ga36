#!/bin/bash
set -eu
ulimit -c 0
g=$(realpath "$(dirname "$0")/..")
b=${1:?pass the Beta 4 build directory}
root=/home/lcunha/ga36-build/sync-image-20261212/image-debian-k76eoi5j/root
t=$(mktemp -d "$b/bench.XXXXXXXX")
trap 'rm -rf -- "$t"' EXIT
cd "$t"
export HOME=$t
python3 - "$g" <<'PY'
from pathlib import Path
import struct,sys,runpy,os
g=Path(sys.argv[1])
api=runpy.run_path(str(g/'overlay/usr/local/bin/ga36-measure-run'))
for n in range(1,5):
    env={}
    f=Path(f'NDS-{n}.TXT')
    f.touch()
    api['ds_options']('nds',Path('.'),env)
    assert env=={'GA36_DS_THREADS':str(n)}
    f.unlink()
for n in range(1,4):
    f=Path(f'NDS-SKIP{n}.TXT')
    f.touch()
    env={}
    api['ds_options']('nds',Path('.'),env)
    assert env=={'GA36_DS_SKIP':str(n)}
    f.unlink()
for name in ('NDS-SKIP1.TXT','NDS-SKIP2.TXT'):
    Path(name).touch()
env={}
api['ds_options']('nds',Path('.'),env)
assert not env
Path('NDS-SKIP2.TXT').unlink()
Path('NDS-FULL.TXT').touch()
api['ds_options']('nds',Path('.'),env)
assert env=={'GA36_DS_NOSKIP':'1'}
rom=bytearray(131072)
rom[:12]=b'GA36TEST    '
rom[12:16]=b'####'
for off,src,addr in [(32,4096,0x02000000),(48,8192,0x03800000)]:
    struct.pack_into('<4I',rom,off,src,addr,addr,512)
    struct.pack_into('<I',rom,src,0xeafffffe)
struct.pack_into('<II',rom,128,len(rom),512)
Path('probe.nds').write_bytes(rom)
PY
cat >test.cfg <<EOF
video_driver = "null"
audio_driver = "null"
input_driver = "null"
input_joypad_driver = "null"
menu_driver = "rgui"
config_save_on_exit = "false"
EOF
sed "s|/home/player/.config/retroarch|$t|g;s|/roms/|$t/|g" "$g/overlay/etc/retroarch/ga36/nds.cfg" >nds.cfg
for n in 1 2 3 4 jit32 skip1 skip2 skip3 safe; do
  cp "$g/overlay/home/player/.config/retroarch/nds.opt" nds.opt
  export GA36_DS_THREADS=$n GA36_DS_FPS=1 GA36_DS_LOG=1
  jit=24
  active=0
  unset GA36_DS_SKIP GA36_DS_JIT32
  fixed=0
  case "$n" in
    jit32) export GA36_DS_JIT32=1 GA36_DS_THREADS=2; jit=32;;
    skip*) fixed=${n#skip}; export GA36_DS_SKIP=$fixed GA36_DS_THREADS=2; active=0;;
    safe) fixed=0;;
  esac
  if [ "$n" = safe ]; then export GA36_DS_THREADS=2 GA36_DS_SAFEJIT=1 GA36_DS_NOSKIP=1; jit=12; active=0; fi
  log="$b/test-$n.log"
  timeout 45 qemu-arm-static -L "$root" "$root/usr/bin/retroarch" --verbose --max-frames 600 --config "$PWD/test.cfg" --appendconfig "$PWD/nds.cfg" -L "$b/ds/desmume/desmume2015_libretro.so" "$PWD/probe.nds" >"$log" 2>&1 || { tail -15 "$log"; exit 1; }
  grep -E 'GA36 DS |JIT: max block|Unloading game' "$log" | head -6
  grep -q "GA36 DS threads=$GA36_DS_THREADS jit=$jit .*adaptive=$active osd=1 fixed=$fixed" "$log"
  grep -q 'GA36 TIME ticks=' "$log"
  grep -q 'Unloading game' "$log"
done
