set -euo pipefail
out=/home/lcunha/ga36-build/es-fix-panel2-20261210
docker run --rm --network none --platform linux/arm/v7 -v "$out:/out" darkos-ga36:gaming-builder sh -ec '
 ulimit -c 0
 mkdir -p /tmp/player/.emulationstation /tmp/runtime
 chmod 700 /tmp/runtime
 export HOME=/tmp/player XDG_RUNTIME_DIR=/tmp/runtime SDL_VIDEODRIVER=offscreen SDL_AUDIODRIVER=dummy LIBGL_ALWAYS_SOFTWARE=1
 set +e
 /out/emulationstation-before --debug --resolution 640 480 > /out/es-before.log 2>&1
 before=$?
 /out/emulationstation --debug --resolution 640 480 > /out/es-after-stock-mesa.log 2>&1
 after=$?
 set -e
 test "$before" = 134
 test "$after" != 134
 test "$after" != 0
 grep -q "basic_string: construction from null" /out/es-before.log
 grep -q "GA36: SDL_GL_CreateContext failed:" /out/es-after-stock-mesa.log
 printf "before_exit=%s\nafter_exit=%s\n" "$before" "$after" > /out/error-regression.txt
 cat /out/error-regression.txt
 tail -4 /out/es-after-stock-mesa.log
 '
