set -euo pipefail
r='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36'
w='/mnt/c/Users/Luiz Henrique/Documents/Codex/2026-12-08/referenced-chatgpt-conversation-this-is-an/work'
out=/home/lcunha/ga36-build/runtime-power-audio-pt-20261211
docker run --rm --network none --platform linux/arm/v7 -v "$r/board/ga36:/fix:ro" -v "$w:/work:ro" \
 darkos-ga36:fast-volume-test-20261211 sh -ec '
 cp /fix/audio/overlay/usr/local/bin/ga36-audio /usr/local/bin/ga36-audio
 chmod 755 /usr/local/bin/ga36-audio
 python3 /fix/audio/test_audio.py
 python3 /work/test-audio-persistence.py
 python3 /fix/power/test_power.py
 cp /fix/power/overlay/etc/udev/rules.d/70-ga36-backlight.rules /tmp/70-ga36-backlight.rules
 chmod 644 /tmp/70-ga36-backlight.rules
 udevadm verify /tmp/70-ga36-backlight.rules
 ' > "$out/audio-power-tests.txt" 2>&1
cat "$out/audio-power-tests.txt"
