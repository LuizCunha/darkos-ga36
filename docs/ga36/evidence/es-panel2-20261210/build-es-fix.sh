set -euo pipefail
repo='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36'
out=/home/lcunha/ga36-build/es-fix-panel2-20261210
mkdir -p "$out"
docker run --rm --network none --platform linux/arm/v7 \
  -v "$repo/board/ga36/gaming/patches:/patches:ro" -v "$out:/out" \
  darkos-ga36:gaming-builder sh -ec '
    cp /src/es/emulationstation /out/emulationstation-before
    cd /src/es
    patch -p1 < /patches/0001-check-graphics-context.patch
    cmake --build /src/es-build -j4
    cp /src/es/emulationstation /out/emulationstation
    sha256sum /out/emulationstation* > /out/SHA256SUMS.txt
  ' > "$out/build.log" 2>&1
tail -5 "$out/build.log"
