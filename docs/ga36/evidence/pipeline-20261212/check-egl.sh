set -eu
b=/home/lcunha/ga36-build/pipeline-20261212
root=/home/lcunha/ga36-build/sync-image-20261212/image-debian-k76eoi5j/root
cd "$(mktemp -d -p "$b")"
trap 'rm -f -- mock.c mock.so test.c test final.json partial.json; rmdir "$PWD"' EXIT
inc="$b/../cadence-20261212/headers/usr/include"
cat > mock.c <<'EOF'
unsigned eglSwapBuffers(void*d,void*s){return d!=0;}
#include <xf86drm.h>
#include <errno.h>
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
 drmEventContext ctx={.page_flip_handler=cb,.page_flip_handler2=cb2};
 for(int i=2;i<=4;i++){ctx.version=i;assert(!drmModePageFlip(1,2,3,0,0));assert(drmHandleEvent(9,&ctx)==7);}
 assert(calls==3 && ctx.page_flip_handler==cb && ctx.page_flip_handler2==cb2);
 assert(drmModePageFlip(-1,2,3,0,0)==-1 && errno==EBUSY);
 if(argc>1){sleep(7);_exit(0);}
}
EOF
arm-linux-gnueabihf-gcc -I"$inc" -I"$inc/libdrm" -shared -fPIC mock.c -o mock.so
arm-linux-gnueabihf-gcc -I"$inc" -I"$inc/libdrm" test.c ./mock.so -o test
for name in final partial; do
 arg=''
 if [ "$name" = partial ]; then arg=interrupt; fi
 qemu-arm-static -L "$root" -E LD_PRELOAD="$b/ga36-snes.so" -E GA36_FLIP_REPORT="$PWD/$name.json" ./test $arg
done
python3 - <<'PY'
import json
for n in ['final','partial']:
 d=json.load(open(n+'.json'))
 assert d['final']==(n=='final') and d['failed']==1 and d['requests']['count']==3
 assert d['egl']['count']==2 and d['egl_failed']==1
 c=d['completions'];h=c['intervals_ms_100plus']
 assert c['count']==3 and c['span_ns']==54000000 and h[18]==h[36]==1
 assert d['sequence_steps']==3 and d['sequence_gaps']==1
 print('PASS ARM DRM versions 2,3,4: callbacks and EBUSY preserved; 18/36 ms and one sequence gap;',n)
PY
cp final.json partial.json "$b/"
