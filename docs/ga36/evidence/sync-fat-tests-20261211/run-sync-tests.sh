set -euo pipefail
r='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36'
w='/mnt/c/Users/Luiz Henrique/Documents/Codex/2026-12-08/referenced-chatgpt-conversation-this-is-an/work'
out=/home/lcunha/ga36-build/sync-tests-20261211
mkdir -p "$out"
arm-linux-gnueabihf-gcc -shared -fPIC -O2 -Wall -Wextra -Werror -I/home/lcunha/ga36-build/gaming-sources-20261209/picodrive/platform/libretro/libretro-common/include "$w/log-probe-core.c" -o "$out/log-probe.so"
docker run --rm --network none --platform linux/arm/v7 -v "$r:/repo:ro" -v "$w:/work:ro" -v "$out:/out" darkos-ga36:controls-performance-test-20261211 sh -ec '
 cp /repo/board/ga36/gaming/overlay/etc/retroarch/ga36/*.cfg /etc/retroarch/ga36/
 cp /repo/board/ga36/gaming/overlay/usr/local/bin/ga36-run-core /usr/local/bin/
 chmod 755 /usr/local/bin/ga36-run-core
 sh -n /usr/local/bin/ga36-run-core
 python3 /work/test-sync-real-ra.py
 python3 /repo/board/ga36/gaming/tests/test-extra-launcher.py
 python3 /work/test-sync-launcher.py
 ' > "$out/results.txt" 2>&1
cat "$out/results.txt"
