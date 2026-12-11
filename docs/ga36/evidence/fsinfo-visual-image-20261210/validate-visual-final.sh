set -euo pipefail
workspace='/mnt/c/Users/Luiz Henrique/Documents/Codex/2026-12-08/referenced-chatgpt-conversation-this-is-an'
repo='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36'
base=/home/lcunha/ga36-build/fsinfo-visual-image-20261210
root="$base/image-debian-mbetsgtz/root"
python3 "$workspace/work/verify-visual-image.py"
PYTHONHOME="$root/usr" qemu-arm-static -L "$root" "$root/usr/bin/python3.13" \
    "$repo/board/ga36/integration/tests/test-fsinfo.py" --repo "$repo" --work-dir "$base" \
    --fsck-command "qemu-arm-static -L $root $root/usr/sbin/fsck.vfat" > "$base/fsinfo-runtime-arm.json"
cat "$base/fsinfo-runtime-arm.json"
