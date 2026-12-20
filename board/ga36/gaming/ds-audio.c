// ALSA ARM32 ABI. Inspect playback only; never persist audio samples.
#define _GNU_SOURCE
#include <stdint.h>
#include <stdatomic.h>
#include <dlfcn.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
static int (*hw)(void*,void*),(*sw)(void*,void*),(*recover)(void*,int,int);
static int (*stream)(void*),(*format)(const void*,int*),(*channels)(const void*,unsigned*);
static int (*params)(void*,unsigned long*,unsigned long*);
static int (*threshold)(void*,void*,unsigned long);
static long (*send_frames)(void*,const void*,unsigned long);
static _Atomic(void*) playback;
static atomic_int reduced;
static atomic_uint calls,shorts,xruns,fixes,errors,peaks,slow,gaps;
static _Atomic int quick,adaptive;
static atomic_uint samples,near_empty,added,removed,failed_avail;
static atomic_int level=-1;
static _Thread_local long available=-1;
static atomic_uint boosted,preflight,replayed,max_gap,max_write,late;
static _Thread_local uint64_t last_write;
static uint64_t ticks(void);
static void maximum(atomic_uint *dest,unsigned value){
    unsigned old=atomic_load(dest);
    while(old<value && !atomic_compare_exchange_weak(dest,&old,value)){}
}
// One attempt only. Keep EPIPE visible in counters even after successful recovery.
static int rescue(void *dev,int early){
    if(!adaptive || !recover)return 0;
    int rc=recover(dev,-EPIPE,1);
    if(rc<0)return 0;
    fixes++;
    xruns++;
    if(early)preflight++;
    uint64_t now=ticks();
    fprintf(stderr,"GA36 PCM rescue t=%llu stage=%s gap_ms=%llu queue=%d mode=%s\n",
        (unsigned long long)now,early?"avail":"write",
        (unsigned long long)(last_write?now-last_write:0),level,quick?"RAPIDO":"ESTAVEL");
    return 1;
}
static long (*avail_pcm)(void*);
long snd_pcm_avail(void *dev){
    if(!avail_pcm)return -ENOSYS;
    long a=avail_pcm(dev);
    if(dev==playback){
        if(a<0 || a>8192)failed_avail++;
        if(a==-EPIPE && rescue(dev,1))a=avail_pcm(dev);
        available=a;
    }
    return a;
}
// Adjust only normal stereo game packets, leaving startup, full-buffer
// fills, unknown devices and recovery entirely to the emulator.
static unsigned packet_size(unsigned n,long free_frames,int fast){
    if(n<256 || n>1536 || free_frames<(long)n || free_frames>8192)return n;
    int diff=(fast?2048:4096)-(8192-(int)free_frames);
    // Preserve 6.5 outside the low-water region. At < 2 frames of DS
    // audio, ramp up gradually to at most 2.5 percent, never above capacity.
    int reserve=8192-(int)free_frames;
    int limit=(int)n/64;
    if(reserve<1470){
        int extra=((int)n/40-limit)*(1470-reserve)/1470;
        limit+=extra;
    }
    int change=diff/(reserve<1470?40:96);
    if(change>limit)change=limit;
    if(change< -limit)change= -limit;
    if((int)n+change>free_frames)return n;
    return (int)n+change;
}
// Linear interpolation with identical left/right phase, endpoints preserved.
static void stretch(int16_t *dst,const int16_t *src,unsigned n,unsigned count){
    uint32_t step=((n-1)<<16)/(count-1);
    for(unsigned j=0,pos=0;j<count-1;j++,pos+=step){
        unsigned i=pos>>16;
        int frac=(pos&65535)>>1;
        for(int k=0;k<2;k++){
            int a=src[2*i+k],b=src[2*i+k+2];
            dst[2*j+k]=(int16_t)(a+(((b-a)*frac)>>15));
        }
    }
    dst[2*count-2]=src[2*n-2];
    dst[2*count-1]=src[2*n-1];
}
static uint64_t ticks(void){
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC,&t);
    return 1000ULL*t.tv_sec+t.tv_nsec/1000000;
}
__attribute__((constructor)) static void bind_audio(void){
#define LOAD(v,n) v=dlsym(RTLD_NEXT,"snd_pcm_" #n)
    LOAD(avail_pcm,avail);
    LOAD(hw,hw_params); LOAD(sw,sw_params); LOAD(recover,recover);
    LOAD(stream,stream); LOAD(format,hw_params_get_format);
    LOAD(channels,hw_params_get_channels); LOAD(params,get_params);
    LOAD(threshold,sw_params_set_start_threshold); LOAD(send_frames,writei);
#undef LOAD
}
int snd_pcm_hw_params(void *dev,void *p){
    if(!hw)return -ENOSYS;
    int rc=hw(dev,p);
    if(!rc && stream && stream(dev)==0){
        adaptive=0;
        int fmt=-1;
        unsigned ch=0;
        playback=(format && channels && !format(p,&fmt) && !channels(p,&ch)
                  && fmt==2 && ch==2)?dev:NULL;
        fprintf(stderr,"GA36 PCM format=%d channels=%u eligible=%d\n",fmt,ch,playback==dev);
    }
    return rc;
}
int snd_pcm_sw_params(void *dev,void *p){
    if(!sw)return -ENOSYS;
    unsigned long size,period;
    if(dev==playback && params && threshold && !getenv("GA36_AUDIO_BASE") &&
        !params(dev,&size,&period) && size==8192 && period==2048){
        adaptive=1;
        int rc=threshold(dev,p,2*period);
        fprintf(stderr,"GA36 PCM start=4096 rc=%d\n",rc);
    }
    return sw(dev,p);
}
static unsigned scale_samples(int16_t *out,const int16_t *in,unsigned n,int low){
    unsigned peak=0;
    for(unsigned i=0;i<n;i++){
        int v=in[i];
        peak+=v>=32760 || v<=-32760;
        if(low)out[i]=(int16_t)(v/2);
    }
    return peak;
}
long snd_pcm_writei(void *dev,const void *data,unsigned long n){
    static _Thread_local int16_t buf[16384];

    if(!send_frames)return -ENOSYS;
    if(dev!=playback || !data || !n)return send_frames(dev,data,n);
    if(n>8192 && available<0 && n==(unsigned long)available)return available;
    int low=reduced;
    if(n<=8192){
        peaks+=scale_samples(buf,data,n*2,low);
        if(low)data=buf;
    }
    uint64_t t=ticks();
    if(last_write){
        unsigned gap=t-last_write;
        if(gap>70)gaps++;
        if(gap>25)late++;
        maximum(&max_gap,gap);
    }
    long space=available;
    available=-1;
    unsigned long count=n;
    static _Thread_local int16_t adjusted[3200];
    if(n>=256 && n<=1536 && space>=0 && space<=8192){
        level=8192-space;
        samples++;
        if(space>7457)near_empty++;
        if(adaptive)count=packet_size(n,space,quick);
        if(count!=n){
            if(count>n+n/64)boosted++;
            stretch(adjusted,data,n,count);
            data=adjusted;
        }
    }
    long rc=send_frames(dev,data,count);
    if(rc==-EPIPE && n>=256 && n<=1536 && rescue(dev,0)){
        rc=send_frames(dev,data,count);
        if(rc==(long)count)replayed++;
    }
    last_write=t;
    if(rc>=0 && (unsigned long)rc==count && count!=n){
        if(count>n)added+=count-n;
        else removed+=n-count;
        rc=n;
    }else if(rc>0 && count!=n){
        rc=(long)((unsigned long)rc*n/count);
    }
    calls++;
    unsigned elapsed=ticks()-t;
    maximum(&max_write,elapsed);
    if(elapsed>50)slow++;
    if(rc==-EPIPE)xruns++;
    else if(rc<0)errors++;
    else if((unsigned long)rc<n)shorts++;
    return rc;
}
int snd_pcm_recover(void *dev,int err,int silent){
    if(!recover)return -ENOSYS;
    int rc=recover(dev,err,silent);
    if(dev==playback){
        fixes++;
        if(rc<0)errors++;
        fprintf(stderr,"GA36 PCM recover t=%llu err=%d rc=%d\n",(unsigned long long)ticks(),err,rc);
    }
    return rc;
}
void audio_report(void){
    fprintf(stderr,"GA36 timing t=%llu late25=%u max_gap=%u max_write=%u boosted=%u preflight=%u replayed=%u\n",
        (unsigned long long)ticks(),late,atomic_exchange(&max_gap,0),atomic_exchange(&max_write,0),boosted,preflight,replayed);
    fprintf(stderr,"GA36 PCM t=%llu gain=%d writes=%u short=%u epipe=%u recover=%u errors=%u peak=%u slow=%u gaps=%u adaptive=%d mode=%s queue=%d samples=%u low=%u added=%u removed=%u avail_errors=%u\n",
        (unsigned long long)ticks(),reduced?50:100,calls,shorts,xruns,fixes,errors,peaks,slow,gaps,
        adaptive,quick?"RAPIDO":"ESTAVEL",level,samples,near_empty,added,removed,failed_avail);
}
int toggle_gain(void){
    audio_report();
    int value=!reduced;
    reduced=value;
    audio_report();
    return value;
}
int toggle_latency(void){
    audio_report();
    quick=!quick;
    audio_report();
    return quick;
}
