#!/bin/sh
# Offline validation only. INPUT_ROOT is copied; no disks, mounts or services started.
set -eu
input_root=${1:?usage: validate-root.sh INPUT_ROOT NEW_WORK_DIRECTORY}
work=${2:?usage: validate-root.sh INPUT_ROOT NEW_WORK_DIRECTORY}
screen_binary=${3:?third argument: tested ARM ga36-screen-test binary}
board=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
test -d "$input_root/usr/lib/systemd/system"
test ! -e "$work"
mkdir -p "$work"
python3 "$board/tests/test-display.py" > "$work/native-tests.txt" 2>&1
PYTHONHOME="$input_root/usr" qemu-arm-static -L "$input_root" "$input_root/usr/bin/python3.13" \
    "$board/tests/test-display.py" > "$work/arm-tests.txt" 2>&1
cp -a --reflink=auto "$input_root" "$work/root"
cp -a "$board/overlay/." "$work/root/"
cp "$screen_binary" "$work/root/usr/local/sbin/ga36-screen-test"
chmod 755 "$work/root/usr/local/sbin/ga36-screen-test"
chmod 755 "$work/root/usr/local/bin/ga36-display" "$work/root/usr/local/sbin/ga36-diagnostics"
chmod 644 "$work/root/etc/systemd/system/emulationstation.service.d/display.conf" \
    "$work/root/etc/systemd/system/ga36-recovery-select.service.d/display.conf" \
    "$work/root/etc/systemd/system/ga36-display-brightness.service"
chmod 644 "$work/root/etc/systemd/system/ga36-screen-test.service" "$work/root/etc/systemd/system/ga36-recovery-console.service.d/visual-test.conf"
systemctl --root="$work/root" enable ga36-display-brightness.service ga36-screen-test.service > "$work/enable.txt" 2>&1
qemu-arm-static -L "$input_root" "$input_root/usr/bin/systemd-analyze" --root="$work/root" --man=no verify \
    multi-user.target ga36-screen-test.service emulationstation.service ga36-recovery-select.service \
    ga36-recovery-console.service ga36-display-brightness.service \
    ga36-expand-roms.service ga36-diagnostics.service getty@tty2.service > "$work/units.txt" 2>&1
sh -n "$work/root/usr/local/sbin/ga36-diagnostics"
grep -aFo SDL_KMSDRM_DEVICE_INDEX "$input_root/usr/lib/arm-linux-gnueabihf/libSDL2-2.0.so.0" > "$work/sdl-hint.txt"
echo 'PASS: native/ARM tests, offline systemd graph, diagnostics syntax, SDL hint present'
