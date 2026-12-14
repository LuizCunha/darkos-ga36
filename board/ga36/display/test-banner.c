/* Test GLES state restoration and notice geometry without accessing a panel. */
#include "energy-banner.c"
#include <assert.h>
static int box[4]={8,5,3,9},on,draws;
static float rgba[4]={0.5f,0,1,1};
void glGetIntegerv(unsigned a,int *v){assert(a==BOX);memcpy(v,box,sizeof box);}
void glGetFloatv(unsigned a,float *v){assert(a==COLOR);memcpy(v,rgba,sizeof rgba);}
unsigned char glIsEnabled(unsigned a){assert(a==SCISSOR);return on;}
void glEnable(unsigned a){assert(a==SCISSOR);on=1;}
void glDisable(unsigned a){assert(a==SCISSOR);on=0;}
void glScissor(int x,int y,int w,int h){
    assert(x>=0&&y>=0&&w>0&&h>0&&x+w<=640&&y+h<=480);
    box[0]=x;box[1]=y;box[2]=w;box[3]=h;
}
void glClearColor(float r,float g,float b,float a){rgba[0]=r;rgba[1]=g;rgba[2]=b;rgba[3]=a;}
void glClear(unsigned a){assert(a==BUFFER&&on);draws++;}
int main(void){
    assert(strlen(chars)==sizeof glyph/sizeof glyph[0]);
    for(int i=0;i<=20;i++){
        on=i%2;draws=0;
        banner(i,i%2);
        assert(draws>50&&on==i%2&&box[0]==8&&box[3]==9&&rgba[0]==0.5f&&rgba[1]==0&&rgba[2]==1);
    }
    puts("PASS 21 menu levels, scissor, color, bounds");
}
