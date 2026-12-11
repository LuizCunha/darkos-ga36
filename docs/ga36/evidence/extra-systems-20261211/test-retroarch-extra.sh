set -euo pipefail
out=/home/lcunha/ga36-build/extra-systems-20261211
docker run --rm --network none --platform linux/arm/v7 -v "$out:/out" darkos-ga36:runtime-panel2-test-20261211 sh -ec '
 mkdir -p /tmp/ra-saves /tmp/ra-states
 printf "%s\n" "video_driver = \"null\"" "audio_driver = \"null\"" "input_driver = \"null\"" "input_joypad_driver = \"null\"" "config_save_on_exit = \"false\"" "savefile_directory = \"/tmp/ra-saves\"" "savestate_directory = \"/tmp/ra-states\"" > /tmp/test.cfg
 for ext in sms gg gbc; do
  if [ "$ext" = gbc ]; then core=/usr/lib/arm-linux-gnueabihf/libretro/gambatte_libretro.so; else core=/usr/local/lib/libretro/picodrive_libretro.so; fi
  timeout -k 5 45 /usr/bin/retroarch --config /home/player/.config/retroarch/retroarch.cfg --appendconfig /tmp/test.cfg --max-frames 120 --verbose -L "$core" "/out/fixtures/ga36-test.$ext" > "/out/retroarch-$ext.txt" 2>&1
  printf "%s: RetroArch exited successfully after 120 frames\n" "$ext"
 done
 ' > "$out/retroarch-tests.txt" 2>&1
cat "$out/retroarch-tests.txt"
