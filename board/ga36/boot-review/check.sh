set -eu
sh -n /usr/local/sbin/ga36-can-show-console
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
systemd-analyze --man=no verify multi-user.target roms.mount emulationstation.service ga36-expand-roms.service ga36-audio.service ga36-diagnostics.service ga36-recovery-select.service ga36-recovery-console.service getty@tty2.service
systemd-analyze condition 'ConditionPathExists=!/roms/RECOVERY.txt'
touch /roms/RECOVERY.txt
if systemd-analyze condition 'ConditionPathExists=!/roms/RECOVERY.txt'; then
    echo 'ERROR: recovery flag did not block frontend'; exit 1
fi
rm /roms/RECOVERY.txt
systemd-analyze condition 'ConditionPathExists=!/roms/RECOVERY.txt'
echo 'PASS: dependency graph and recovery flag transitions (isolated container only)'
