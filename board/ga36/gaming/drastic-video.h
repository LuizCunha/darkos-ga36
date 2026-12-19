// SDL2 ABI from the target system. Work in logical coordinates, before present.
#include <fcntl.h>
#include <unistd.h>
#include <string.h>
struct rect { int x,y,w,h; };
extern void SDL_RenderGetLogicalSize(void*,int*,int*);
extern int SDL_RenderSetIntegerScale(void*,int);
extern int SDL_RenderGetIntegerScale(void*);

extern int SDL_QueryTexture(void*,unsigned*,int*,int*,int*);
extern int SDL_GetRenderDrawColor(void*,uint8_t*,uint8_t*,uint8_t*,uint8_t*);
extern int SDL_SetRenderDrawColor(void*,uint8_t,uint8_t,uint8_t,uint8_t);
extern int SDL_RenderFillRect(void*,const struct rect*);
static const char *names[]={"AUTO","CPU","PAR","IMPAR","ORIGINAL"};
static uint64_t sample_at;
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
        FILE *f=fopen("config/ga36-video63","r");
        if(f){
            int c=fgetc(f);
            if(c>='0' && c<='4')profile=c-'0';
            fclose(f);
        }
    }
    if(held && !previous){
        sample_at=0;
        profile=(profile+1)%5;
        int fd=open("config/ga36-video63.tmp",O_WRONLY|O_CREAT|O_TRUNC|O_NOFOLLOW|O_CLOEXEC,0600);
        char c='0'+profile;
        int ok=fd>=0 && write(fd,&c,1)==1 && fsync(fd)==0;
        if(fd>=0)close(fd);
        if(!ok || rename("config/ga36-video63.tmp","config/ga36-video63"))
            fprintf(stderr,"GA36 profile save failed\n");
        fprintf(stderr,"GA36 profile selected=%s t=%llu\n",names[profile],(unsigned long long)ms());
    }
    previous=held;
}
static void video_mode(void *ren,int w,int h){
    if(profile<0)select_profile(0);
    if(w==last_w && h==last_h && profile==last_mode &&
       !SDL_RenderGetIntegerScale(ren))return;
    uint64_t now=ms();
    report_window(now);
    if(profile!=last_mode)notice=now+2100;
    last_w=w;last_h=h;last_mode=profile;
    int rc=SDL_RenderGetIntegerScale(ren)?SDL_RenderSetIntegerScale(ren,0):0;
    fprintf(stderr,"GA36 video t=%llu profile=%s layout=%dx%d integer=%d rc=%d\n",
      (unsigned long long)now,names[profile],w,h,SDL_RenderGetIntegerScale(ren),rc);
}
static void badge(void *ren){
    static const uint8_t font[26][7]={
      ['C'-65]={14,17,16,16,16,17,14},['P'-65]={30,17,17,30,16,16,16},
      ['M'-65]={17,27,21,21,17,17,17},['A'-65]={14,17,17,31,17,17,17},['E'-65]={31,16,16,30,16,16,31},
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

// Keep a second, opaque image for each DS screen. Never modify emulator memory.
#define ARGB 0x16362004u
extern void *SDL_CreateTexture(void*,unsigned,int,int,int);
extern void SDL_DestroyTexture(void*);
extern int SDL_ConvertPixels(int,int,unsigned,const void*,int,unsigned,void*,int);
extern int SDL_RenderReadPixels(void*,const struct rect*,unsigned,void*,int);
extern int SDL_GetRendererOutputSize(void*,int*,int*);
static int (*upload)(void*,const struct rect*,const void*,int);
struct screen {
    void *source,*alt;
    int w,h,ready;
    uint32_t pixel[512*384];
};
static struct screen screens[2];

static int pending;
static struct screen *lookup(void *tex){
    for(int i=0;i<2;i++)if(screens[i].source==tex)return screens+i;
    return NULL;
}
void SDL_DestroyTexture(void *tex){
    static void (*destroy)(void*);
    if(!destroy)destroy=dlsym(RTLD_NEXT,"SDL_DestroyTexture");
    struct screen *s=tex?lookup(tex):NULL;
    if(s){
        if(s->alt)destroy(s->alt);
        s->source=s->alt=NULL;
        s->ready=0;
    }
    destroy(tex);
}
// -1 leaves RGB intact. Only infer a missing parity across a large sample.
static int parity(const uint32_t *p,int w,int h,const char *tag){
    int dark[2]={0},zero[2]={0},n=0;
    for(int y=3;y<h;y+=11)for(int x=0;x+1<w;x+=6){
        for(int i=0;i<2;i++){
            uint32_t c=p[y*w+x+i];
            dark[i]+=!(c&0xf8f8f8);
            zero[i]+=!(c>>24);
        }
        n++;
    }
    if(tag)fprintf(stderr,"GA36 %s dark=%d/%d alpha0=%d/%d n=%d\n",
        tag,dark[0],dark[1],zero[0],zero[1],n);
    for(int i=0;i<2;i++)
        if(dark[i]*100>=98*n && dark[1-i]*2<n)return 1-i;
    return -1;
}
static void opaque(uint32_t *p,int count,int keep){
    if(keep<0){
        for(int i=0;i<count;i++)p[i]|=0xff000000u;
    }else for(int i=0;i<count;i+=2)p[i]=p[i+1]=p[i+keep]|0xff000000u;
}
int SDL_UpdateTexture(void *tex,const struct rect *area,const void *pixels,int pitch){
    if(!upload)upload=dlsym(RTLD_NEXT,"SDL_UpdateTexture");
    int w=0,h=0;
    unsigned fmt=0;
    if(!tex || SDL_QueryTexture(tex,&fmt,NULL,&w,&h))return upload(tex,area,pixels,pitch);
    struct screen *s=lookup(tex);
    if(s)s->ready=0;
    if(profile<0)select_profile(0);
    if(pixels && pitch>0 && ms()>=sample_at && w>=256 && last_h==192){
        fprintf(stderr,"GA36 upload fmt=%08x pitch=%d size=%dx%d area=%dx%d profile=%s\n",
          fmt,pitch,w,h,area?area->w:w,area?area->h:h,names[profile]);
        sample_at=ms()+10000;
        pending=1;
    }
    if(!pixels || !((w==256 && h==192)||(w==512 && h==384)) ||
       (area && (area->x||area->y||area->w!=w||area->h!=h)) ||
       pitch<w*(int)(fmt&255) || (fmt&255)<2 || (fmt&255)>4)
        return upload(tex,area,pixels,pitch);
    if(!s)for(int i=0;i<2;i++)if(!screens[i].source){s=screens+i;break;}
    if(!s)return upload(tex,area,pixels,pitch);
    s->source=tex;s->w=w;s->h=h;
    if(last_h!=192 || (profile==4 && !pending))return upload(tex,area,pixels,pitch);
    if(SDL_ConvertPixels(w,h,fmt,pixels,pitch,ARGB,s->pixel,w*4))
        return upload(tex,area,pixels,pitch);
    int keep=parity(s->pixel,w,h,pending?"before":NULL);
    if(profile==4)return upload(tex,area,pixels,pitch);
    if(profile==1)keep=-1;
    if(profile==2 || profile==3)keep=profile-2;
    opaque(s->pixel,w*h,keep);
    if(keep>=0 && last_mode==profile)corrected++;
    if(profile==0 && fmt==ARGB && last_h==192 && (last_w==256||last_w==512))
        return upload(tex,NULL,s->pixel,w*4);
    s->ready=1;
    return upload(tex,area,pixels,pitch);
}
int SDL_RenderCopy(void *ren,void *tex,const struct rect *src,const struct rect *dst){
    static int (*copy)(void*,void*,const struct rect*,const struct rect*);
    if(!copy)copy=dlsym(RTLD_NEXT,"SDL_RenderCopy");
    int w=0,h=0;
    SDL_RenderGetLogicalSize(ren,&w,&h);
    video_mode(ren,w,h);
    struct screen *s=tex?lookup(tex):NULL;
    if(s && s->ready && profile!=4 && h==192 && (w==256||w==512)){
        if(!s->alt)s->alt=SDL_CreateTexture(ren,ARGB,0,s->w,s->h);
        if(s->alt && !upload(s->alt,NULL,s->pixel,s->w*4) && !copy(ren,s->alt,src,dst))return 0;
        static int warned;
        if(!warned++)fprintf(stderr,"GA36 fallback original\n");
    }
    return copy(ren,tex,src,dst);
}
static void compare_output(void *ren){
    if(!pending)return;
    pending=0;
    if(last_h!=192)return;
    int w,h;
    static uint32_t line[1024*24];
    if(SDL_GetRendererOutputSize(ren,&w,&h)||w<32||w>1024||h<24)return;
    struct rect strip={0,h/2-12,w,24};
    if(!SDL_RenderReadPixels(ren,&strip,ARGB,line,w*4)){
        parity(line,w,24,"after");
        // Count dark transitions even when resampling changes the period.
        for(int i=0;i<2;i++){
            int edges=0;
            for(int x=1;x<w;x++)edges+=!(line[(6+10*i)*w+x]&0xf8f8f8) &&
                !!(line[(6+10*i)*w+x-1]&0xf8f8f8);
            fprintf(stderr,"GA36 output width=%d dark_edges=%d\n",w,edges);
        }
    }else fprintf(stderr,"GA36 readback unavailable\n");
}
