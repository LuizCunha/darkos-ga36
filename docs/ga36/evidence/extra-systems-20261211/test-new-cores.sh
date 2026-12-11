set -euo pipefail
w='/mnt/c/Users/Luiz Henrique/Documents/Codex/2026-12-08/referenced-chatgpt-conversation-this-is-an/work'
out=/home/lcunha/ga36-build/extra-systems-20261211
mkdir -p "$out"
python3 "$w/make-core-fixtures.py" "$out/fixtures"
header=/home/lcunha/ga36-build/gaming-sources-20261209/pcsx_rearmed/deps/libretro-common/include
docker run --rm --network none --platform linux/arm/v7 -v "$w:/work:ro" -v "$header:/headers:ro" -v "$out:/out" \
 darkos-ga36:gaming-builder sh -ec 'gcc -std=gnu11 -O2 -Wall -Wextra -Werror -I/headers /work/core-smoke.c -ldl -o /out/core-smoke'
docker run --rm --network none --platform linux/arm/v7 -v "$out:/out" darkos-ga36:runtime-panel2-test-20261211 sh -ec '
 /out/core-smoke /usr/local/lib/libretro/picodrive_libretro.so /out/fixtures/ga36-test.sms sms > /out/sms-test.txt 2>&1
 /out/core-smoke /usr/local/lib/libretro/picodrive_libretro.so /out/fixtures/ga36-test.gg gg > /out/gg-test.txt 2>&1
 /out/core-smoke /usr/lib/arm-linux-gnueabihf/libretro/gambatte_libretro.so /out/fixtures/ga36-test.gbc gbc > /out/gbc-test.txt 2>&1
 sha256sum /usr/local/lib/libretro/picodrive_libretro.so /usr/lib/arm-linux-gnueabihf/libretro/gambatte_libretro.so > /out/core-SHA256SUMS.txt
 '
tail -n 3 "$out/sms-test.txt" "$out/gg-test.txt" "$out/gbc-test.txt"
