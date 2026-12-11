set -euo pipefail
r='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36'
out=/home/lcunha/ga36-build/runtime-power-audio-pt-20261211
mkdir -p "$out"
docker run --rm --network none --platform linux/arm/v7 \
 -v "$r/board/ga36:/fix:ro" -v "$out:/out" darkos-ga36:gaming-builder sh -ec '
 cd /src/es
 patch -p1 < /fix/gaming/patches/0001-check-graphics-context.patch
 cp /fix/power/Ga36Power.h /fix/runtime/Ga36Hardware.h /src/es/es-core/src/
 python3 /fix/power/patch_frontend.py
 python3 /fix/runtime/patch-runtime.py
 mkdir /tmp/hardware-test
 g++ -std=c++11 -Wall -Wextra -Werror -I/src/es/es-core/src /fix/runtime/test-hardware.cpp -o /out/test-hardware
 /out/test-hardware /tmp/hardware-test > /out/hardware-tests.txt
 cmake --build /src/es-build -j4
 cp /src/es/emulationstation /out/emulationstation
 cp /src/es/resources/locale/pt/emulationstation2.po /out/emulationstation2.po
 cp /src/es/es-core/src/platform.cpp /out/patched-platform.cpp
 sha256sum /out/emulationstation /out/emulationstation2.po > /out/SHA256SUMS.txt
 ' > "$out/build.txt" 2>&1
tail -5 "$out/build.txt"
