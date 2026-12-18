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
#include <fcntl.h>
#include <unistd.h>
#include <string.h>
#include <sys/ioctl.h>
#include <linux/input.h>
static int chord(int fn,int start){
    static int held;
    int hit=fn && start && !held;
    held=fn && start;
    return hit;
}
#ifndef GA36_PROBE
// Query only the built-in pad. Never grab input or consume queued events.
static int pad_exit(void){
    static int fd=-1;
    static uint64_t next;
    uint64_t now=ms();
    if(now<next) return 0;
    next=now+15;
    if(fd<0){
        char path[64],name[128];
        for(int i=0;i<32;i++){
            snprintf(path,sizeof(path),"/dev/input/event%d",i);
            int f=open(path,O_RDONLY|O_NONBLOCK|O_CLOEXEC);
            if(f<0) continue;
            if(ioctl(f,EVIOCGNAME(sizeof(name)),name)>0 && !strcmp(name,"GA36-MB Gamepad")){
                fd=f;
                break;
            }
            close(f);
        }
        if(fd<0){next=now+2000;return 0;}
        fprintf(stderr,"GA36 pad ready\n");
    }
    unsigned char bits[(KEY_MAX+8)/8]={0};
    if(ioctl(fd,EVIOCGKEY(sizeof(bits)),bits)<0){
        close(fd);fd=-1;return 0;
    }
    return chord(bits[BTN_MODE/8] & (1<<(BTN_MODE%8)),bits[BTN_START/8] & (1<<(BTN_START%8)));
}
#endif
int SDL_PollEvent(void *event){
    static int (*poll_event)(void*);
    if(!poll_event) poll_event=dlsym(RTLD_NEXT,"SDL_PollEvent");
    int ok=poll_event(event);
    if(!event) return ok;
#ifdef GA36_PROBE
    static uint64_t start;
    if(!start) start=ms();
    static unsigned step;
    if(step<6 && ms()-start>500*(step+1)){
        struct button key={step%2?0x604:0x603,0,0,step/2==1?12:6,step%2?0:1};
        *(struct button*)event=key;
        step++;
        return 1;
    }
    int request=chord(ms()-start>4200,ms()-start>4500);
#else
    int request=pad_exit();
#endif
    if(request){
        *(struct button*)event=(struct button){.type=0x100};
        fprintf(stderr,"GA36 DraStic FN+Start direct\n");
        return 1;
    }
    if(ok) combo(event);
    return ok;
}
