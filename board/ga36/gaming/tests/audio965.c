#include "../ds-audio.c"
#include <assert.h>
static void trial(int mode){
    int queue=4096,empty=0;
    for(int i=1;i<=9000;i++){
        // 735 frames supplied, 738 consumed, plus a 35 ms stall every 10s.
        int n=mode<0?735:packet_size(735,8192-queue,mode);
        queue+=n-738;
        if(!(i%600))queue-=1544;
        if(queue<0){empty++;queue=4096;}
        assert(queue<=8192);
    }
    printf("mode=%d empty=%d final=%d\n",mode,empty,queue);
    if(mode<0)assert(empty>0);
    else assert(!empty);
}
int main(void){
    int16_t in[3072],out[3200];
    for(int i=0;i<1536;i++){in[2*i]=i;in[2*i+1]=-32768+i;}
    for(unsigned n=256;n<=1536;n+=5){
        for(int space=0;space<=8192;space+=73){
            unsigned m=packet_size(n,space,0);
            assert(m<=n+n/(space>6722?40:64) && m>=n-n/64);
            if(space<(int)n)assert(m==n);
            stretch(out,in,n,m);
            assert(out[0]==0 && out[1]==-32768);
            assert(out[2*m-2]==n-1 && out[2*m-1]==(int)n-1-32768);
            for(unsigned i=1;i<m;i++){
                assert(out[2*i]>=out[2*i-2]);
                assert(out[2*i]-out[2*i+1]==32768);
            }
        }
    }
    assert(packet_size(1,8192,0)==1 && packet_size(735,-32,0)==735);
    assert(packet_size(735,4096,0)==735 && packet_size(735,6144,1)==735);
    trial(-1);trial(0);trial(1);
}
