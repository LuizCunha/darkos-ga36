set -euo pipefail
repo='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36'
base=/home/lcunha/ga36-build/display-20261210
old=/home/lcunha/ga36-build/image-debian-u1k1cyo4/root
mkdir -p "$base"
python3 "$repo/board/ga36/display/tests/test-display.py" > "$base/native-tests.txt" 2>&1
PYTHONHOME="$old/usr" qemu-arm-static -L "$old" "$old/usr/bin/python3.13" \
    "$repo/board/ga36/display/tests/test-display.py" > "$base/arm-tests.txt" 2>&1
tail -5 "$base/native-tests.txt"
tail -5 "$base/arm-tests.txt"
test ! -e "$base/root"
cp -a --reflink=auto "$old" "$base/root"
cp -a "$repo/board/ga36/display/overlay/." "$base/root/"
chmod 755 "$base/root/usr/local/bin/ga36-display" "$base/root/usr/local/sbin/ga36-diagnostics"
find "$base/root/etc/systemd/system" -name display.conf -exec chmod 644 '{}' '+'
chmod 644 "$base/root/etc/systemd/system/ga36-display-brightness.service"
systemctl --root="$base/root" enable ga36-display-brightness.service > "$base/enable.txt" 2>&1
qemu-arm-static -L "$old" "$old/usr/bin/systemd-analyze" --root="$base/root" --man=no verify \
    multi-user.target emulationstation.service ga36-recovery-select.service \
    ga36-recovery-console.service ga36-display-brightness.service \
    ga36-expand-roms.service ga36-diagnostics.service getty@tty2.service > "$base/units.txt" 2>&1
sh -n "$base/root/usr/local/sbin/ga36-diagnostics"
grep -aFo SDL_KMSDRM_DEVICE_INDEX "$old/usr/lib/arm-linux-gnueabihf/libSDL2-2.0.so.0" > "$base/sdl-hint.txt"
echo 'PASS: native and ARM tests; systemd unit graph; diagnostics syntax; SDL device hint present'
