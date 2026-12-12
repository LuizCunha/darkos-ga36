set -euo pipefail
base=/home/lcunha/ga36-build/controls-performance-image-20261211
docker import --platform linux/arm/v7 "$base/rootfs-armhf.tar" darkos-ga36:controls-performance-test-20261211 > "$base/test-image-id.txt"
docker run --rm --network none --platform linux/arm/v7 -v "$base:/evidence" -v /home/lcunha/ga36-build/extra-systems-20261211/fixtures:/fixtures:ro darkos-ga36:controls-performance-test-20261211 /bin/sh -ec '
 mkdir -p /tmp/runtime; chown player:player /tmp/runtime; chmod 700 /tmp/runtime
 runuser -u player -- sh -ec '\''
   for dir in /home/player /home/player/.cache /home/player/.emulationstation; do
     test -w "$dir"
     (set -C; printf "permission test\n" > "$dir/.ga36-write-check")
     rm "$dir/.ga36-write-check"
   done
 '\''
 printf "PASS: player can write home, cache and menu configuration\n" > /evidence/player-permissions.txt
 export HOME=/home/player XDG_RUNTIME_DIR=/tmp/runtime SDL_VIDEODRIVER=offscreen SDL_AUDIODRIVER=dummy LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=softpipe
 export LD_LIBRARY_PATH=/opt/ga36-mesa/lib __EGL_VENDOR_LIBRARY_FILENAMES=/opt/ga36-mesa/share/glvnd/egl_vendor.d/50_mesa.json
 runuser -u player -- python3 -c '\''from pathlib import Path; import xml.etree.ElementTree as E; p=Path("/etc/emulationstation/es_input.cfg"); assert p.is_symlink(); t=E.parse(p); t.write(p,encoding="utf-8"); assert E.parse(p).getroot().find("inputConfig").get("deviceName")=="GA36-MB Gamepad"; print("PASS: mapping persisted as player")'\''
 for scenario in empty fixture; do
   if [ "$scenario" = fixture ]; then
     mkdir -p /roms/nes /roms/mastersystem /roms/gamegear /roms/gbc
     cp /fixtures/ga36-test.sms /roms/mastersystem/
     cp /fixtures/ga36-test.gg /roms/gamegear/
     cp /fixtures/ga36-test.gbc /roms/gbc/
     printf "GA36 listing fixture only; not executable game data" > /roms/nes/diagnostic.nes
   fi
   set +e
   runuser -u player -- timeout -k 5 25 /opt/emulationstation/emulationstation --debug --resolution 640 480 > "/evidence/rootfs-$scenario.txt" 2>&1
   status=$?
   set -e
   printf "%s exit=%s\n" "$scenario" "$status" >> /evidence/rootfs-smoke-status.txt
   test "$status" = 124
   grep -q "GA36 locale: MENU PRINCIPAL" "/evidence/rootfs-$scenario.txt"
   grep -q "GA36: GL version=OpenGL ES-CM 1.1" "/evidence/rootfs-$scenario.txt"
   grep -q "EmulationStation cleanly shutting down" "/evidence/rootfs-$scenario.txt"
   if grep -q "Permission denied\|basic_string: construction from null\|Segmentation fault" "/evidence/rootfs-$scenario.txt"; then exit 1; fi
 done
 '
cat "$base/player-permissions.txt" "$base/rootfs-smoke-status.txt"
