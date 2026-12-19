#define _GNU_SOURCE
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <dlfcn.h>
static uint64_t ms(void){return 0;}
#include "../drastic-video.h"
int main(void){
    uint32_t frame[256*192];
    for(int keep=0;keep<2;keep++){
        for(int i=0;i<256*192;i++)frame[i]=(i%2==keep)?0x12ab67:0;
        assert(parity(frame,256,192,NULL)==keep);
        opaque(frame,256*192,keep);
        for(int i=0;i<256*192;i++)assert(frame[i]==0xff12ab67u);
    }
    for(int i=0;i<256*192;i++)frame[i]=i%2?0x112233:0xff445566;
    assert(parity(frame,256,192,NULL)==-1);
    opaque(frame,256*192,-1);
    assert(frame[0]==0xff445566 && frame[1]==0xff112233);
    memset(frame,0,sizeof frame);
    assert(parity(frame,256,192,NULL)==-1);
    puts("PASS pixels");
}
