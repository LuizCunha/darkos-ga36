set -eu
b=/home/lcunha/ga36-build/mode-c-20261212
root=/home/lcunha/ga36-build/sync-image-20261212/image-debian-k76eoi5j/root
g='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36/board/ga36/gaming'
cd "$(mktemp -d)"
export HOME="$PWD"
cp "$g/overlay/etc/retroarch/ga36/mgba-sync-thread.cfg" profile.cfg
printf 'video_driver = "null"\naudio_driver = "null"\ninput_driver = "null"\ninput_joypad_driver = "null"\nconfig_save_on_exit = "true"\n' > test.cfg
printf probe > probe.bin
timeout 30 qemu-arm-static -L "$root" -E LD_PRELOAD="$b/ga36-flip.so" -E GA36_FLIP_REPORT="$PWD/flips.json" "$root/usr/bin/retroarch" --config "$PWD/test.cfg" --appendconfig "$PWD/profile.cfg" --verbose --max-frames 30 -L /home/lcunha/ga36-build/sync-tests-20261211/log-probe.so "$PWD/probe.bin" >log 2>&1 || { tail -12 log; exit 1; }
grep -E '^(video_threaded|video_vsync|audio_sync|libretro_log_level) =' test.cfg
test -s flips.json
grep -q 'GA36_PROBE_WARN' log
! grep -q 'GA36_PROBE_INFO' log
