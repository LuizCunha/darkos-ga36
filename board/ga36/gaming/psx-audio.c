/* ARM Linux ALSA playback diagnostics for RetroArch. No samples recorded. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct _snd_pcm pcm;
static long (*write_pcm)(pcm *,const void *,unsigned long);
static int (*recover_pcm)(pcm *,int,int);
static atomic_uint writes, underrun_writes, underrun_recoveries, recoveries, failures;
static char *report;

__attribute__((constructor)) static void init_audio(void){
    write_pcm=dlsym(RTLD_NEXT,"snd_pcm_writei");
    recover_pcm=dlsym(RTLD_NEXT,"snd_pcm_recover");
    const char *p=getenv("GA36_PCM_REPORT");
    if(p)report=strdup(p);
    unsetenv("GA36_PCM_REPORT");
}
long snd_pcm_writei(pcm *dev,const void *buf,unsigned long frames){
    if(!write_pcm)return -ENOSYS;
    long rc=write_pcm(dev,buf,frames);
    writes++;
    if(rc==-EPIPE)underrun_writes++;
    return rc;
}
int snd_pcm_recover(pcm *dev,int err,int silent){
    if(!recover_pcm)return -ENOSYS;
    recoveries++;
    if(err==-EPIPE)underrun_recoveries++;
    int rc=recover_pcm(dev,err,silent);
    if(rc<0)failures++;
    return rc;
}
__attribute__((destructor)) static void save_audio(void){
    if(!report)return;
    FILE *out=fopen(report,"we");
    if(out){
        fprintf(out,"{\"writes\":%u,\"write_epipe\":%u,\"recoveries\":%u,\"recover_epipe\":%u,\"recovery_failures\":%u}\n",
                atomic_load(&writes),atomic_load(&underrun_writes),atomic_load(&recoveries),
                atomic_load(&underrun_recoveries),atomic_load(&failures));
        fclose(out);
    }
    free(report);
}
