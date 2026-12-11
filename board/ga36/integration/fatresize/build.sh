#!/bin/sh
set -eu
source_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
output=${1:?usage: build.sh /absolute/path/to/ga36-fatresize}
case "$output" in /*) ;; *) echo 'Output must be absolute' >&2; exit 1;; esac
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT HUP INT TERM
cp "$source_dir/fatresize.c" "$source_dir/config.h" "$tmp/"
patch -s -d "$tmp" -p1 < "$source_dir/ga36.patch"
parted_cflags=${PARTED_CFLAGS-$(pkg-config --cflags libparted)}
parted_libs=${PARTED_LIBS--lparted-fs-resize $(pkg-config --libs libparted)}
# Compiler flag variables intentionally undergo word splitting, as in make.
${CC:-cc} ${CFLAGS:--O2} -D_FILE_OFFSET_BITS=64 -D_TIME_BITS=64 $parted_cflags -I"$tmp" \
    "$tmp/fatresize.c" ${LDFLAGS:-} $parted_libs -ldl -o "$output"
