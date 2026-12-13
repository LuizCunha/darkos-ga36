from pathlib import Path
import shutil,subprocess as sp
w=Path(__file__).parent
r=Path('/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36')
g=r/'board/ga36/gaming'
base=Path('/home/lcunha/ga36-build')
b=base/'beta08-20261213'
b.mkdir(exist_ok=True)
p=g/'flip-probe.c'
inc=base/'cadence-20261212/headers/usr/include'
cc=['arm-linux-gnueabihf-gcc','-O2','-Wall','-Werror','-fPIC','-shared']
sp.run(cc+['-DGA36_SNES','-I'+str(inc),'-I'+str(inc/'libdrm'),p,'-o',b/'ga36-snes.so','-ldl','-pthread'],check=True)
core=base/'sync-image-20261212/image-debian-k76eoi5j/root/usr/local/lib/libretro/snes9x2005_libretro.so'
sp.run(cc+[g/'snes-video.c','-o',b/core.name,'-Wl,--no-as-needed','-L'+str(core.parent),'-l:'+core.name,'-Wl,-rpath,/usr/local/lib/libretro','-ldl'],check=True)

sp.run(cc+['-I'+str(inc),'-I'+str(inc/'libdrm'),p,'-o',b/'ga36-flip.so','-ldl','-pthread'],check=True)
