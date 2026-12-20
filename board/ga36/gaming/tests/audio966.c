#include "../ds-audio.c"
#include <assert.h>
#include <pthread.h>
static int device, fail, attempts, retries, stuck;
static long check_space(void *d){
    assert(d==&device);
    return attempts++ ? 6000 : -EPIPE;
}
static int reset(void *d,int err,int silent){
    assert(d==&device && err==-EPIPE && silent);
    return fail?-EIO:0;
}
static long write_test(void *d,const void *p,unsigned long count){
    assert(d==&device && p && count==735);
    if(!retries++ || stuck)return -EPIPE;
    return count;
}
// A fixed producer timeline; run with the same reserve or one packet of
// additional storage. No synthesis in the consumer when the source stalls.
enum {N=9000};
struct model {int fifo[N],filled,empty,initial,legacy; pthread_mutex_t lock; pthread_cond_t ready;};
static void *consume(void *arg){
    struct model *m=arg;
    int q=m->initial;
    for(int i=0;i<N;i++){
        pthread_mutex_lock(&m->lock);
        while(m->filled<=i)pthread_cond_wait(&m->ready,&m->lock);
        int use=m->fifo[i];
        pthread_mutex_unlock(&m->lock);
        q-=use;
        if(q<0){m->empty++;q=4096;}
        int n=packet_size(735,8192-q,0);
        if(m->legacy && n>746)n=746;
        q+=n;
    }
    return NULL;
}
static int trial(int thread,int reserve,int legacy){
    struct model m={.initial=4096+reserve,.legacy=legacy,.lock=PTHREAD_MUTEX_INITIALIZER,.ready=PTHREAD_COND_INITIALIZER};
    pthread_t worker;
    if(thread)assert(!pthread_create(&worker,NULL,consume,&m));
    for(int i=0;i<N;i++){
        int j=i%600;
        pthread_mutex_lock(&m.lock);
        m.fifo[i]=738+(j==300?3100:j==340?1100:0);
        m.filled++;
        pthread_cond_signal(&m.ready);
        pthread_mutex_unlock(&m.lock);
    }
    if(thread)assert(!pthread_join(worker,NULL));else consume(&m);
    pthread_mutex_destroy(&m.lock);pthread_cond_destroy(&m.ready);
    printf("legacy=%d worker=%d extra=%d empty=%d\n",legacy,thread,reserve,m.empty);
    return m.empty;
}
int main(void){
    playback=&device;adaptive=1;avail_pcm=check_space;recover=reset;send_frames=write_test;
    int16_t packet[1470]={0};
    assert(snd_pcm_avail(&device)==6000 && preflight==1 && xruns==1);
    available=4096;
    assert(snd_pcm_writei(&device,packet,735)==735 && replayed==1 && retries==2);
    stuck=1;retries=0;
    assert(snd_pcm_writei(&device,packet,735)==-EPIPE && retries==2);
    fail=1;attempts=0;
    assert(snd_pcm_avail(&device)==-EPIPE && attempts==1);
    fail=0;adaptive=0;attempts=0;
    assert(snd_pcm_avail(&device)==-EPIPE && attempts==1);
    assert(packet_size(735,8192,0)==753);
    assert(packet_size(735,6722,0)==746);
    assert(packet_size(735,4096,0)==735);
    int old=trial(0,0,1),direct=trial(0,0,0);
    assert(direct<=old && direct==trial(1,0,0));
    trial(1,735,0);
}
