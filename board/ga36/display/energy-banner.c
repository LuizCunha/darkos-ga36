/* GA36 ES-only notice. Restore all touched GLES state before swapping. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <string.h>

#define SCISSOR 0x0c11
#define BOX 0x0c10
#define COLOR 0x0c22
#define BUFFER 0x4000
extern void glGetIntegerv(unsigned,int*);
extern void glGetFloatv(unsigned,float*);
extern unsigned char glIsEnabled(unsigned);
extern void glEnable(unsigned);
extern void glDisable(unsigned);
extern void glScissor(int,int,int,int);
extern void glClearColor(float,float,float,float);
extern void glClear(unsigned);

static const char chars[]="0123456789%BATERICGXFLVOSJ";
static const unsigned char glyph[][7]={
 {14,17,19,21,25,17,14},{4,12,4,4,4,4,14},{14,17,1,2,4,8,31},
 {30,1,1,14,1,1,30},{2,6,10,18,31,2,2},{31,16,16,30,1,1,30},
 {14,16,16,30,17,17,14},{31,1,2,4,8,8,8},{14,17,17,14,17,17,14},
 {14,17,17,15,1,1,14},{25,26,2,4,8,11,19},{30,17,17,30,17,17,30},
 {14,17,17,31,17,17,17},{31,4,4,4,4,4,4},{31,16,16,30,16,16,31},
 {30,17,17,30,20,18,17},{14,4,4,4,4,4,14},{14,17,16,16,16,17,14},
 {14,17,16,23,17,17,14},{17,17,10,4,10,17,17},{31,16,16,30,16,16,16},
 {16,16,16,16,16,16,31},{17,17,17,17,17,10,4},{14,17,17,17,17,17,14},
 {15,16,16,14,1,1,30},{7,2,2,2,2,18,12}
};
static void rect(int x,int y,int w,int h){
    glScissor(x,y,w,h);
    glClear(BUFFER);
}
static void banner(int level,int demo){
    int old[4]; float color[4];
    unsigned char enabled=glIsEnabled(SCISSOR);
    glGetIntegerv(BOX,old);
    glGetFloatv(COLOR,color);
    glEnable(SCISSOR);
    char msg[40];
    snprintf(msg,sizeof msg,"%s %d%%   %s",demo?"TESTE":"BATERIA",level,level<=5?"SALVE O JOGO":"CARGA BAIXA");
    int x=320-9*(int)strlen(msg);
    glClearColor(level<=5?0.70f:0.16f,0.06f,0.04f,1);
    rect(x-16,408,672-x*2,49);
    glClearColor(1,0.74f,0.10f,1);
    rect(x-16,454,672-x*2,3);
    glClearColor(1,1,1,1);
    for(const char *s=msg;*s;s++,x+=18){
        const char *p=strchr(chars,*s);
        if(!p)continue;
        for(int y=0;y<7;y++){
            unsigned bits=glyph[p-chars][y];
            for(int i=0;i<5;){
                if(!(bits&(16>>i))){i++;continue;}
                int first=i++;
                while(i<5 && (bits&(16>>i)))i++;
                rect(x+first*3,438-y*3,(i-first)*3,3);
            }
        }
    }
    glClearColor(color[0],color[1],color[2],color[3]);
    glScissor(old[0],old[1],old[2],old[3]);
    if(!enabled)glDisable(SCISSOR);
}

__attribute__((constructor)) static void local_only(void){
    /* ga36-display sets this only when no other preload is configured. */
    unsetenv("LD_PRELOAD");
}

void SDL_GL_SwapWindow(void *window){
    static void (*swap)(void*);
    static long checked=-1, until, reported;
    static int level,demo;
    if(!swap)swap=dlsym(RTLD_NEXT,"SDL_GL_SwapWindow");
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC,&ts);
    if(checked!=ts.tv_sec){
        checked=ts.tv_sec;
        FILE *file=fopen("/run/ga36-energy/notice","r");
        demo=0;
        if(!file || fscanf(file,"%ld %d %d",&until,&level,&demo)<2)until=0;
        if(file)fclose(file);
    }
    if(until>ts.tv_sec && until-ts.tv_sec<=14 && level>=0 && level<=20){
        banner(level,demo);
        if(reported!=until){
            reported=until;
            fprintf(stderr,"GA36 menu battery banner submitted %d%% demo=%d\n",level,demo);
        }
    }
    swap(window);
}
