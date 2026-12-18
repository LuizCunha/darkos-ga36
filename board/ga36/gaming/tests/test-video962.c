#include "../drastic-sdl.c"
#include <assert.h>
static uint32_t frame[256*192],result[256*192];
int main(void){
    for(int vertical=0;vertical<=1;vertical++){
        for(int i=0;i<256*192;i++) frame[i]=0xffcc8844;
        int stride=vertical?1:256,step=vertical?256:1;
        for(int line=15;line<=21;line+=3){
            for(int j=0;j<(vertical?192:256);j++)frame[line*stride+j*step]=0xff000000;
            memcpy(result,frame,sizeof frame);
            unsigned fixed=repair(result,frame,vertical);
            assert(fixed==(line==21?3:0));
        }
        assert(result[18*stride]==0xffcc8844);
        assert(frame[18*stride]==0xff000000);
        assert(repair(result,frame,!vertical)==0);
    }
    assert(!chord(0,1) && !chord(1,0) && chord(1,1) && !chord(1,1));
    puts("PASS horizontal, vertical, isolated lines, original pixels and exit");
}
