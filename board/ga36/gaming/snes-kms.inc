/* A33 panel2 only. Never replace the mode used for restoring the console. */
#include <poll.h>
#include <stdatomic.h>
static _Atomic int display_fd=-1;
static __typeof__(&drmModeSetCrtc) set_mode;
static drmModeModeInfo baseline;
static uint32_t output, controller;
static uint64_t deadline;
static int considered;
#ifndef PREVIEW_NS
#define PREVIEW_NS 60000000000ULL
#endif
static void mark_mode(int state){
    pthread_mutex_lock(&mu);
    stats.mode=state;
    if(state==2){
        stats.trial=stats.completions;
        stats.trial_steps=stats.sequence_steps;
        stats.trial_gaps=stats.gaps;
    }
    pthread_mutex_unlock(&mu);
    fprintf(stderr,"[GA36] KMS state %d\n",state);
}
int drmModeSetCrtc(int fd,uint32_t crtc,uint32_t fb,uint32_t x,uint32_t y,
                   uint32_t *ids,int n,drmModeModeInfoPtr m){
    if(!set_mode)set_mode=dlsym(RTLD_NEXT,"drmModeSetCrtc");
    if(!set_mode){errno=ENOSYS;return -1;}
    const char *choice=getenv("GA36_PANEL");
    if(active && !considered && choice && (!strcmp(choice,"preview") || !strcmp(choice,"60")) &&
       m && ids && n==1 && fb && !x && !y){
        considered=1;
        if(m->clock==30000 && m->hdisplay==640 && m->hsync_start==920 &&
           m->hsync_end==960 && m->htotal==1040 && m->vdisplay==480 &&
           m->vsync_start==506 && m->vsync_end==512 && m->vtotal==518){
            baseline=*m;
            output=*ids;
            controller=crtc;
            drmModeModeInfo fast=*m;
            fast.hsync_start-=84;
            fast.hsync_end-=84;
            fast.htotal-=84;
            fast.vrefresh=60;
            fast.type=DRM_MODE_TYPE_USERDEF;
            if(!set_mode(fd,crtc,fb,x,y,ids,n,&fast)){
                if(!strcmp(choice,"preview"))deadline=now_ns()+PREVIEW_NS;
                mark_mode(1);
                return 0;
            }
            mark_mode(-1);
        }else mark_mode(-2);
    }
    deadline=0;
    return set_mode(fd,crtc,fb,x,y,ids,n,m);
}
/* At queue time the previous event has been consumed and its front
 * buffer is still held by RetroArch. Reapply the original timings. */
static void preview_end(int fd,uint32_t crtc){
    if(!deadline || crtc!=controller || now_ns()<deadline)return;
    deadline=0;
    drmModeCrtcPtr c=drmModeGetCrtc(fd,crtc);
    int ok=c && c->buffer_id && !set_mode(fd,crtc,c->buffer_id,0,0,&output,1,&baseline);
    if(c)drmModeFreeCrtc(c);
    mark_mode(ok?2:-3);
}
/* Wait only for a pending event. RetroArch owns event dispatch and buffers. */
static void pace(void){
    int fd=display_fd;
    if(fd<0)return;
    pthread_mutex_lock(&mu);
    int pending=stats.requests.count>stats.completions.count;
    pthread_mutex_unlock(&mu);
    if(!pending)return;
    struct pollfd p={.fd=fd,.events=POLLIN};
    if(poll(&p,1,0)!=0)return;
    uint64_t start=now_ns();
    int ready=poll(&p,1,10);
    uint64_t elapsed=now_ns()-start;
    pthread_mutex_lock(&mu);
    stats.waits++;
    stats.wait_ns+=elapsed;
    stats.ready+=ready>0 && (p.revents&POLLIN);
    pthread_mutex_unlock(&mu);
}
