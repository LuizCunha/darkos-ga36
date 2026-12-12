set -eu
root=/home/lcunha/ga36-build/sync-image-20261212/image-debian-k76eoi5j/root
g='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36/board/ga36/gaming'
cd "$(mktemp -d)"
export HOME="$PWD"
trap 'rm -f -- test.cfg probe.bin log profile.cfg; rm -rf -- .config/retroarch; rm -f -- content*.lpl; rmdir "$PWD" 2>/dev/null || true' EXIT
printf probe > probe.bin
for name in baseline mgba-sync sync-audio; do
 printf 'video_driver = "null"\naudio_driver = "null"\ninput_driver = "null"\ninput_joypad_driver = "null"\nconfig_save_on_exit = "true"\n' > test.cfg
 if [ "$name" = baseline ];then cp "$root/etc/retroarch/ga36/mgba-sync.cfg" profile.cfg;else cp "$g/overlay/etc/retroarch/ga36/$name.cfg" profile.cfg;fi
 timeout 20 qemu-arm-static -L "$root" "$root/usr/bin/retroarch" --config "$PWD/test.cfg" --appendconfig "$PWD/profile.cfg" --max-frames 15 -L /home/lcunha/ga36-build/sync-tests-20261211/log-probe.so "$PWD/probe.bin" >log 2>&1
 echo "$name"
 grep -E '^(input_player1_analog_dpad_mode|audio_sync|video_vsync) =' test.cfg
 if [ "$name" != baseline ];then grep -q '^input_player1_analog_dpad_mode = "3"' test.cfg;fi
done
