set -eu
visudo -cf /etc/sudoers.d/ga36-recovery
sh -n /usr/local/sbin/ga36-recovery-select
sh -n /usr/local/bin/ga36-recovery-status
sh -n /etc/profile.d/ga36-recovery.sh
test -x /usr/bin/chvt
if runuser -u recovery -- sudo -n true 2>/dev/null; then
    echo 'ERROR: recovery sudo did not require authentication'; exit 1
fi
test "$(getent shadow recovery | cut -d: -f2 | cut -c1)" = '$'
test ! -x /usr/sbin/sshd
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
systemd-analyze --man=no verify getty@tty2.service ga36-recovery-select.service ga36-recovery-console.service emulationstation.service roms.mount
echo 'PASS: sudo requires password, password hash present, no sshd, syntax, recovery boot dependency graph'
