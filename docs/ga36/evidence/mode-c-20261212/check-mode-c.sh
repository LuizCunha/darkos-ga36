set -eu
r='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36'
g="$r/board/ga36/gaming"
b=/home/lcunha/ga36-build/mode-c-20261212
root=/home/lcunha/ga36-build/sync-image-20261212/image-debian-k76eoi5j/root
mkdir -p "$b"
cd "$b"
arm-linux-gnueabihf-gcc -shared -O2 -fPIC -Wall -Werror "$g/flip-probe.c" -o ga36-flip.so -ldl -pthread
cat > fake.c <<'EOF'
#include <errno.h>
int drmModePageFlip(int fd,unsigned c,unsigned f,unsigned flags,void *d){if(fd<0){errno=EBUSY;return -1;}return 0;}
EOF
cat > test.c <<'EOF'
#include <errno.h>
#include <unistd.h>
#include <assert.h>
extern int drmModePageFlip(int,unsigned,unsigned,unsigned,void *);
int main(void){for(int i=0;i<6;i++){assert(!drmModePageFlip(1,2,3,0,0));usleep(18000);}
assert(drmModePageFlip(-1,2,3,0,0)==-1 && errno==EBUSY);}
EOF
arm-linux-gnueabihf-gcc -fPIC -shared fake.c -o mock.so
arm-linux-gnueabihf-gcc test.c ./mock.so -o test
log=$(mktemp -d)
qemu-arm-static -L "$root" -E LD_PRELOAD="$b/ga36-flip.so" -E GA36_FLIP_REPORT="$log/flips.json" ./test
python3 - "$log/flips.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
assert d['accepted']==6 and d['failed']==1 and sum(d['intervals_ms_100plus'])==5 and d['span_ns']>=90000000,d
print('PASS ARM: six accepted flips, one EBUSY, five intervals, errno preserved')
PY
python3 - "$g" "$log" <<'PY'
from pathlib import Path
import sys,subprocess
o=Path(sys.argv[1])/'overlay';d=Path(sys.argv[2])
(d/'overlay').symlink_to(o)
o=d/'overlay'
for f in ['ga36-measure-run']:
 compile((o/'usr/local/bin'/f).read_text(),f,'exec')
script=(o/'usr/local/bin/ga36-run-core').read_text().replace('/roms/',str(d)+'/').replace('/etc/retroarch/',str(o/'etc/retroarch')+'/').replace('/usr/bin/retroarch','echo').replace('[ -f "$core" ]','true')
rom=d/'game with spaces';rom.touch()
for mode in ['B','A','C','A']:
 if mode=='A':
  (d/'TESTE-SINCRONIA.txt').touch()
  (d/'MODO-C.txt').unlink(missing_ok=True)
 if mode=='C':(d/'MODO-C.txt').touch()
 for core in ['mgba','snes9x2005','gambatte']:
  args=subprocess.check_output(['sh','-c',script,'launch',core,str(rom)],text=True)
  assert str(rom) in args
  if core=='gambatte' or (mode=='B' and core=='snes9x2005'):assert '--appendconfig' not in args;continue
  cfg=Path(args.split('--appendconfig ')[1].split(' -L')[0]).read_text()
  assert ('video_threaded = "true"' in cfg)==(mode=='C')
  assert ('audio_sync = "true"' in cfg and 'video_vsync = "false"' in cfg)==(mode!='B')
  assert ('libretro_log_level = "2"' in cfg)==(core=='mgba')
print('PASS: B/A/C/A launcher, SNES, mGBA filter, unaffected Gambatte')
PY
