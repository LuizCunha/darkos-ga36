set -eu
mkdir -p /run/systemd/system
cat > /run/systemd/system/roms.mount <<'EOF'
[Unit]
Requires=ga36-expand-roms.service
After=ga36-expand-roms.service
[Mount]
What=/dev/disk/by-label/EASYROMS
Where=/roms
Type=vfat
EOF
systemd-analyze --man=no verify ga36-expand-roms.service ga36-diagnostics.service roms.mount emulationstation.service
sh -n /usr/local/sbin/ga36-diagnostics
python3 -m py_compile /usr/local/sbin/ga36-expand-roms
# Container root is not a supported GA36 disk: it must be rejected before writes.
if /usr/local/sbin/ga36-expand-roms > /tmp/rejection.txt 2>&1; then
    echo 'ERROR: unsupported root accepted'; exit 1
fi
test ! -e /var/lib/darkos-ga36/mbr-before-expand.bin
for i in 1 2 3 4 5 6; do /usr/local/sbin/ga36-diagnostics; done
test "$(find /var/log/ga36 -name 'boot-*.txt' | wc -l)" -eq 5
test ! -e /roms/diagnosticos
grep -q '/proc/bus/input/devices' /var/log/ga36/boot-1.txt
grep -q 'amixer' /var/log/ga36/boot-1.txt
echo 'PASS: unit dependency graph, syntax, unsupported root rejection, diagnostics retention and unmounted export guard'
