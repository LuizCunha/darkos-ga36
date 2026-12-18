// SDL2 joystick event prefix. Keep the rest of the SDL event opaque.
#define _GNU_SOURCE
#include <stdint.h>
#include <dlfcn.h>
#include <stdio.h>
#include <time.h>
#include <stdlib.h>
struct button { uint32_t type,time; int32_t device; uint8_t index,state; };
static unsigned frames;
static uint64_t ms(void){
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC,&t);
    return (uint64_t)t.tv_sec*1000+t.tv_nsec/1000000;
}
void SDL_RenderPresent(void *renderer){
    static void (*present)(void*);
    static uint64_t last;
    if(!present) present=dlsym(RTLD_NEXT,"SDL_RenderPresent");
    present(renderer);
    uint64_t now=ms();
    if(!last) last=now;
    ++frames;
    if(now-last>=2000){
        fprintf(stderr,"GA36 DraStic presents=%u span_ms=%llu\n",frames,(unsigned long long)(now-last));
        last=now;
        frames=0;
    }
}
static int combo(struct button *ev){
    static int fn=-1;
    if(ev->type==0x604 && ev->index==10) fn=-1;
    if(ev->type==0x603 && ev->index==10) fn=ev->device;
    if(ev->type==0x603 && ev->index==9 && ev->device==fn && fn>=0){
        ev->type=0x100; // SDL_QUIT
        fn=-1;
        fprintf(stderr,"GA36 DraStic FN+Start\n");
        return 1;
    }
    return 0;
}
int SDL_PollEvent(void *event){
    static int (*poll_event)(void*);
    if(!poll_event) poll_event=dlsym(RTLD_NEXT,"SDL_PollEvent");
    int ok=poll_event(event);
    if(!event) return ok;
#ifdef GA36_PROBE
    static uint64_t start;
    if(!start) start=ms();
    static int sent;
    if(!sent && ms()-start>4500){
        sent=1;
        struct button key={0x603,0,0,10,1};
        combo(&key);
        key.index=9;
        combo(&key);
        *(struct button*)event=key;
        return 1;
    }
#endif
    if(ok) combo(event);
    return ok;
}
