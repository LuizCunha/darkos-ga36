#include "../ds-kms.c"
#include "../ds-audio.c"
#include <assert.h>
static drmModeCrtc panel;
static unsigned sets;
static int fake_set(int fd,uint32_t crtc,uint32_t fb,uint32_t x,uint32_t y,
                    uint32_t *ids,int n,drmModeModeInfoPtr m){
    assert(fd==7 && crtc==8 && fb==9 && *ids==10 && n==1 && !x && !y);
    panel.mode=*m;
    sets++;
    return 0;
}
drmModeCrtcPtr drmModeGetCrtc(int fd,uint32_t id){return &panel;}
void drmModeFreeCrtc(drmModeCrtcPtr c){assert(c==&panel);}
int drmCrtcGetSequence(int fd,uint32_t id,uint64_t *seq,uint64_t *ns){
    static int i;
    *seq=60*++i;
    *ns=i*1000000000ULL;
    return 0;
}
int main(void){
    setenv("GA36_PANEL","60",1);
    set_mode=fake_set;
    drmModeModeInfo m={.clock=30000,.hdisplay=640,.hsync_start=920,.hsync_end=960,
        .htotal=1040,.vdisplay=480,.vsync_start=506,.vsync_end=512,.vtotal=518};
    uint32_t id=10;
    panel.buffer_id=9; panel.mode_valid=1;
    assert(!drmModeSetCrtc(7,8,9,0,0,&id,1,&m));
    assert(sets==1 && panel.mode.htotal==956 && m.htotal==1040);
    monitor(7,8);next=0;monitor(7,8);
    assert(sets==1);
    panel.mode=m;panel.mode.clock++;next=0;monitor(7,8);
    assert(sets==1);
    unsetenv("GA36_PANEL");panel.mode=m;next=0;monitor(7,8);assert(sets==1);
    setenv("GA36_PANEL","60",1);
    for(int i=0;i<6;i++){panel.mode=m;next=0;monitor(7,8);}
    assert(sets==4);
    int16_t in[]={-32768,32767,0,1000},out[4]={0};
    assert(scale_samples(out,in,4,1)==2);
    assert(out[0]==-16384 && out[1]==16383 && !out[2] && out[3]==500 && in[0]==-32768);
    puts("PASS KMS and gain");
}
