#define _GNU_SOURCE
#include <xf86drm.h>
#include <xf86drmMode.h>
#include <dlfcn.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
#include <unistd.h>
#include <time.h>
#include <inttypes.h>

/* One built-in display. A request and a kernel completion are distinct. */
typedef struct {
    uint64_t count, first, last, bins[101], invalid;
} Timing;
typedef struct {
    Timing requests, completions;
#ifdef GA36_SNES
    Timing frames, egl, trial;
    uint64_t waits, ready, wait_ns, trial_steps, trial_gaps;
    int mode;
    uint64_t duplicates, egl_failed, swap_ns, slow, pending;
#endif
    uint64_t failed, sequence_steps, gaps;
    unsigned sequence;
} Stats;
static Stats stats;
static __typeof__(&drmModePageFlip) real_flip;
static __typeof__(&drmHandleEvent) real_event;
static _Thread_local drmEventContext *original;
static pthread_mutex_t mu=PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t wake=PTHREAD_COND_INITIALIZER;
static pthread_t worker;
static int started, stop;
static char *path;
static int active;

static void record(Timing *t,uint64_t ns){
    if (!t->count) t->first=ns;
    else if(ns>=t->last){
        uint64_t ms=(ns-t->last+500000)/1000000;
        t->bins[ms>100?100:ms]++;
    }else t->invalid++;
    t->last=ns;
    t->count++;
}
#ifdef GA36_SNES
#include "snes-egl.inc"
#endif
static void completed(unsigned seq,unsigned s,unsigned us){
    int saved=errno;
    pthread_mutex_lock(&mu);
    if(stats.completions.count){
        unsigned delta=seq-stats.sequence;
        if(delta && delta<10000){
            stats.sequence_steps+=delta;
            if(delta>1) stats.gaps++;
        }
    }
    stats.sequence=seq;
    record(&stats.completions,(uint64_t)s*1000000000+(uint64_t)us*1000);
    pthread_mutex_unlock(&mu);
    errno=saved;
}
static void cb(int fd,unsigned seq,unsigned s,unsigned us,void *data){
    completed(seq,s,us);
    original->page_flip_handler(fd,seq,s,us,data);
}
static void cb2(int fd,unsigned seq,unsigned s,unsigned us,unsigned crtc,void *data){
    completed(seq,s,us);
    original->page_flip_handler2(fd,seq,s,us,crtc,data);
}
int drmHandleEvent(int fd,drmEventContext *ctx){
    if(!real_event){errno=ENOSYS;return -1;}
    if(!active || !ctx || ctx->version<2 || ctx->version>4)return real_event(fd,ctx);
    drmEventContext copy={0}, *prior=original;
    copy.version=ctx->version;
    copy.vblank_handler=ctx->vblank_handler;
    if(ctx->page_flip_handler)copy.page_flip_handler=cb;
    if(ctx->version>=3 && ctx->page_flip_handler2)copy.page_flip_handler2=cb2;
    if(ctx->version>=4)copy.sequence_handler=ctx->sequence_handler;
    original=ctx;
    int rc=real_event(fd,&copy);
    original=prior;
    return rc;
}
int drmModePageFlip(int fd,uint32_t crtc,uint32_t fb,uint32_t flags,void *data){
    if(!real_flip){errno=ENOSYS;return -1;}
#ifdef GA36_SNES
    preview_end(fd,crtc);
    display_fd=fd;
#endif
    int rc=real_flip(fd,crtc,fb,flags,data), saved=errno;
    if(active){
        struct timespec t;
        pthread_mutex_lock(&mu);
        if(rc)stats.failed++;
        else if(!clock_gettime(CLOCK_MONOTONIC,&t))
            record(&stats.requests,(uint64_t)t.tv_sec*1000000000+t.tv_nsec);
        pthread_mutex_unlock(&mu);
    }
    errno=saved;
    return rc;
}
static void timing(FILE *f,const Timing *t){
    fprintf(f,"{\"count\":%"PRIu64",\"span_ns\":%"PRIu64",\"invalid\":%"PRIu64",\"intervals_ms_100plus\":[",
        t->count,t->last>=t->first?t->last-t->first:0,t->invalid);
    for(int i=0;i<=100;i++)fprintf(f,"%s%"PRIu64,i?",":"",t->bins[i]);
    fputs("]}",f);
}
static void save(const Stats *s,int final){
    char *tmp;
    if(asprintf(&tmp,"%s.tmp",path)<0)return;
    FILE *f=fopen(tmp,"we");
    if(f){
        fprintf(f,"{\"schema\":2,\"final\":%s,\"failed\":%"PRIu64",\"sequence_steps\":%"PRIu64",\"sequence_gaps\":%"PRIu64",\"requests\":",
                final?"true":"false",s->failed,s->sequence_steps,s->gaps);
        timing(f,&s->requests);
        fputs(",\"completions\":",f);
        timing(f,&s->completions);
#ifdef GA36_SNES
        fputs(",\"frames\":",f);
        timing(f,&s->frames);
        fputs(",\"egl\":",f);
        timing(f,&s->egl);
        fprintf(f,",\"mode\":%d,\"waits\":%llu,\"ready\":%llu,\"wait_ns\":%llu,\"trial_steps\":%llu,\"trial_gaps\":%llu,\"trial\":",
                s->mode,s->waits,s->ready,s->wait_ns,s->trial_steps,s->trial_gaps);
        timing(f,&s->trial);
        fprintf(f,",\"duplicates\":%llu,\"egl_failed\":%llu,\"swap_ns\":%llu,\"swap_ge16ms\":%llu,\"pending_at_swap_end\":%llu",
                s->duplicates,s->egl_failed,s->swap_ns,s->slow,s->pending);
#endif
        fputs("}\n",f);
        int ok=!ferror(f) && fflush(f)==0 && fsync(fileno(f))==0;
        if(!fclose(f) && ok)rename(tmp,path);
    }
    free(tmp);
}
static void *periodic(void *unused){
    (void)unused;
    pthread_mutex_lock(&mu);
    while(!stop){
        struct timespec t;
        clock_gettime(CLOCK_REALTIME,&t);
        t.tv_sec+=5;
        pthread_cond_timedwait(&wake,&mu,&t);
        if(stop)break;
        Stats copy=stats;
        pthread_mutex_unlock(&mu);
        save(&copy,0);
        pthread_mutex_lock(&mu);
    }
    pthread_mutex_unlock(&mu);
    return NULL;
}
__attribute__((constructor)) static void setup(void){
    real_flip=dlsym(RTLD_NEXT,"drmModePageFlip");
    real_event=dlsym(RTLD_NEXT,"drmHandleEvent");
    const char *p=getenv("GA36_FLIP_REPORT");
    if(p && real_flip && real_event)path=strdup(p);
    active=path!=NULL;
#ifdef GA36_SNES
    const char *mode=getenv("GA36_PANEL");
    if(mode && !strcmp(mode,"60") && real_flip && real_event)active=1;
#endif
    unsetenv("GA36_FLIP_REPORT");
    unsetenv("LD_PRELOAD");
    if(path)started=!pthread_create(&worker,NULL,periodic,NULL);
}
__attribute__((destructor)) static void finish(void){
    if(!path)return;
    pthread_mutex_lock(&mu);
    stop=1;
    pthread_cond_signal(&wake);
    Stats copy=stats;
    pthread_mutex_unlock(&mu);
    if(started)pthread_join(worker,NULL);
    save(&copy,1);
}
