set -euo pipefail
repo='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36'
base=/home/lcunha/ga36-build/fat64-20261210
root=/home/lcunha/ga36-build/image-debian-u1k1cyo4/root
export CC=arm-linux-gnueabihf-gcc
export PARTED_CFLAGS="-I$base/include"
export PARTED_LIBS="$root/usr/lib/arm-linux-gnueabihf/libparted-fs-resize.so.0 $root/usr/lib/arm-linux-gnueabihf/libparted.so.2"
export LDFLAGS="-Wl,--allow-shlib-undefined -Wl,-rpath-link,$root/usr/lib/arm-linux-gnueabihf"
sh "$repo/board/ga36/integration/fatresize/build.sh" "$base/ga36-fatresize"
python3 "$repo/board/ga36/integration/tests/test-expand64.py" --repo "$repo" --work-dir "$base" --resizer "qemu-arm-static -L $root $base/ga36-fatresize -p -v -v -v" > "$base/final-arm-test.json"
cat "$base/final-arm-test.json"
python3 "$repo/board/ga36/image/tests/test-sanitize-rootfs.py"
