#!/usr/bin/env python3
"""Apply verified GA36 boot fixes to the private, previously exported ARM rootfs."""
import argparse
import runpy
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess

BASE_SHA256 = 'ac10ec3a43dc2d46001f6ece2d2d8f29d0358bcdf3da1ccff99620c92dca0da3'

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for data in iter(lambda:f.read(1048576),b''): h.update(data)
    return h.hexdigest()

def regular(path):
    p=Path(path).resolve(strict=True)
    if not stat.S_ISREG(p.stat().st_mode): raise ValueError('Regular files only: '+str(p))
    return p

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ['repo','base-rootfs','resizer','work-dir','repo-revision']: parser.add_argument('--'+arg,required=True)
    parser.add_argument('--screen-test-binary',required=True)
    parser.add_argument('--emulationstation-binary')
    parser.add_argument('--emulationstation-sha256')
    parser.add_argument('--visual-test',action='store_true')
    parser.add_argument('--frontend-catalog')
    parser.add_argument('--frontend-catalog-sha256')
    parser.add_argument('--mesa-root')
    parser.add_argument('--mesa-manifest')
    parser.add_argument('--mesa-manifest-sha256')
    args=parser.parse_args()
    repo=Path(args.repo).resolve(strict=True)
    archive, resizer=regular(args.base_rootfs), regular(args.resizer)
    if digest(archive)!=BASE_SHA256: raise ValueError('Unexpected base rootfs export')
    expected=(repo/'docs/ga36/evidence/expansion64-20261210/binary-SHA256SUMS.txt').read_text().split()[0]
    if digest(resizer)!=expected: raise ValueError('Resizer differs from tested ARM binary')
    screen=regular(args.screen_test_binary)
    screen_hash=(repo/'docs/ga36/evidence/fsinfo-visual-20261210/arm-screen-SHA256SUMS.txt').read_text().split()[0]
    if digest(screen)!=screen_hash: raise ValueError('Screen test differs from validated ARM binary')
    work=Path(args.work_dir).resolve(); work.mkdir(mode=0o700,parents=True,exist_ok=False)
    root=work/'root'; root.mkdir()
    subprocess.run(['tar','--numeric-owner','-xf',str(archive),'-C',str(root)],check=True)
    changes={}
    def install(src, relative, mode):
        target=root/relative
        if not target.parent.resolve().is_relative_to(root): raise ValueError('Destination escapes root')
        target.parent.mkdir(parents=True,exist_ok=True)
        if target.is_symlink(): raise ValueError('Unexpected destination symlink')
        shutil.copyfile(src,target);target.chmod(mode);os.chown(target,0,0)
        changes[relative]={'sha256':digest(target),'mode':oct(mode)}
    install(repo/'board/ga36/gaming/overlay/etc/emulationstation/es_systems.cfg',
            'etc/emulationstation/es_systems.cfg',0o644)
    drm_headers=Path(os.environ.get('GA36_DRM_INCLUDE','/usr/include'))
    probe=work/'ga36-flip.so'
    subprocess.run(['arm-linux-gnueabihf-gcc','-I'+str(drm_headers),'-I'+str(drm_headers/'libdrm'),'-O2','-shared','-fPIC',str(repo/'board/ga36/gaming/flip-probe.c'),'-o',str(probe),'-ldl','-pthread'],check=True)
    install(probe,'usr/local/lib/ga36-flip.so',0o755)
    kms=work/'ga36-snes.so'
    subprocess.run(['arm-linux-gnueabihf-gcc','-DGA36_SNES','-I'+str(drm_headers),'-I'+str(drm_headers/'libdrm'),'-O2','-shared','-fPIC',str(repo/'board/ga36/gaming/flip-probe.c'),'-o',str(kms),'-ldl','-pthread'],check=True)
    install(kms,'usr/local/lib/ga36-snes.so',0o755)
    pcm=work/'ga36-psx-audio.so'
    subprocess.run(['arm-linux-gnueabihf-gcc','-O2','-shared','-fPIC',str(repo/'board/ga36/gaming/psx-audio.c'),'-o',str(pcm),'-ldl'],check=True)
    install(pcm,'usr/local/lib/ga36-psx-audio.so',0o755)
    install(repo/'board/ga36/gaming/overlay/usr/local/bin/ga36-osd',
            'usr/local/bin/ga36-osd',0o644)
    relative='home/player/.config/retroarch/retroarch.cfg'
    cfg=root/relative
    if cfg.is_file() and not cfg.is_symlink():
        merge=runpy.run_path(str(repo/'board/ga36/gaming/osd-settings.py'))['merge']
        cfg.write_text(merge(cfg.read_text()))
        changes[relative]={'sha256':digest(cfg),'mode':oct(stat.S_IMODE(cfg.stat().st_mode))}
    install(repo/'board/ga36/gaming/overlay/usr/local/bin/ga36-measure-run',
            'usr/local/bin/ga36-measure-run',0o755)
    install(repo/'board/ga36/gaming/overlay/usr/local/bin/ga36-run-core',
            'usr/local/bin/ga36-run-core',0o755)
    for system in ['mastersystem','gamegear','gbc','psx-buffer','psx-sync','mgba-log','snes-dpad','mgba-sync','sync-audio','mgba-sync-thread','sync-audio-thread']:
        install(repo/('board/ga36/gaming/overlay/etc/retroarch/ga36/'+system+'.cfg'),
                'etc/retroarch/ga36/'+system+'.cfg',0o644)
        if system in ('mastersystem','gamegear','gbc'):
            (root/'roms'/system).mkdir(parents=True,exist_ok=True)
    install(repo/'board/ga36/integration/overlay/usr/local/sbin/ga36-expand-roms',
            'usr/local/sbin/ga36-expand-roms',0o755)
    install(resizer,'usr/local/sbin/ga36-fatresize',0o755)
    install(screen,'usr/local/sbin/ga36-screen-test',0o755)
    install(repo/'board/ga36/display/ga36-screen-test.c','usr/share/darkos-ga36/sources/ga36-screen-test.c',0o644)
    if args.emulationstation_binary:
        es=regular(args.emulationstation_binary)
        if not args.emulationstation_sha256 or digest(es)!=args.emulationstation_sha256:
            raise ValueError('EmulationStation does not match validated binary hash')
        install(es,'opt/emulationstation/emulationstation',0o755)
    elif args.emulationstation_sha256:
        raise ValueError('Hash provided without EmulationStation binary')
    # Later Docker COPY overlays reset parent directory ownership to root.
    # Normalize only the newly extracted private image, never a live user home.
    player=next(line.split(':') for line in (root/'etc/passwd').read_text().splitlines() if line.startswith('player:'))
    uid,gid=int(player[2]),int(player[3])
    if player[5]!='/home/player' or uid==0 or gid==0: raise ValueError('Unexpected player account')
    home=root/'home/player'
    if home.is_symlink() or not home.is_dir(): raise ValueError('Unexpected player home')
    for parent,dirs,files in os.walk(home,followlinks=False):
        os.chown(parent,uid,gid,follow_symlinks=False)
        for name in dirs+files:
            os.chown(Path(parent)/name,uid,gid,follow_symlinks=False)
    cache=home/'.cache'
    if cache.is_symlink(): raise ValueError('Unexpected cache symlink')
    cache.mkdir(exist_ok=True);os.chown(cache,uid,gid);cache.chmod(0o700)
    src=repo/'board/ga36/integration/fatresize'
    for f in sorted(src.iterdir()):
        if f.is_file(): install(f,'usr/share/darkos-ga36/sources/fatresize/'+f.name,0o644)
    overlay=repo/'board/ga36/display/overlay'
    for f in sorted(overlay.rglob('*')):
        if f.is_file() and '__pycache__' not in f.parts and f.suffix != '.pyc':
            relative=f.relative_to(overlay).as_posix()
            install(f,relative,0o755 if relative.startswith('usr/local/') else 0o644)
    install(repo/'board/ga36/audio/overlay/usr/local/bin/ga36-audio',
            'usr/local/bin/ga36-audio',0o755)
    install(repo/'board/ga36/power/overlay/usr/local/bin/ga36-power',
            'usr/local/bin/ga36-power',0o755)
    install(repo/'board/ga36/power/overlay/etc/udev/rules.d/70-ga36-backlight.rules',
            'etc/udev/rules.d/70-ga36-backlight.rules',0o644)
    if args.frontend_catalog or args.frontend_catalog_sha256:
        if not args.frontend_catalog or not args.frontend_catalog_sha256:
            raise ValueError('Frontend catalog and its hash are required together')
        catalog=regular(args.frontend_catalog)
        if digest(catalog)!=args.frontend_catalog_sha256:
            raise ValueError('Unexpected frontend catalog hash')
        install(catalog,'opt/emulationstation/resources/locale/pt/emulationstation2.po',0o644)
    relative='opt/emulationstation/resources/locale/pt/emulationstation2.po'
    pt=root/relative
    if pt.is_file() and not pt.is_symlink():
        fix_count=runpy.run_path(str(repo/'board/ga36/runtime/normalize-catalog.py'))['game_count']
        original=pt.read_text(encoding='utf-8')
        corrected=fix_count(original)
        if original!=corrected:
            pt.write_text(corrected,encoding='utf-8')
            changes[relative]={'sha256':digest(pt),'mode':oct(stat.S_IMODE(pt.stat().st_mode))}
    install(repo/'board/ga36/audio/overlay/usr/local/bin/ga36-volume-keys',
            'usr/local/bin/ga36-volume-keys',0o755)
    install(repo/'board/ga36/audio/overlay/etc/systemd/system/ga36-volume-keys.service',
            'etc/systemd/system/ga36-volume-keys.service',0o644)
    subprocess.run(['systemctl','--root='+str(root),'enable','ga36-volume-keys.service'],check=True)
    mesa_links={}
    if any([args.mesa_root,args.mesa_manifest,args.mesa_manifest_sha256]):
        if not all([args.mesa_root,args.mesa_manifest,args.mesa_manifest_sha256]):
            raise ValueError('Mesa root, manifest and hash must be supplied together')
        mesa=Path(args.mesa_root).resolve(strict=True)
        manifest_file=regular(args.mesa_manifest)
        if digest(manifest_file)!=args.mesa_manifest_sha256: raise ValueError('Unexpected Mesa manifest hash')
        manifest=json.loads(manifest_file.read_text())
        for name,entry in manifest.items():
            relative=Path(name)
            if relative.is_absolute() or '..' in relative.parts: raise ValueError('Invalid Mesa path')
            source=mesa/relative
            if not source.resolve(strict=True).is_relative_to(mesa): raise ValueError('Mesa path escapes prefix')
            if 'link' in entry:
                if not source.is_symlink() or str(source.readlink())!=entry['link']: raise ValueError('Mesa link mismatch')
                link=Path(entry['link'])
                if link.is_absolute(): raise ValueError('Absolute Mesa link')
            elif not source.is_file() or source.is_symlink() or digest(source)!=entry['sha256']:
                raise ValueError('Mesa file hash mismatch: '+name)
        target=root/'opt/ga36-mesa'
        if target.exists() or target.is_symlink(): raise ValueError('Mesa destination already exists')
        target.mkdir()
        for name,entry in manifest.items():
            relative='opt/ga36-mesa/'+name
            if 'link' not in entry:
                install(mesa/name,relative,0o644)
        for name,entry in manifest.items():
            if 'link' in entry:
                dest=target/name;dest.parent.mkdir(parents=True,exist_ok=True)
                dest.symlink_to(entry['link']);mesa_links['opt/ga36-mesa/'+name]=entry['link']
        install(repo/'board/ga36/graphics/mesa.conf','etc/systemd/system/emulationstation.service.d/mesa.conf',0o644)
    subprocess.run(['systemctl','--root='+str(root),'enable','ga36-display-brightness.service','ga36-screen-test.service'],check=True)
    marker=root/'etc/darkos-ga36/visual-test-enabled'
    if args.visual_test:
        marker.parent.mkdir(parents=True,exist_ok=True)
        marker.write_text('Controlled framebuffer test: 90 seconds at each boot.\n')
    elif marker.exists():
        marker.unlink()
    # This ES fork reads/writes /etc; preserve the writable player-owned mapping.
    input_link = root/'etc/emulationstation/es_input.cfg'
    input_target = '/home/player/.emulationstation/es_input.cfg'
    if input_link.is_symlink():
        if str(input_link.readlink()) != input_target:
            raise ValueError('Unexpected input mapping link')
    elif input_link.exists():
        raise ValueError('Refusing to replace an existing input mapping')
    else:
        input_link.symlink_to(input_target)
    if not (root/input_target.lstrip('/')).is_file():
        raise ValueError('Player input mapping missing')
    # Enabling an offline root changes symlinks only; no services are started.
    for link in ['usr/lib/arm-linux-gnueabihf/libparted.so.2','usr/lib/arm-linux-gnueabihf/libparted-fs-resize.so.0']:
        if not (root/link).exists(): raise ValueError('Missing ARM resizer dependency: '+link)
    provenance={'base_export_sha256':BASE_SHA256,'repo_revision':args.repo_revision,
                'method':'offline overlay on verified private ARM export; no Docker rebuild',
                'arm_resizer_sha256':expected,'screen_test_sha256':screen_hash,
                'input_mapping_link':input_target,'visual_test_enabled':args.visual_test,'player_home_owner':[uid,gid],
                'emulationstation_sha256':args.emulationstation_sha256,
                'frontend_catalog_sha256':args.frontend_catalog_sha256,
                'mesa_manifest_sha256':args.mesa_manifest_sha256,'mesa_links':mesa_links,'changed_files':changes}
    (root/'usr/share/darkos-ga36/bootfix-build.json').write_text(json.dumps(provenance,indent=2)+'\n')
    target=work/'rootfs-armhf.tar'
    subprocess.run(['tar','--numeric-owner','-cf',str(target),'-C',str(root),'.'],check=True)
    target.chmod(0o600)
    provenance['corrected_export_sha256']=digest(target)
    (work/'build-provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
    print(json.dumps({'rootfs':str(target),'sha256':provenance['corrected_export_sha256'],
                      'changed_file_count':len(changes)},indent=2),flush=True)

if __name__=='__main__': main()
