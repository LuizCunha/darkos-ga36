set -euo pipefail
r='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36'
w='/mnt/c/Users/Luiz Henrique/Documents/Codex/2026-12-08/referenced-chatgpt-conversation-this-is-an/work'
out=/home/lcunha/ga36-build/extra-systems-20261211
docker run --rm --network none --platform linux/arm/v7 -v "$r/board/ga36/gaming/overlay:/overlay:ro" -v "$w:/work:ro" darkos-ga36:runtime-panel2-test-20261211 sh -ec '
 cp /overlay/etc/emulationstation/es_systems.cfg /etc/emulationstation/es_systems.cfg
 cp /overlay/usr/local/bin/ga36-run-core /usr/local/bin/ga36-run-core
 chmod 755 /usr/local/bin/ga36-run-core
 mkdir -p /etc/retroarch/ga36
 cp /overlay/etc/retroarch/ga36/*.cfg /etc/retroarch/ga36/
 /usr/bin/retroarch --help > /tmp/retroarch-help.txt
 grep -q -- --appendconfig /tmp/retroarch-help.txt
 python3 /work/test-extra-launcher.py
 ' > "$out/launcher-tests.txt" 2>&1
cat "$out/launcher-tests.txt"
