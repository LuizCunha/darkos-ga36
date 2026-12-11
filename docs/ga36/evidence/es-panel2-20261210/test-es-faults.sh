set -euo pipefail
out=/home/lcunha/ga36-build/es-fix-panel2-20261210
ws='/mnt/c/Users/Luiz Henrique/Documents/Codex/2026-12-08/referenced-chatgpt-conversation-this-is-an'
docker run --rm --network none --platform linux/arm/v7 \
 -v "$out:/out" -v "$ws/work:/work:ro" -v "$out/mesa-install/opt/ga36-mesa:/opt/ga36-mesa:ro" darkos-ga36:gaming-builder sh -ec '
 gcc -shared -fPIC /work/es-faults.c $(sdl2-config --cflags --libs) -ldl -o /out/es-faults.so
 cp /out/emulationstation /src/es/emulationstation
 mkdir -p /tmp/player/.emulationstation /tmp/runtime; chmod 700 /tmp/runtime
 export HOME=/tmp/player XDG_RUNTIME_DIR=/tmp/runtime SDL_VIDEODRIVER=offscreen SDL_AUDIODRIVER=dummy LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=softpipe
 export LD_LIBRARY_PATH=/opt/ga36-mesa/lib __EGL_VENDOR_LIBRARY_FILENAMES=/opt/ga36-mesa/share/glvnd/egl_vendor.d/50_mesa.json
 for fault in create current query; do
   set +e
   GA36_TEST_FAULT=$fault LD_PRELOAD=/out/es-faults.so /src/es/emulationstation --debug --resolution 640 480 > /out/fault-$fault.txt 2>&1
   status=$?
   set -e
   test "$status" = 1
   grep -q "ERROR.*GA36:" /out/fault-$fault.txt
   printf "%s: exit=%s\n" "$fault" "$status"
 done
 ' > "$out/fault-tests.txt" 2>&1
cat "$out/fault-tests.txt"
