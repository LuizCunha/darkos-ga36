set -euo pipefail
out=/home/lcunha/ga36-build/es-fix-panel2-20261210
docker run --name ga36-mesa-gles1-20261210 --platform linux/amd64 \
 -v "$out:/out" debian:trixie-slim sh -ec '
 export DEBIAN_FRONTEND=noninteractive
 dpkg --add-architecture armhf
 sed -i "s/Types: deb$/Types: deb deb-src/" /etc/apt/sources.list.d/debian.sources
 apt-get update
 apt-get install -y --no-install-recommends gcc-arm-linux-gnueabihf g++-arm-linux-gnueabihf meson ninja-build pkg-config python3-mako python3-yaml python3-packaging bison flex ca-certificates dpkg-dev xz-utils libdrm-dev:armhf libexpat1-dev:armhf zlib1g-dev:armhf libzstd-dev:armhf libglvnd-dev:armhf
 cd /out
 apt-get source mesa=25.0.7-2+deb13u1
 printf "%s\n" "[binaries]" "c = '\''arm-linux-gnueabihf-gcc'\''" "cpp = '\''arm-linux-gnueabihf-g++'\''" "ar = '\''arm-linux-gnueabihf-ar'\''" "strip = '\''arm-linux-gnueabihf-strip'\''" "pkg-config = '\''pkg-config'\''" "[properties]" "pkg_config_libdir = '\''/usr/lib/arm-linux-gnueabihf/pkgconfig:/usr/share/pkgconfig'\''" "[host_machine]" "system = '\''linux'\''" "cpu_family = '\''arm'\''" "cpu = '\''armv7'\''" "endian = '\''little'\''" > mesa-armhf.ini
 meson setup mesa-build mesa-25.0.7 --cross-file mesa-armhf.ini --prefix=/opt/ga36-mesa --libdir=lib --buildtype=release -Dgallium-drivers=lima,softpipe -Dvulkan-drivers= -Dplatforms= -Dglx=disabled -Degl=enabled -Dgbm=enabled -Dgles1=enabled -Dgles2=enabled -Dopengl=true -Dglvnd=enabled -Dllvm=disabled -Dshared-glapi=enabled -Dvideo-codecs= -Dbuild-tests=false
 ninja -C mesa-build -j4
 DESTDIR=/out/mesa-install meson install -C mesa-build
 dpkg-query -W > mesa-builder-packages.tsv
 ' > "$out/mesa-build.log" 2>&1
tail -8 "$out/mesa-build.log"
