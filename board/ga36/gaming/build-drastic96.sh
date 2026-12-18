#!/bin/bash
set -eu
g=$(cd "$(dirname "$0")" && pwd)
echo "e36501311c9f36c97d52ad3e8315ddbdfe02397a319140270695c3f10e02368c  drastic.tgz" | sha256sum -c -
mkdir -p package
tar --no-same-owner -xzf drastic.tgz -C package
for variant in release probe; do
 flags=''
 if [ "$variant" = probe ]; then flags=-DGA36_PROBE; fi
 arm-linux-gnueabihf-gcc -O2 -Wall -Werror $flags -shared -fPIC "$g/drastic-sdl.c" -o "$variant.so" -ldl
done
sha256sum release.so package/drastic/drastic
