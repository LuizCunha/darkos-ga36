set -eu
b=/home/lcunha/ga36-build/analog60-20261212
root=/home/lcunha/ga36-build/sync-image-20261212/image-debian-k76eoi5j/root
cd "$(mktemp -d -p "$b")"
trap 'rm -f -- mock.c mock.so test.c test final.json; rmdir "$PWD"' EXIT
inc="$b/../cadence-20261212/headers/usr/include"
cat > mock.c <<'EOF'
unsigned eglSwapBuffers(void*d,void*s){return d!=0;}
#include <xf86drm.h>
#include <errno.h>
#include <xf86drmMode.h>
#include <assert.h>
#include <stdlib.h>
static drmModeCrtc c={.buffer_id=7};
drmModeCrtcPtr drmModeGetCrtc(int fd,unsigned id){return &c;}
void drmModeFreeCrtc(drmModeCrtcPtr ptr){assert(ptr==&c);}
int restored;
int drmModeSetCrtc(int fd,unsigned id,unsigned fb,unsigned x,unsigned y,unsigned *ids,int n,drmModeModeInfoPtr m){
 assert(m->clock==30000 && m->vtotal==518 && m->hdisplay==640);
 if(m->htotal==956){assert(m->hsync_start==836 && m->hsync_end==876);return getenv("REJECT")?-1:0;}
 assert(m->htotal==1040);restored++;return 0;
}
int drmModePageFlip(int fd,unsigned c,unsigned f,unsigned flags,void *data){if(fd<0){errno=EBUSY;return -1;}return 0;}
int drmHandleEvent(int fd,drmEventContext *c){
 if(c->version==2)c->page_flip_handler(fd,10,1,1000,(void*)1);
 if(c->version==3)c->page_flip_handler2(fd,11,1,19000,42,(void*)1);
 if(c->version==4)c->page_flip_handler2(fd,13,1,55000,42,(void*)1);
 return 7;
}
EOF
cat > test.c <<'EOF'
#include <xf86drm.h>
#include <xf86drmMode.h>
#include <assert.h>
#include <unistd.h>
#include <errno.h>
extern unsigned eglSwapBuffers(void*,void*);
static int calls;
void cb(int fd,unsigned seq,unsigned s,unsigned us,void *data){assert(data==(void*)1 && fd==9);calls++;}
void cb2(int fd,unsigned seq,unsigned s,unsigned us,unsigned id,void *data){assert(id==42);cb(fd,seq,s,us,data);}
int main(int argc,char **argv){
 assert(eglSwapBuffers((void*)1,0));assert(!eglSwapBuffers(0,0));
 unsigned id=2;
 drmModeModeInfo m={.clock=30000,.hdisplay=640,.hsync_start=920,.hsync_end=960,.htotal=1040,.vdisplay=480,.vsync_start=506,.vsync_end=512,.vtotal=518};
 int pair[2];assert(!pipe(pair));assert(!drmModeSetCrtc(pair[0],2,7,0,0,&id,1,&m));assert(m.htotal==1040);
 drmEventContext ctx={.page_flip_handler=cb,.page_flip_handler2=cb2};
 for(int i=2;i<=4;i++){ctx.version=i;assert(!drmModePageFlip(pair[0],2,3,0,0));if(i==2){
 assert(eglSwapBuffers((void*)1,0));
 extern int restored;assert(!restored);sleep(31);
}
if(i==3){extern int restored;assert(!restored);sleep(29);}
if(i==4){extern int restored;assert(restored==1);}
 assert(drmHandleEvent(9,&ctx)==7);}
 assert(calls==3 && ctx.page_flip_handler==cb && ctx.page_flip_handler2==cb2);
 assert(drmModePageFlip(-1,2,3,0,0)==-1 && errno==EBUSY);
 if(argc>1){sleep(7);_exit(0);}
}
EOF
arm-linux-gnueabihf-gcc -I"$inc" -I"$inc/libdrm" -shared -fPIC mock.c -o mock.so
arm-linux-gnueabihf-gcc -I"$inc" -I"$inc/libdrm" test.c ./mock.so -o test
g='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36/board/ga36/gaming'
qemu-arm-static -L "$root" -E GA36_PANEL=preview -E LD_PRELOAD="$b/ga36-snes.so" -E GA36_FLIP_REPORT="$PWD/final.json" ./test
python3 - <<'PY'
import json
d=json.load(open('final.json'))
assert d['mode']==2 and d['trial']['count']==2 and d['waits']==1 and d['ready']==0 and d['wait_ns']>=9000000
print('PASS 60s preview, restore, wait ns',d['wait_ns'])
PY
cp final.json "$b/duration.json"
