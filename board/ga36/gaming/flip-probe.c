#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <pthread.h>

/* Count accepted KMS requests, not completed scanouts. No per-frame I/O. */
typedef int (*flip_fn)(int,uint32_t,uint32_t,uint32_t,void *);
static flip_fn next_flip;
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
static uint64_t last, first, intervals[101], accepted, failed;
static FILE *out;
__attribute__((constructor)) static void setup(void) {
    next_flip=(flip_fn)dlsym(RTLD_NEXT,"drmModePageFlip");
    const char *path=getenv("GA36_FLIP_REPORT");
    if(path && next_flip) out=fopen(path,"wex");
    unsetenv("GA36_FLIP_REPORT");
    unsetenv("LD_PRELOAD");
}
int drmModePageFlip(int fd,uint32_t crtc,uint32_t fb,uint32_t flags,void *data) {
    if(!next_flip){errno=ENOSYS;return -1;}
    int result=next_flip(fd,crtc,fb,flags,data), saved=errno;
    if(out){
        pthread_mutex_lock(&lock);
        struct timespec ts;
        if(result) failed++;
        else if(!clock_gettime(CLOCK_MONOTONIC,&ts)){
            uint64_t now=(uint64_t)ts.tv_sec*1000000000+ts.tv_nsec;
            if(accepted++){
                uint64_t ms=(now-last+500000)/1000000;
                intervals[ms>100?100:ms]++;
            }else first=now;
            last=now;
        }
        pthread_mutex_unlock(&lock);
    }
    errno=saved;
    return result;
}
__attribute__((destructor)) static void finish(void){
    if(!out)return;
    fprintf(out,"{\"accepted\":%llu,\"failed\":%llu,\"span_ns\":%llu,\"intervals_ms_100plus\":[",
        (unsigned long long)accepted,(unsigned long long)failed,(unsigned long long)(last-first));
    for(int i=0;i<=100;i++)fprintf(out,"%s%llu",i?",":"",(unsigned long long)intervals[i]);
    fputs("]}\n",out);
    fclose(out);
}
