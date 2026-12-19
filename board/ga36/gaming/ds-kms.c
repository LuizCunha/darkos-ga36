// Track only the built-in panel while DraStic is presenting. Leave restore calls intact.
#define _GNU_SOURCE
#include <xf86drm.h>
#include <xf86drmMode.h>
#include <dlfcn.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <errno.h>

static int original(const drmModeModeInfo *m){
    return m->clock==30000 && m->hdisplay==640 && m->hsync_start==920 &&
        m->hsync_end==960 && m->htotal==1040 && m->vdisplay==480 &&
        m->vsync_start==506 && m->vsync_end==512 && m->vtotal==518;
}
static drmModeModeInfo fast_mode(drmModeModeInfo mode){
    mode.hsync_start-=84;
    mode.hsync_end-=84;
    mode.htotal-=84;
    mode.vrefresh=60;
    mode.type=DRM_MODE_TYPE_USERDEF;
    return mode;
}
static uint32_t output,controller;
static unsigned attempts;
static uint64_t next,old_seq,old_ns;
static __typeof__(&drmModeSetCrtc) set_mode;
static int enabled(void){
    const char *p=getenv("GA36_PANEL");
    return p && !strcmp(p,"60");
}
int drmModeSetCrtc(int fd,uint32_t crtc,uint32_t fb,uint32_t x,uint32_t y,
                   uint32_t *ids,int n,drmModeModeInfoPtr m){
    if(!set_mode)set_mode=dlsym(RTLD_NEXT,"drmModeSetCrtc");
    if(!set_mode){errno=ENOSYS;return -1;}
    if(m && ids && n==1 && fb && !x && !y && original(m)){
        if(!controller){
            controller=crtc;
            output=*ids;
            if(enabled()){
                drmModeModeInfo fast=fast_mode(*m);
                int rc=set_mode(fd,crtc,fb,x,y,ids,n,&fast);
                fprintf(stderr,"GA36 KMS initial rc=%d\n",rc);
                if(!rc)return 0;
            }
        }
        next=old_ns=0;
    }
    return set_mode(fd,crtc,fb,x,y,ids,n,m);
}
static void monitor(int fd,uint32_t crtc){
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC,&t);
    uint64_t now=t.tv_sec*1000ULL+t.tv_nsec/1000000;
    if(now<next)return;
    next=now+5000;
    drmModeCrtcPtr c=drmModeGetCrtc(fd,crtc);
    if(!c || !c->mode_valid){
        if(c)drmModeFreeCrtc(c);
        fprintf(stderr,"GA36 KMS read failed\n");
        return;
    }
    uint64_t seq=0,ns=0;
    int rc=drmCrtcGetSequence(fd,crtc,&seq,&ns);
    double hz=(!rc && old_ns && ns>old_ns && seq>=old_seq)?
        (seq-old_seq)*1e9/(ns-old_ns):0;
    old_ns=rc?0:ns;
    old_seq=seq;
    fprintf(stderr,"GA36 KMS t=%llu clock=%u totals=%ux%u sequence_rc=%d hz=%.3f\n",
        (unsigned long long)now,c->mode.clock,c->mode.htotal,c->mode.vtotal,rc,hz);
    // At flip submission the current buffer is still owned by SDL.
    if(enabled() && original(&c->mode) && c->buffer_id && !c->x && !c->y && attempts<3){
        drmModeModeInfo fast=fast_mode(c->mode);
        int result=set_mode(fd,crtc,c->buffer_id,0,0,&output,1,&fast);
        fprintf(stderr,"GA36 KMS retry=%u rc=%d\n",++attempts,result);
        old_ns=0;
        next=now+1000;
    }
    drmModeFreeCrtc(c);
}
int drmModePageFlip(int fd,uint32_t crtc,uint32_t fb,uint32_t flags,void *data){
    static __typeof__(&drmModePageFlip) flip;
    if(!flip)flip=dlsym(RTLD_NEXT,"drmModePageFlip");
    if(!flip){errno=ENOSYS;return -1;}
    int saved=errno;
    if(controller && crtc==controller)monitor(fd,crtc);
    errno=saved;
    return flip(fd,crtc,fb,flags,data);
}
