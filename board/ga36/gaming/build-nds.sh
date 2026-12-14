#!/bin/bash
set -eu
# Use an empty build directory outside the checkout.
git clone https://github.com/libretro/desmume2015.git ds
cd ds/desmume
git checkout --detach 422b688009ccb9f2917c086a8fe79c8cecb030ae
make -j8 -f Makefile.libretro platform=unix-armv7-hardfloat CC="arm-linux-gnueabihf-gcc -mcpu=cortex-a7 -mfpu=neon-vfpv4" CXX="arm-linux-gnueabihf-g++ -mcpu=cortex-a7 -mfpu=neon-vfpv4" >../../ds.log 2>&1 || { grep -iE 'error:|undefined reference' ../../ds.log | head; exit 1; }
arm-linux-gnueabihf-strip --strip-unneeded desmume2015_libretro.so
sha256sum desmume2015_libretro.so
