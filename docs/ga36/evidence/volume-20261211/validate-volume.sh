set -euo pipefail
r='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36'
e="$r/docs/ga36/evidence/volume-20261211"
mkdir -p "$e"
python3 "$r/board/ga36/audio/test-volume-keys.py" "$r/board/ga36/audio/overlay/usr/local/bin/ga36-volume-keys" > "$e/native-tests.txt" 2>&1
docker run --rm --network none --platform linux/arm/v7 \
 -v "$r/board/ga36/audio:/fix:ro" darkos-ga36:es-panel2-test-20261211 sh -ec '
 python3 /fix/test-volume-keys.py /fix/overlay/usr/local/bin/ga36-volume-keys
 python3 /fix/test_audio.py
 cp /fix/overlay/usr/local/bin/ga36-volume-keys /usr/local/bin/
 chmod 755 /usr/local/bin/ga36-volume-keys
 cp /fix/overlay/etc/systemd/system/ga36-volume-keys.service /etc/systemd/system/
 chmod 644 /etc/systemd/system/ga36-volume-keys.service
 systemd-analyze --man=no verify ga36-volume-keys.service ga36-audio.service emulationstation.service
 ' > "$e/arm-tests.txt" 2>&1
cat "$e/arm-tests.txt"
