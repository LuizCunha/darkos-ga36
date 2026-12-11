set -euo pipefail
r='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36'
w='/mnt/c/Users/Luiz Henrique/Documents/Codex/2026-12-08/referenced-chatgpt-conversation-this-is-an/work'
out=/home/lcunha/ga36-build/gameplay-fixes-20261211
mkdir -p "$out"
docker run --rm --network none --platform linux/arm/v7 -v "$r:/repo:ro" -v "$w:/work:ro" darkos-ga36:extra-systems-test-20261211 sh -ec '
 python3 /repo/board/ga36/controls/test-persistence.py
 cp /repo/board/ga36/gaming/overlay/usr/local/bin/ga36-* /usr/local/bin/
 chmod 755 /usr/local/bin/ga36-run-core /usr/local/bin/ga36-measure-run
 sh -n /usr/local/bin/ga36-run-core
 python3 /repo/board/ga36/gaming/tests/test-extra-launcher.py
 python3 /work/test-performance.py
 ' > "$out/arm-tests.txt" 2>&1
cat "$out/arm-tests.txt"
