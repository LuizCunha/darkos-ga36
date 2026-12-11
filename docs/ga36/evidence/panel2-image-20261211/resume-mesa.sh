set -euo pipefail
out=/home/lcunha/ga36-build/es-fix-panel2-20261210
docker commit ga36-mesa-gles1-20261210 darkos-ga36:mesa-build-deps > "$out/mesa-deps-image.txt"
docker run --name ga36-mesa-gles1-build-20261210 --platform linux/amd64 -v "$out:/out" darkos-ga36:mesa-build-deps sh -ec '
 export DEBIAN_FRONTEND=noninteractive
 apt-get install -y --no-install-recommends dpkg-dev xz-utils
 cd /out
 dpkg-source -x mesa_25.0.7-2+deb13u1.dsc
 printf "%s\n" "[binaries]" "c = '\''arm-linux-gnueabihf-gcc'\''" "cpp = '\''arm-linux-gnueabihf-g++'\''" "ar = '\''arm-linux-gnueabihf-ar'\''" "strip = '\''arm-linux-gnueabihf-strip'\''" "pkg-config = '\''pkg-config'\''" "[properties]" "pkg_config_libdir = '\''/usr/lib/arm-linux-gnueabihf/pkgconfig:/usr/share/pkgconfig'\''" "[host_machine]" "system = '\''linux'\''" "cpu_family = '\''arm'\''" "cpu = '\''armv7'\''" "endian = '\''little'\''" > mesa-armhf.ini
 meson setup mesa-build mesa-25.0.7 --cross-file mesa-armhf.ini --prefix=/opt/ga36-mesa --libdir=lib --buildtype=release -Dgallium-drivers=lima,softpipe -Dvulkan-drivers= -Dplatforms= -Dglx=disabled -Degl=enabled -Dgbm=enabled -Dgles1=enabled -Dgles2=enabled -Dopengl=true -Dglvnd=enabled -Dllvm=disabled -Dshared-glapi=enabled -Dvideo-codecs= -Dbuild-tests=false
 ninja -C mesa-build -j4
 DESTDIR=/out/mesa-install meson install -C mesa-build
 dpkg-query -W > /out/mesa-builder-packages.tsv
 ' > "$out/mesa-resume.log" 2>&1
tail -5 "$out/mesa-resume.log"
