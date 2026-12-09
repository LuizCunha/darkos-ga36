#!/usr/bin/env bash
set -euo pipefail
build_dir="$HOME/ga36-build/rootfs-$(date +%Y%m%d-%H%M%S)"
source_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
mkdir -p "$build_dir/context"
cp -a "$source_dir/." "$build_dir/context/"
printf '%s\n' "$build_dir"
docker buildx build --platform linux/arm/v7 --load -t darkos-ga36:rootfs-prototype --progress plain "$build_dir/context" 2>&1 | tee "$build_dir/build.log"
docker run --rm --platform linux/arm/v7 darkos-ga36:rootfs-prototype sh -ec 'dpkg --print-architecture; /usr/lib/systemd/systemd --version; locale -a; test -e /usr/lib/arm-linux-gnueabihf/dri/lima_dri.so; dpkg --audit; test ! -s /etc/machine-id; test ! -e /usr/sbin/policy-rc.d' | tee "$build_dir/validation.log"
cid=$(docker create --platform linux/arm/v7 darkos-ga36:rootfs-prototype)
trap 'docker rm "$cid" >/dev/null' EXIT
docker export --output "$build_dir/rootfs-armhf.tar" "$cid"
sha256sum "$build_dir/rootfs-armhf.tar" | tee "$build_dir/SHA256SUMS"
docker image inspect darkos-ga36:rootfs-prototype > "$build_dir/image-inspect.json"