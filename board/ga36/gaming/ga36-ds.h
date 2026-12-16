// GA36 policy for the pinned DeSmuME 2015 libretro frontend.
#include <time.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <stdint.h>

struct DsPacing {
    int debt, consecutive;
    bool decide(int us, bool low, bool healthy, int fixed=-1) {
        if (us <= 0 || us > 150000) {
            *this=DsPacing();
            return false;
        }
        int limit=fixed;
        if (fixed<0) {
            // Bound catch-up to four frames. Recover as soon as emulation catches up.
            debt += us-16800;
            if (debt<0) debt=0;
            if (debt>66000) debt=66000;
            limit=debt>=48000 ? 3 : debt>=26000 ? 2 :
                  (low || debt>(healthy ? 17000 : 9000)) ? 1 : 0;
        }
        if (consecutive>=limit) {
            consecutive=0;
            return false;
        }
        ++consecutive;
        return true;
    }
};
#ifndef GA36_TEST_POLICY
// API commands 60 and 62 postdate the bundled libretro.h.
struct DsStatus { const char *text; unsigned duration, priority; int level,target,type; int8_t progress; };
struct DsBuffer { void (*callback)(bool,unsigned,bool); };
static int ds_fixed;
static unsigned ds_fill;
static bool ds_active, ds_underrun, ds_osd, ds_manual;
static uint64_t ds_last,ds_start;
static unsigned ds_ticks,ds_draws,ds_low;
static DsPacing ds_pacing;
static uint64_t ds_now() {
    timespec t;
    clock_gettime(CLOCK_MONOTONIC,&t);
    return uint64_t(t.tv_sec)*1000000 + t.tv_nsec/1000;
}
static void ds_audio(bool active,unsigned occupancy,bool low) {
    ds_active=active;
    ds_fill=occupancy;
    ds_underrun=low;
}
static void ds_setup() {
    static DsBuffer buffer={ds_audio};
    ds_active=ds_underrun=false;
    ds_pacing=DsPacing();
    ds_ticks=ds_draws=ds_low=0;
    ds_start=ds_last=0;
    ds_osd=getenv("GA36_DS_FPS")!=NULL;
    ds_manual=getenv("GA36_DS_NOSKIP")!=NULL;
    const char *mode=getenv("GA36_DS_SKIP");
    ds_fixed=ds_manual ? 0 : (mode && mode[0]>='1' && mode[0]<='3' && !mode[1] ? mode[0]-'0' : -1);
    bool ok=environ_cb(62,&buffer);
    fprintf(stderr,"GA36 DS threads=%u jit=%u audio_feedback=%d adaptive=%d osd=%d fixed=%d\n",
        unsigned(CommonSettings.num_cores),unsigned(CommonSettings.jit_max_block_size),ok,ds_fixed<0,ds_osd,ds_fixed);
}
static bool ds_skip() {
    uint64_t now=ds_now();
    if (!ds_start) ds_start=now;
    uint64_t dt=ds_last ? now-ds_last : 0;
    ds_last=now;
    bool low=ds_active && (ds_underrun || ds_fill<22);
    if(low)++ds_low;
    return !ds_manual && ds_pacing.decide(dt>150000?0:int(dt),low,ds_active && ds_fill>=55,ds_fixed);
}
static void ds_stats(bool skipped) {
    ++ds_ticks;
    if(!skipped)++ds_draws;
    uint64_t now=ds_now();
    if (now-ds_start<2000000) return;
    double scale=1000000.0/double(now-ds_start);
    static char label[96];
    snprintf(label,sizeof(label),"DS  %.1f Hz   %.1f FPS",ds_ticks*scale,ds_draws*scale);
    if(getenv("GA36_DS_LOG") || ds_osd)
        fprintf(stderr,"GA36 %s ticks=%u draws=%u low=%u fill=%d\n",label,ds_ticks,ds_draws,ds_low,ds_active?int(ds_fill):-1);
    if(ds_osd) {
        DsStatus msg={label,2250,0,1,1,2,-1};
        if(!environ_cb(60,&msg)) {
            retro_message old={label,90};
            environ_cb(RETRO_ENVIRONMENT_SET_MESSAGE,&old);
        }
    }
    ds_ticks=ds_draws=ds_low=0;
    ds_start=now;
}
#endif
