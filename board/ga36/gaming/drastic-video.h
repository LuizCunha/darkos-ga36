// SDL2 ABI from the target system. Work in logical coordinates, before present.
#include <fcntl.h>
#include <unistd.h>
#include <string.h>
struct rect { int x,y,w,h; };
extern void SDL_RenderGetLogicalSize(void*,int*,int*);
extern int SDL_RenderSetIntegerScale(void*,int);
extern int SDL_RenderGetIntegerScale(void*);
extern int SDL_SetTextureScaleMode(void*,int);
extern int SDL_QueryTexture(void*,unsigned*,int*,int*,int*);
extern int SDL_GetRenderDrawColor(void*,uint8_t*,uint8_t*,uint8_t*,uint8_t*);
extern int SDL_SetRenderDrawColor(void*,uint8_t,uint8_t,uint8_t,uint8_t);
extern int SDL_RenderFillRect(void*,const struct rect*);
static const char *names[]={"SUAVE","INTEIRO","ORIGINAL","LINHAS"};
static int profile=-1,last_mode=-1,last_w,last_h;
static uint64_t notice,window_start;
static unsigned window_frames,corrected;
static void report_window(uint64_t now){
    if(window_frames && now>window_start)
        fprintf(stderr,"GA36 DraStic presents=%u span_ms=%llu profile=%s layout=%dx%d corrected=%u t=%llu\n",
            window_frames,(unsigned long long)(now-window_start),names[last_mode],last_w,last_h,corrected,(unsigned long long)now);
    window_frames=corrected=0;
    window_start=now;
}
static void select_profile(int held){
    static int previous;
    if(profile<0){
        profile=0;
        FILE *f=fopen("config/ga36-video","r");
        if(f){
            int c=fgetc(f);
            if(c>='0' && c<='3')profile=c-'0';
            fclose(f);
        }
    }
    if(held && !previous){
        profile=(profile+1)%4;
        int fd=open("config/ga36-video.tmp",O_WRONLY|O_CREAT|O_TRUNC|O_NOFOLLOW|O_CLOEXEC,0600);
        char c='0'+profile;
        int ok=fd>=0 && write(fd,&c,1)==1 && fsync(fd)==0;
        if(fd>=0)close(fd);
        if(!ok || rename("config/ga36-video.tmp","config/ga36-video"))
            fprintf(stderr,"GA36 profile save failed\n");
        fprintf(stderr,"GA36 profile selected=%s t=%llu\n",names[profile],(unsigned long long)ms());
    }
    previous=held;
}
static void video_mode(void *ren,int w,int h){
    if(profile<0)select_profile(0);
    if(w==last_w && h==last_h && profile==last_mode &&
       SDL_RenderGetIntegerScale(ren)==(profile==1))return;
    uint64_t now=ms();
    report_window(now);
    if(profile!=last_mode)notice=now+2100;
    last_w=w;last_h=h;last_mode=profile;
    int rc=SDL_RenderSetIntegerScale(ren,profile==1);
    fprintf(stderr,"GA36 video t=%llu profile=%s layout=%dx%d integer=%d rc=%d\n",
      (unsigned long long)now,names[profile],w,h,SDL_RenderGetIntegerScale(ren),rc);
}
int SDL_RenderCopy(void *ren,void *tex,const struct rect *src,const struct rect *dst){
    static int (*copy)(void*,void*,const struct rect*,const struct rect*);
    static int warned;
    if(!copy)copy=dlsym(RTLD_NEXT,"SDL_RenderCopy");
    int w=0,h=0,tw=0,th=0;
    SDL_RenderGetLogicalSize(ren,&w,&h);
    video_mode(ren,w,h);
    if(!SDL_QueryTexture(tex,NULL,NULL,&tw,&th) && tw==256 && th==192){
        if(SDL_SetTextureScaleMode(tex,profile==0) && !warned++){
            fprintf(stderr,"GA36 texture scale failed\n");
        }
    }
    return copy(ren,tex,src,dst);
}
static void badge(void *ren){
    static const uint8_t font[26][7]={
      ['A'-65]={14,17,17,31,17,17,17},['E'-65]={31,16,16,30,16,16,31},
      ['H'-65]={17,17,17,31,17,17,17},['G'-65]={14,17,16,23,17,17,14},['I'-65]={31,4,4,4,4,4,31},
      ['L'-65]={16,16,16,16,16,16,31},['N'-65]={17,25,25,21,19,19,17},
      ['O'-65]={14,17,17,17,17,17,14},['R'-65]={30,17,17,30,20,18,17},
      ['S'-65]={15,16,16,14,1,1,30},['T'-65]={31,4,4,4,4,4,4},
      ['U'-65]={17,17,17,17,17,17,14},['V'-65]={17,17,17,17,17,10,4}};
    uint8_t r,g,b,a;
    if(SDL_GetRenderDrawColor(ren,&r,&g,&b,&a))return;
    const char *label=names[last_mode];
    int size=last_w>=480?3:2;
    struct rect box={5,5,((int)strlen(label)*6+5)*size,11*size};
    SDL_SetRenderDrawColor(ren,9,23,43,255);
    SDL_RenderFillRect(ren,&box);
    SDL_SetRenderDrawColor(ren,93,238,210,255);
    for(int i=0;label[i];i++)for(int y=0;y<7;y++)for(int x=0;x<5;x++)
        if(font[label[i]-65][y]&(16>>x)){
            struct rect pixel={5+(3+6*i+x)*size,5+(2+y)*size,size,size};
            SDL_RenderFillRect(ren,&pixel);
        }
    SDL_SetRenderDrawColor(ren,r,g,b,a);
}

// Only repair a repeated comb of almost completely black lines in the game buffer.
// Ignore edges, the menu, partial uploads, and unsupported pixel formats.
static unsigned repair(uint32_t *out,const uint32_t *src,int vertical){
    int n=vertical?256:192, len=vertical?192:256;
    int stride=vertical?1:256, step=vertical?256:1;
    unsigned char dark[256]={0},bright[256]={0};
    for(int i=0;i<n;i++){
        int blacks=0,lit=0;
        for(int j=0;j<len;j+=4){
            uint32_t x=src[i*stride+j*step];
            blacks+=(x&0xf8f8f8)==0;
            lit+=(x&0xe0e0e0)!=0;
        }
        dark[i]=blacks>=len/4-1;
        bright[i]=lit>=len/8;
    }
    unsigned count=0;
    for(int i=1;i<n-1;i++){
        if(!dark[i] || !bright[i-1] || !bright[i+1])continue;
        int repeated=0;
        for(int gap=2;gap<=8;gap++){
            if((i>=gap && i+gap<n && dark[i-gap] && dark[i+gap]) ||
               (i>=2*gap && dark[i-gap] && dark[i-2*gap]) ||
               (i+2*gap<n && dark[i+gap] && dark[i+2*gap])){
                repeated=1;break;
            }
        }
        if(!repeated)continue;
        for(int j=0;j<len;j++){
            int k=i*stride+j*step;
            if(src[k]&0xf8f8f8)continue;
            uint32_t a=src[k-stride],b=src[k+stride];
            out[k]=(src[k]&0xff000000)|(((a&0xfefefe)+(b&0xfefefe))>>1);
        }
        ++count;
    }
    return count;
}
int SDL_UpdateTexture(void *tex,const struct rect *area,const void *pixels,int pitch){
    static int (*update)(void*,const struct rect*,const void*,int);
    static uint32_t scratch[256*192];
    if(!update)update=dlsym(RTLD_NEXT,"SDL_UpdateTexture");
    if(profile==3 && !area && pixels && pitch==1024 && !((uintptr_t)pixels%4)){
        int w=0,h=0;
        unsigned fmt=0;
        static int traced;
        if(!SDL_QueryTexture(tex,&fmt,NULL,&w,&h) && w==256 && h==192 && !traced){
            fprintf(stderr,"GA36 upload fmt=%08x pitch=%d t=%llu\n",fmt,pitch,(unsigned long long)ms());
            traced=1;
        }
        if(w==256 && h==192 &&
           (fmt==0x16362004 || fmt==0x16161804 || fmt==0x16762004 || fmt==0x16561804)){
            memcpy(scratch,pixels,sizeof scratch);
            unsigned fixed=repair(scratch,pixels,0);
            fixed+=repair(scratch,pixels,1);
            corrected+=fixed;
            if(fixed)pixels=scratch;
        }
    }
    return update(tex,area,pixels,pitch);
}
