// SDL2 joystick event prefix. Keep the rest of the SDL event opaque.
#define _GNU_SOURCE
#include <stdint.h>
#include <dlfcn.h>
#include <stdio.h>
#include <time.h>
#include <stdlib.h>
struct button { uint32_t type,time; int32_t device; uint8_t index,state; };

static uint64_t ms(void){
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC,&t);
    return (uint64_t)t.tv_sec*1000+t.tv_nsec/1000000;
}
#include "drastic-video.h"
extern int toggle_gain(void);
extern void audio_report(void);
static int gain_key;
extern int toggle_latency(void);
static void gain_press(int held){
    static uint64_t down;
    static int changed;
    uint64_t now=ms();
    if(held && !gain_key){down=now;changed=0;}
    if(held && !changed && now-down>=1000){
        fast_audio=toggle_latency();
        changed=1;
        notice=latency_until=now+1800;
    }
    if(!held && gain_key && !changed){
        low_gain=toggle_gain();
        latency_until=0;
        notice=gain_until=now+1800;
    }
    gain_key=held;
}
void SDL_RenderPresent(void *renderer){
    static void (*present)(void*);
    if(!present) present=dlsym(RTLD_NEXT,"SDL_RenderPresent");

    if(last_mode>=0 && ms()<notice)badge(renderer);
    present(renderer);
    uint64_t now=ms();
    if(last_mode>=0){
        static uint64_t next_report;
        if(now>=next_report){audio_report();next_report=now+30000;}
        ++window_frames;
        if(now-window_start>=10000)report_window(now);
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
static int profile_key;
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
    int fn=bits[BTN_MODE/8] & (1<<(BTN_MODE%8));
    profile_key=fn && (bits[BTN_TR/8] & (1<<(BTN_TR%8)));
    select_profile(profile_key);
    gain_press(fn && (bits[BTN_TL/8] & (1<<(BTN_TL%8))));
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
    uint64_t elapsed=ms()-start;
    gain_press((elapsed>=1500 && elapsed<1800) || (elapsed>=2300 && elapsed<3600));
    select_profile((elapsed>=900 && elapsed<1200) || (elapsed>=1900 && elapsed<2200) || (elapsed>=3100 && elapsed<3300) || (elapsed>=3700 && elapsed<3900));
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
        audio_report();
        if(last_mode>=0)report_window(ms());
        fprintf(stderr,"GA36 DraStic FN+Start direct\n");
        return 1;
    }
    if(ok){
        struct button *button=event;
        if(button->type==0x603 && ((button->index==5 && profile_key)||(button->index==4 && gain_key)))button->type=0;
        if(button->type==0x603 && (button->index==6 || button->index==12))
            fprintf(stderr,"GA36 button=%u t=%llu\n",button->index,(unsigned long long)ms());
        combo(event);
    }
    return ok;
}
