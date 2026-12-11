set -eu
out='/mnt/c/Users/Luiz Henrique/Documents/Codex/2026-12-08/referenced-chatgpt-conversation-this-is-an/outputs/gameplay-boot-evidence-20261211'
root=/home/lcunha/ga36-build/fsinfo-visual-image-20261210/image-debian-mbetsgtz/root
qemu-arm-static -L "$root" "$root/usr/bin/journalctl" --directory="$out/extracted/journal" --list-boots --no-pager > "$out/boot-list.txt"
grep -E 'CONFIG_CPU_FREQ|CONFIG_CPUFREQ' /home/lcunha/ga36-build/kernel-debian-20261209-074522/out/kernel_config.txt > "$out/kernel-cpufreq.txt"
sed -n '286,312p;387,399p;444,450p' /home/lcunha/ga36-build/gaming-sources-20261209/es/es-core/src/InputManager.cpp > "$out/input-source-excerpt.txt"
cat "$out/boot-list.txt"