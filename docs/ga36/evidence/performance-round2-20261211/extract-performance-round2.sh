set -euo pipefail
out='/mnt/c/Users/Luiz Henrique/Documents/Codex/2026-12-08/referenced-chatgpt-conversation-this-is-an/outputs/performance-round2-20261211'
image="$out/root-after-performance.ext4"
python3 - "$out/read-status.json" <<'PY'
import json,sys
assert json.load(open(sys.argv[1]))['state']=='complete', 'Card copy not complete'
PY
mkdir -p "$out/extracted"
cd "$out/extracted"
debugfs -R 'rdump /var/log/ga36 .' "$image" > ../extract-diagnostics.txt 2>&1
debugfs -R 'rdump /var/log/journal .' "$image" > ../extract-journal.txt 2>&1
debugfs -R 'rdump /var/lib/darkos-ga36 .' "$image" > ../extract-state.txt 2>&1
debugfs -R 'cat /usr/share/darkos-ga36/bootfix-build.json' "$image" > ../image-provenance.json 2> ../provenance-read.txt
debugfs -R 'cat /home/player/.emulationstation/es_log.txt' "$image" > ../emulationstation-log.txt 2> ../emulationstation-log-read.txt
debugfs -R 'cat /home/player/.emulationstation/es_log.txt.bak' "$image" > ../emulationstation-log-backup.txt 2> ../emulationstation-log-backup-read.txt
debugfs -R 'cat /etc/fstab' "$image" > ../fstab.txt 2> ../fstab-read.txt
root=/home/lcunha/ga36-build/fsinfo-visual-image-20261210/image-debian-mbetsgtz/root
qemu-arm-static -L "$root" "$root/usr/bin/journalctl" --directory="$out/extracted/journal" --no-pager -o short-monotonic > "$out/journal-all.txt" 2> "$out/journal-read-errors.txt"
qemu-arm-static -L "$root" "$root/usr/bin/journalctl" --directory="$out/extracted/journal" --no-pager -o short-monotonic \
    -u ga36-expand-roms -u ga36-recovery-select -u ga36-recovery-console -u ga36-display-brightness -u ga36-screen-test \
    -u getty@tty1 -u getty@tty2 -u ga36-audio -u emulationstation -u systemd-logind > "$out/journal-services.txt" 2>&1
debugfs -R 'rdump /home/player/.local/state/ga36-performance .' "$image" > ../extract-performance.txt 2>&1
