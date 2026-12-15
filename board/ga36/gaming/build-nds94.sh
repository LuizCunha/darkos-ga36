#!/bin/bash
set -eu
here=$(cd "$(dirname "$0")" && pwd)
if [ ! -d ds ]; then
    git clone --no-checkout https://github.com/libretro/desmume2015.git ds
fi
cd ds/desmume
git checkout --detach 422b688009ccb9f2917c086a8fe79c8cecb030ae
git diff --exit-code --quiet || exit 1
python3 "$here/patch-ds.py"
sed -i 's/-O2 -DNDEBUG/-O3 -fomit-frame-pointer -DNDEBUG/' Makefile.libretro
make -j8 -f Makefile.libretro platform=unix-armv7-hardfloat CC="arm-linux-gnueabihf-gcc -mcpu=cortex-a7 -mfpu=neon-vfpv4" CXX="arm-linux-gnueabihf-g++ -mcpu=cortex-a7 -mfpu=neon-vfpv4" >../../build.log 2>&1 || { grep -iE 'error:|undefined reference' ../../build.log | head; exit 1; }
arm-linux-gnueabihf-strip --strip-unneeded desmume2015_libretro.so
sha256sum desmume2015_libretro.so
