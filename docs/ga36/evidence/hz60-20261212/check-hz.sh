set -eu
b=/home/lcunha/ga36-build/hz60-20261212
root=/home/lcunha/ga36-build/sync-image-20261212/image-debian-k76eoi5j/root
cd "$(mktemp -d -p "$b")"
trap 'rm -f -- mock.c mock.so test.c test final.json partial.json short.so rejected.json persistent.json; rmdir "$PWD"' EXIT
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
 assert(!drmModeSetCrtc(1,2,7,0,0,&id,1,&m));assert(m.htotal==1040);
 drmEventContext ctx={.page_flip_handler=cb,.page_flip_handler2=cb2};
 for(int i=2;i<=4;i++){ctx.version=i;assert(!drmModePageFlip(1,2,3,0,0));if(i==2){assert(eglSwapBuffers((void*)1,0));}
 assert(drmHandleEvent(9,&ctx)==7);}
 assert(calls==3 && ctx.page_flip_handler==cb && ctx.page_flip_handler2==cb2);
 assert(drmModePageFlip(-1,2,3,0,0)==-1 && errno==EBUSY);
 if(argc>1){sleep(7);_exit(0);}
}
EOF
arm-linux-gnueabihf-gcc -I"$inc" -I"$inc/libdrm" -shared -fPIC mock.c -o mock.so
arm-linux-gnueabihf-gcc -I"$inc" -I"$inc/libdrm" test.c ./mock.so -o test
g='/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36/board/ga36/gaming'
arm-linux-gnueabihf-gcc -Wall -Werror -shared -fPIC -O2 -I"$inc" -I"$inc/libdrm" -DGA36_SNES -DPREVIEW_NS=1 "$g/flip-probe.c" -o short.so -ldl -pthread
for name in final partial rejected persistent; do
 arg=''
 if [ "$name" = partial ]; then arg=interrupt; fi
 extra='';mode=preview
 if [ "$name" = rejected ];then extra='-E REJECT=1';fi
 if [ "$name" = persistent ];then mode=60;fi
 qemu-arm-static $extra -E GA36_PANEL="$mode" -L "$root" -E LD_PRELOAD="$PWD/short.so" -E GA36_FLIP_REPORT="$PWD/$name.json" ./test $arg
done
python3 - <<'PY'
import json
for n in ['final','partial','rejected','persistent']:
 d=json.load(open(n+'.json'))
 assert d['final']==(n!='partial') and d['failed']==1 and d['requests']['count']==3
 assert d['mode']=={'final':2,'partial':2,'rejected':-1,'persistent':1}[n]
 assert d['egl']['count']==3 and d['egl_failed']==1
 c=d['completions'];h=c['intervals_ms_100plus']
 assert c['count']==3 and c['span_ns']==54000000 and h[18]==h[36]==1
 assert d['sequence_steps']==3 and d['sequence_gaps']==1
 print('PASS ARM DRM versions 2,3,4: callbacks and EBUSY preserved; 18/36 ms and one sequence gap;',n)
PY
cp final.json partial.json "$b/"
