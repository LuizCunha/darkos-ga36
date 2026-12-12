#!/usr/bin/env python3
"""Build experimental GA36 images from regular files; never opens block devices."""
import argparse, errno, gzip, hashlib, json, os, pathlib, shutil, stat, struct, subprocess, tempfile

def run(*args):
    subprocess.run(args, check=True)

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()

def regular(path):
    path = pathlib.Path(path).resolve(strict=True)
    if not stat.S_ISREG(path.stat().st_mode):
        raise ValueError(f'Only regular files accepted: {path}')
    return path

def copy_sparse(source, target, offset):
    with source.open('rb') as src:
        pos, size = 0, source.stat().st_size
        while pos < size:
            try:
                start = os.lseek(src.fileno(), pos, os.SEEK_DATA)
            except OSError as exc:
                if exc.errno == errno.ENXIO:
                    break
                raise
            end = min(os.lseek(src.fileno(), start, os.SEEK_HOLE), size)
            src.seek(start)
            target.seek(offset + start)
            remaining = end - start
            while remaining:
                data = src.read(min(1024 * 1024, remaining))
                if not data:
                    raise IOError('Unexpected EOF')
                target.write(data)
                remaining -= len(data)
            pos = end

def sanitize_rootfs(root):
    """Remove build-container markers before the firmware's first real boot."""
    root = root.resolve(strict=True)
    removed = []
    for name in ('.dockerenv', 'run/.containerenv', 'run/systemd/container'):
        candidate = root / name
        if not candidate.parent.resolve().is_relative_to(root):
            raise ValueError(f'Container marker parent escapes rootfs: {name}')
        if candidate.exists() or candidate.is_symlink():
            if candidate.is_dir() and not candidate.is_symlink():
                raise ValueError(f'Container marker is unexpectedly a directory: {name}')
            candidate.unlink()
            removed.append(name)
    return removed

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--panels',nargs='+',type=int,choices=[1,2],default=[1,2])
    parser.add_argument('--mode-c', action='store_true')
    parser.add_argument('--sync-test', action='store_true')
    parser.add_argument('--performance-test', action='store_true')
    parser.add_argument('--rootfs', required=True)
    parser.add_argument('--kernel-dir', required=True)
    parser.add_argument('--stock-prefix', required=True)
    parser.add_argument('--work-dir', required=True)
    args = parser.parse_args()
    rootfs, prefix = regular(args.rootfs), regular(args.stock_prefix)
    kernel_dir = pathlib.Path(args.kernel_dir).resolve(strict=True)
    modules = regular(kernel_dir / 'kernel-modules.tar')
    release = regular(kernel_dir / 'kernel-release.txt').read_text().strip()
    if not release or '/' in release or '..' in release:
        raise ValueError('Invalid kernel release')
    if digest(prefix) != 'a3a5f56009ec6d6bad9c87b1fcabcd06a274886fe20a3e0483adeb6bf6bfb808':
        raise ValueError('Unexpected stock prefix')
    work = pathlib.Path(args.work_dir).resolve(strict=True)
    build = pathlib.Path(tempfile.mkdtemp(prefix='image-debian-', dir=work))
    print(f'BUILD_DIRECTORY={build}', flush=True)
    root, modroot = build / 'root', build / 'modules'
    root.mkdir(); modroot.mkdir()
    run('tar', '--numeric-owner', '-xf', str(rootfs), '-C', str(root))
    removed_markers = sanitize_rootfs(root)
    run('tar', '--numeric-owner', '-xf', str(modules), '-C', str(modroot))
    shutil.copytree(modroot / 'lib/modules', root / 'usr/lib/modules', dirs_exist_ok=True, symlinks=True)
    run('depmod', '-b', str(root), release)
    (root / 'etc/fstab').write_text('LABEL=linux / ext4 defaults,noatime 0 1\nLABEL=EASYROMS /roms vfat defaults,nofail,uid=1000,gid=1000,umask=0022 0 0\n')
    (root / 'etc/systemd/journald.conf.d').mkdir(parents=True, exist_ok=True)
    (root / 'etc/systemd/journald.conf.d/ga36.conf').write_text('[Journal]\nStorage=persistent\nSystemMaxUse=32M\n')
    (root / 'var/log/journal').mkdir(parents=True, exist_ok=True)
    shutil.copy2(kernel_dir / 'kernel_config.txt', root / 'usr/share/darkos-ga36/kernel.config')
    (root / 'usr/share/darkos-ga36/image-status.txt').write_text('EXPERIMENTAL: this build requires a new device boot test; panel profile unresolved; recovery credentials are managed separately.\n')
    rootimg, gamesimg = build / 'root.ext4', build / 'games.fat32'
    with rootimg.open('xb') as f: f.truncate(2 * 1024**3)
    with gamesimg.open('xb') as f: f.truncate(1920 * 1024**2)
    run('mkfs.ext4', '-F', '-L', 'linux', '-m', '0', '-d', str(root), str(rootimg))
    run('e2fsck', '-fn', str(rootimg))
    run('mkfs.vfat', '-F', '32', '-n', 'EASYROMS', str(gamesimg))
    for name in ['bios', 'nes', 'snes', 'gb', 'gba', 'megadrive', 'psx', 'mastersystem', 'gamegear', 'gbc', 'saves', 'states', 'screenshots']:
        run('mmd', '-i', str(gamesimg), '::/' + name)
    readme = build / 'LEIA-ME.txt'
    readme.write_text('Imagem experimental dArkOS-GA36. Consulte o manifesto do rootfs para componentes. Nao testada no console.\n')
    run('mcopy', '-i', str(gamesimg), str(readme), '::/LEIA-ME.txt')
    if args.performance_test:
        marker = build/'DESEMPENHO.txt'
        marker.write_text('Coleta de desempenho ativa. Remova este arquivo para desativar.\n')
        run('mcopy', '-i', str(gamesimg), str(marker), '::/DESEMPENHO.txt')
    if args.mode_c:
        marker=build/'MODO-C.txt'
        marker.write_text('Video em thread separada. Renomeie para OFF-C.txt para comparar com A.\n')
        run('mcopy','-i',str(gamesimg),str(marker),'::/MODO-C.txt')
    if args.sync_test:
        sync_marker = build/'TESTE-SINCRONIA.txt'
        sync_marker.write_text('GBA e SNES com VSync desligado. Modo A padrao. Crie MODO-B.txt para ativar VSync ou MODO-C.txt para video em thread.\n')
        run('mcopy', '-i', str(gamesimg), str(sync_marker), '::/TESTE-SINCRONIA.txt')
    run('fsck.vfat', '-n', str(gamesimg))
    mbr = bytearray(512)
    struct.pack_into('<I', mbr, 440, 0x36474144)
    for slot, typ, start, size in [(0, 0x83, 262144, 4194304), (1, 0x0b, 4456448, 3932160)]:
        struct.pack_into('<B3sB3sII', mbr, 446 + slot * 16, 0, b'\xfe\xff\xff', typ, b'\xfe\xff\xff', start, size)
    mbr[510:] = b'\x55\xaa'
    manifest = {'mode_c':args.mode_c, 'sync_test_enabled':args.sync_test, 'performance_test_enabled':args.performance_test, 'status': 'experimental-not-device-tested', 'removed_container_markers': removed_markers, 'kernel_release': release, 'rootfs_input_sha256': digest(rootfs), 'kernel_modules_sha256': digest(modules), 'stock_prefix_sha256': digest(prefix), 'rootfs_partition_sha256': digest(rootimg), 'games_partition_sha256': digest(gamesimg), 'root_start': 134217728, 'games_start': 2281701376, 'image_size': 4294967296, 'variants': []}
    for panel in dict.fromkeys(args.panels):
        kernel = regular(kernel_dir / f'android_boot_a33_panel{panel}.img')
        if kernel.stat().st_size > 134217728 - 88080384:
            raise ValueError('Kernel exceeds reserved region')
        image = build / f'darkos-ga36-a33-panel{panel}-EXPERIMENTAL.img'
        with image.open('xb') as dst, prefix.open('rb') as src:
            dst.truncate(4294967296)
            dst.write(mbr)
            src.seek(512)
            dst.write(src.read(88080384 - 512))
            dst.write(kernel.read_bytes())
            copy_sparse(rootimg, dst, 134217728)
            copy_sparse(gamesimg, dst, 2281701376)
        run('parted', '-s', str(image), 'unit', 's', 'print')
        compressed = image.with_suffix('.img.gz')
        with image.open('rb') as src, compressed.open('xb') as dst:
            with gzip.GzipFile(filename='', mode='wb', fileobj=dst, compresslevel=1, mtime=0) as gz:
                shutil.copyfileobj(src, gz, 1024 * 1024)
        manifest['variants'].append({'panel': panel, 'file': image.name, 'image_sha256': digest(image), 'compressed_file': compressed.name, 'compressed_sha256': digest(compressed), 'kernel_sha256': digest(kernel)})
    (build / 'image-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps(manifest, indent=2), flush=True)

if __name__ == '__main__':
    main()
