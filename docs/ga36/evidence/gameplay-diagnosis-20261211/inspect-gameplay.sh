set -eu
out='/mnt/c/Users/Luiz Henrique/Documents/Codex/2026-12-08/referenced-chatgpt-conversation-this-is-an/outputs/gameplay-boot-evidence-20261211'
image="$out/root-after-gameplay.ext4"
for path in /etc/emulationstation /etc/emulationstation/es_input.cfg /home/player/.emulationstation/es_input.cfg; do
 echo "=== $path"
 debugfs -R "stat $path" "$image"
 if [ "$path" != /etc/emulationstation ]; then debugfs -R "cat $path" "$image"; fi
done > "$out/input-config-inspection.txt" 2>&1
cat "$out/input-config-inspection.txt"