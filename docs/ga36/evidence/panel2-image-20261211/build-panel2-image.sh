set -euo pipefail
repo='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36'
lab='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/ga36-lab'
build=/home/lcunha/ga36-build/es-panel2-image-20261211
es=/home/lcunha/ga36-build/es-fix-panel2-20261210
revision=$(git -c safe.directory="$repo" -C "$repo" rev-parse HEAD)
python3 "$repo/board/ga36/image/prepare-corrected-rootfs.py" \
 --repo "$repo" --base-rootfs /home/lcunha/ga36-build/boot-review-20261209/rootfs-armhf.tar \
 --resizer /home/lcunha/ga36-build/fat64-20261210/ga36-fatresize \
 --screen-test-binary /home/lcunha/ga36-build/visual-test-20261210/ga36-screen-test --visual-test \
 --emulationstation-binary "$es/emulationstation" \
 --emulationstation-sha256 7ae632a4834143da785e6b5d40bc1a1680ccb8325c499c506eca81c6326b5300 \
 --mesa-root "$es/mesa-install/opt/ga36-mesa" --mesa-manifest "$es/mesa-runtime-manifest.json" \
 --mesa-manifest-sha256 9ea5f1f82bf449d92e71d5fa75b673537b146596808c02017287a53e6a1a024f \
 --work-dir "$build" --repo-revision "$revision"
python3 "$repo/board/ga36/image/assemble.py" --rootfs "$build/rootfs-armhf.tar" \
 --kernel-dir /home/lcunha/ga36-build/kernel-debian-20261209-074522/out \
 --stock-prefix "$lab/analysis/stock-first-128MiB.img" --work-dir "$build" \
 > "$build/image-build.log" 2>&1
sed -n 's/^BUILD_DIRECTORY=/BUILD_DIRECTORY=/p' "$build/image-build.log"
