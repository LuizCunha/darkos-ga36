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
static uint64_t ticks(void){
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC,&t);
    return 1000ULL*t.tv_sec+t.tv_nsec/1000000;
}
__attribute__((constructor)) static void bind_audio(void){
#define LOAD(v,n) v=dlsym(RTLD_NEXT,"snd_pcm_" #n)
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
    static _Thread_local uint64_t last;
    if(!send_frames)return -ENOSYS;
    if(dev!=playback || !data || !n)return send_frames(dev,data,n);
    int low=reduced;
    if(n<=8192){
        peaks+=scale_samples(buf,data,n*2,low);
        if(low)data=buf;
    }
    uint64_t t=ticks();
    if(last && t-last>70)gaps++;
    last=t;
    long rc=send_frames(dev,data,n);
    calls++;
    if(ticks()-t>50)slow++;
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
    fprintf(stderr,"GA36 PCM t=%llu gain=%d writes=%u short=%u epipe=%u recover=%u errors=%u peak=%u slow=%u gaps=%u\n",
        (unsigned long long)ticks(),reduced?50:100,calls,shorts,xruns,fixes,errors,peaks,slow,gaps);
}
int toggle_gain(void){
    audio_report();
    int value=!reduced;
    reduced=value;
    audio_report();
    return value;
}
