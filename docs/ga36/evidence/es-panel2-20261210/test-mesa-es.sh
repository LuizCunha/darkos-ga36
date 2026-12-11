set -euo pipefail
out=/home/lcunha/ga36-build/es-fix-panel2-20261210
repo='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36'
docker run --rm --network none --platform linux/arm/v7 \
 -v "$out:/out" -v "$repo/board/ga36/gaming/overlay:/config:ro" -v "$out/mesa-install/opt/ga36-mesa:/opt/ga36-mesa:ro" darkos-ga36:gaming-builder sh -ec '
 ulimit -c 0
 mkdir -p /tmp/player/.emulationstation /tmp/runtime
 chmod 700 /tmp/runtime
 cp /out/emulationstation /src/es/emulationstation
 mkdir -p /etc/emulationstation /roms/nes
 cp /config/etc/emulationstation/es_systems.cfg /etc/emulationstation/
 cp /config/home/player/.emulationstation/es_settings.cfg /tmp/player/.emulationstation/
 printf "GA36 listing fixture only, not a game" > /roms/nes/diagnostic.nes
 export HOME=/tmp/player XDG_RUNTIME_DIR=/tmp/runtime SDL_VIDEODRIVER=offscreen SDL_AUDIODRIVER=dummy LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=softpipe
 export LD_LIBRARY_PATH=/opt/ga36-mesa/lib __EGL_VENDOR_LIBRARY_FILENAMES=/opt/ga36-mesa/share/glvnd/egl_vendor.d/50_mesa.json
 /out/probe-gles > /out/probe-fixed-mesa.txt 2>&1
 set +e
 timeout 25 /src/es/emulationstation --debug --resolution 640 480 > /out/es-fixed-mesa.txt 2>&1
 status=$?
 set -e
 printf "exit=%s\n" "$status" > /out/es-fixed-mesa-status.txt
 grep -q "GA36: GL version=OpenGL ES-CM 1.1" /out/es-fixed-mesa.txt
 test "$status" = 124
 cat /out/probe-fixed-mesa.txt
 tail -14 /out/es-fixed-mesa.txt
 '
