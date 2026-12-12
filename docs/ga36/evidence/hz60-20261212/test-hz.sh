set -eu
base=/home/lcunha/ga36-build
b=$base/hz60-20261212
root=$base/sync-image-20261212/image-debian-k76eoi5j/root
g='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36/board/ga36/gaming'
cd "$b"
trap 'rm -f -- test.sfc test.cfg' EXIT
export HOME="$PWD"
python3 - <<'PY'
from pathlib import Path
rom=bytearray(32768)
rom[:3]=bytes([0x78,0x80,0xfe])
rom[0x7fc0:0x7fd5]=b'GA36 TEST'.ljust(21)
rom[0x7fd5:0x7fdc]=bytes([0x20,0,5,0,1,0,0])
rom[0x7fdc:0x7fe0]=bytes([255,255,0,0])
rom[0x7ffc:0x7ffe]=bytes([0,128])
Path('test.sfc').write_bytes(rom)
PY
printf 'video_driver = "null"\naudio_driver = "null"\ninput_driver = "null"\ninput_joypad_driver = "null"\nconfig_save_on_exit = "true"\n' > test.cfg
timeout 25 qemu-arm-static -L "$root" -E LD_PRELOAD="$b/ga36-snes.so" -E GA36_FLIP_REPORT="$PWD/flips.json" "$root/usr/bin/retroarch" --config "$PWD/test.cfg" --appendconfig "$g/overlay/etc/retroarch/ga36/sync-audio.cfg" --verbose --max-frames 90 -L "$PWD/snes9x2005_libretro.so" "$PWD/test.sfc" >log 2>&1 || { tail -14 log; exit 1; }
grep -E '^(video_threaded|video_vsync|audio_sync) =' test.cfg
python3 -c 'import json;d=json.load(open("flips.json"));print(d["frames"]["count"]);assert d["frames"]["count"]>=89 and d["final"]'
tail -5 log
