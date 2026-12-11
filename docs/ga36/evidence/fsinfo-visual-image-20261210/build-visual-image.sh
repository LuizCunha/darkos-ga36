set -euo pipefail
repo='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36'
lab='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/ga36-lab'
build=/home/lcunha/ga36-build/fsinfo-visual-image-20261210
python3 "$repo/board/ga36/image/prepare-corrected-rootfs.py" \
    --repo "$repo" --base-rootfs /home/lcunha/ga36-build/boot-review-20261209/rootfs-armhf.tar \
    --resizer /home/lcunha/ga36-build/fat64-20261210/ga36-fatresize \
    --screen-test-binary /home/lcunha/ga36-build/visual-test-20261210/ga36-screen-test --visual-test \
    --work-dir "$build" --repo-revision 62a4944d075cd24e741005edddb6dec71e9c06ef
python3 "$repo/board/ga36/image/assemble.py" --rootfs "$build/rootfs-armhf.tar" \
    --kernel-dir /home/lcunha/ga36-build/kernel-debian-20261209-074522/out \
    --stock-prefix "$lab/analysis/stock-first-128MiB.img" --work-dir "$build" \
    > "$build/image-build.log" 2>&1
sed -n 's/^BUILD_DIRECTORY=/BUILD_DIRECTORY=/p' "$build/image-build.log"
echo 'ASSEMBLY_COMPLETED'
