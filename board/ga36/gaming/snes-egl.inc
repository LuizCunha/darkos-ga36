/* Only compiled for the SNES diagnostic library. */
static unsigned (*swap)(void *,void *);
static uint64_t now_ns(void){
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC,&t);
    return (uint64_t)t.tv_sec*1000000000+t.tv_nsec;
}
#include "snes-kms.inc"
void ga36_frame(int duplicate){
    if(!path)return;
    pthread_mutex_lock(&mu);
    record(&stats.frames,now_ns());
    stats.duplicates+=duplicate;
    pthread_mutex_unlock(&mu);
}
unsigned eglSwapBuffers(void *display,void *surface){
    if(!swap)swap=dlsym(RTLD_NEXT,"eglSwapBuffers");
    if(!swap)return 0;
    if(!active)return swap(display,surface);
    uint64_t start=now_ns();
    unsigned ok=swap(display,surface);
    int saved=errno;
    uint64_t end=now_ns();
    pthread_mutex_lock(&mu);
    record(&stats.egl,end);
    stats.egl_failed+=!ok;
    stats.swap_ns+=end-start;
    stats.slow+=end-start>=16000000;
    if(stats.requests.count>stats.completions.count)stats.pending++;
    pthread_mutex_unlock(&mu);
    pace();
    errno=saved;
    return ok;
}
