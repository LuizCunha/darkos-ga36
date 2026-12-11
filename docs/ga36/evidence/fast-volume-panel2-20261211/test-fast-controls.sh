set -euo pipefail
r='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36'
b=/home/lcunha/ga36-build/fast-volume-panel2-20261211
docker run --rm --network none --platform linux/arm/v7 \
 -v "$r/board/ga36:/tests:ro" \
 -v "$r/board/ga36/kernel/drivers/ga36mb-gamepad.c:/reference/ga36mb-gamepad.c:ro" \
 -v /usr/include/linux/input-event-codes.h:/reference/input-event-codes.h:ro \
 darkos-ga36:fast-volume-test-20261211 sh -ec '
 python3 /tests/controls/test_mapping.py
 python3 /tests/audio/test-volume-keys.py /usr/local/bin/ga36-volume-keys
 python3 /tests/audio/test_audio.py
 test ! -e /etc/darkos-ga36/visual-test-enabled
 test -L /etc/systemd/system/multi-user.target.wants/ga36-volume-keys.service
 systemd-analyze --man=no verify ga36-volume-keys.service ga36-audio.service emulationstation.service ga36-screen-test.service
 ' > "$b/controls-volume-tests.txt" 2>&1
cat "$b/controls-volume-tests.txt"
