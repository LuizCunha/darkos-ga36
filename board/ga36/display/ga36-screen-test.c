/* GA36 controlled framebuffer test. No disk, partition, KMS mode or panel writes. */
#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <fcntl.h>
#include <linux/fb.h>
#include <linux/kd.h>
#include <linux/vt.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

#ifndef GA36_SPLASH
static volatile sig_atomic_t stopped;
static void stop_test(int signum) { (void)signum; stopped = 1; }

#endif
static int valid_layout(const struct fb_fix_screeninfo *f, const struct fb_var_screeninfo *v)
{
    const struct fb_bitfield fields[4] = {v->red,v->green,v->blue,v->transp};
    uint32_t mask = 0;
    if (v->xres != 640 || v->yres != 480 || f->type != FB_TYPE_PACKED_PIXELS ||
        f->visual != FB_VISUAL_TRUECOLOR ||
        (v->bits_per_pixel != 16 && v->bits_per_pixel != 24 && v->bits_per_pixel != 32) ||
        (uint64_t)v->xoffset+v->xres > v->xres_virtual ||
        (uint64_t)v->yoffset+v->yres > v->yres_virtual ||
        (uint64_t)(v->xoffset+v->xres)*(v->bits_per_pixel/8) > f->line_length ||
        (uint64_t)(v->yoffset+v->yres)*f->line_length > f->smem_len ||
        f->smem_len > 32*1024*1024 || !f->smem_len) return 0;
    for (unsigned i=0;i<4;i++) {
        if ((!fields[i].length && i<3) || fields[i].length>8 || fields[i].msb_right ||
            fields[i].offset>32 || fields[i].offset+fields[i].length>v->bits_per_pixel) return 0;
        if (fields[i].length) {
            uint32_t m=((1u<<fields[i].length)-1)<<fields[i].offset;
            if (mask&m) return 0;
            mask|=m;
        }
    }
    return 1;
}

static uint32_t component(unsigned value, struct fb_bitfield field)
{
    if (!field.length) return 0;
    return ((value*((1u<<field.length)-1)+127)/255)<<field.offset;
}

#ifdef GA36_SPLASH
#include "splash.h"
#else
static void rgb_at(unsigned x,unsigned y,unsigned *r,unsigned *g,unsigned *b)
{
    *r=*g=*b=0;
    if (x<8 || x>=632 || y<8 || y>=472 || (y>=236 && y<244)) {
        *r=*g=*b=255;
    } else if (y<240) {
        if (x<213) *r=255;
        else if (x<426) *g=255;
        else *b=255;
    } else if (((x/32)+(y/32))%2) *r=*g=*b=255;
}

#endif
static void draw(unsigned char *mem,const struct fb_fix_screeninfo *f,const struct fb_var_screeninfo *v)
{
    for (unsigned y=0;y<v->yres;y++) for (unsigned x=0;x<v->xres;x++) {
        unsigned r,g,b; rgb_at(x,y,&r,&g,&b);
        uint32_t pixel=component(r,v->red)|component(g,v->green)|component(b,v->blue)|component(255,v->transp);
        size_t p=(size_t)(y+v->yoffset)*f->line_length+(x+v->xoffset)*(v->bits_per_pixel/8);
        /* A33 and all supported test builds are little endian. */
        for (unsigned byte=0;byte<v->bits_per_pixel/8;byte++) mem[p+byte]=(unsigned char)(pixel>>(byte*8));
    }
}

static int self_test(const char *output)
{
    for (unsigned format=0;format<4;format++) {
        struct fb_var_screeninfo v={0};struct fb_fix_screeninfo f={0};
        v.xres=640;v.yres=480;v.xoffset=3;v.yoffset=2;v.xres_virtual=646;v.yres_virtual=484;
        v.bits_per_pixel= format==0 ? 16 : format==1 ? 24 : 32;
        v.red=(struct fb_bitfield){format==0?11:16,format==0?5:8,0};
        v.green=(struct fb_bitfield){format==0?5:8,format==0?6:8,0};
        v.blue=(struct fb_bitfield){0,format==0?5:8,0};
        if (format==3) {v.red.offset=0;v.blue.offset=16;v.transp=(struct fb_bitfield){24,8,0};}
        f.type=FB_TYPE_PACKED_PIXELS;f.visual=FB_VISUAL_TRUECOLOR;
        f.line_length=v.xres_virtual*(v.bits_per_pixel/8)+16;f.smem_len=f.line_length*v.yres_virtual;
        if (!valid_layout(&f,&v)) return 1;
        unsigned char *mem=malloc(f.smem_len);if (!mem) return 1;
        memset(mem,0xa5,f.smem_len);draw(mem,&f,&v);
        for (unsigned y=0;y<v.yres_virtual;y++) for (unsigned byte=0;byte<f.line_length;byte++) {
            int in_y=y>=v.yoffset && y<v.yoffset+v.yres;
            int in_x=byte>=v.xoffset*(v.bits_per_pixel/8) && byte<(v.xoffset+v.xres)*(v.bits_per_pixel/8);
            if (!(in_y&&in_x) && mem[(size_t)y*f.line_length+byte]!=0xa5) {free(mem);return 1;}
        }
        FILE *ppm=NULL;
        if (format==2 && output) {
            ppm=fopen(output,"wb");if (!ppm) {free(mem);return 1;}
            fprintf(ppm,"P6\n640 480\n255\n");
        }
        for (unsigned y=0;y<480;y++) for (unsigned x=0;x<640;x++) {
            unsigned r,g,b;rgb_at(x,y,&r,&g,&b);
            size_t p=(size_t)(y+v.yoffset)*f.line_length+(x+v.xoffset)*(v.bits_per_pixel/8);
            uint32_t pixel=0;
            for (unsigned byte=0;byte<v.bits_per_pixel/8;byte++) pixel|=(uint32_t)mem[p+byte]<<(byte*8);
            const struct fb_bitfield fields[3]={v.red,v.green,v.blue};unsigned want[3]={r,g,b};
            unsigned char decoded[3];
            for (unsigned c=0;c<3;c++) {
                uint32_t maximum=(1u<<fields[c].length)-1;
                decoded[c]=(unsigned char)((((pixel>>fields[c].offset)&maximum)*255)/maximum);
                if (decoded[c]!=((want[c]*maximum+127)/255)*255/maximum) {if(ppm)fclose(ppm);free(mem);return 1;}
            }
            if (ppm && fwrite(decoded,1,3,ppm)!=3) {fclose(ppm);free(mem);return 1;}
        }
        if (ppm && fclose(ppm)) {free(mem);return 1;}
        free(mem);
        struct fb_var_screeninfo bad=v;bad.red=v.green;if(valid_layout(&f,&bad))return 1;
        bad=v;bad.xres=800;if(valid_layout(&f,&bad))return 1;
        bad=v;bad.bits_per_pixel=8;if(valid_layout(&f,&bad))return 1;
        struct fb_fix_screeninfo shortbuf=f;shortbuf.smem_len=1;if(valid_layout(&shortbuf,&v))return 1;
    }
    puts("PASS: RGB565/RGB888/XRGB8888/BGRA8888 pixels, offsets, padding, bounds and rejected layouts; no device access");
    return 0;
}

int main(int argc,char **argv)
{
    if (argc>=2 && !strcmp(argv[1],"--self-test") && argc<=3) return self_test(argc==3?argv[2]:NULL);
#ifdef GA36_SPLASH
    if (argc!=1) return 64;
    struct fb_var_screeninfo v;
    struct fb_fix_screeninfo f;
    int fd=-1;
    for(int i=0;i<30 && fd<0;i++) {
        fd=open("/dev/fb0",O_RDWR|O_CLOEXEC);
        if(fd<0) nanosleep(&(struct timespec){0,50000000},NULL);
    }
    if(fd<0 || ioctl(fd,FBIOGET_FSCREENINFO,&f) ||
       ioctl(fd,FBIOGET_VSCREENINFO,&v) || !valid_layout(&f,&v)) return 1;
    unsigned char *mem=mmap(NULL,f.smem_len,PROT_READ|PROT_WRITE,MAP_SHARED,fd,0);
    if(mem==MAP_FAILED) return 1;
    draw(mem,&f,&v);
    munmap(mem,f.smem_len);
    close(fd);
    return 0;
#else
    if (argc!=3 || strcmp(argv[1],"--duration")) {fprintf(stderr,"Usage: ga36-screen-test --duration 10..120 | --self-test [preview.ppm]\n");return 64;}
    char *end=NULL;long duration=strtol(argv[2],&end,10);
    if (!end || *end || duration<10 || duration>120) return 64;
    int fd=-1,tty=-1,mode=KD_TEXT,activated=0,graphics=0,result=1;
    unsigned char *mapped=MAP_FAILED,*saved=NULL;
    struct fb_fix_screeninfo f={0};struct fb_var_screeninfo v={0};struct vt_stat vt={0};struct stat st;
    struct sigaction action={0};action.sa_handler=stop_test;sigemptyset(&action.sa_mask);
    sigaction(SIGTERM,&action,NULL);sigaction(SIGINT,&action,NULL);sigaction(SIGHUP,&action,NULL);
    fd=open("/dev/fb0",O_RDWR|O_CLOEXEC);
    if (fd<0 || fstat(fd,&st) || !S_ISCHR(st.st_mode) || ioctl(fd,FBIOGET_FSCREENINFO,&f) ||
        ioctl(fd,FBIOGET_VSCREENINFO,&v)) goto done;
    if (strncmp(f.id,"sun4i-drmdrmfb",sizeof(f.id)) || !valid_layout(&f,&v)) {
        fprintf(stderr,"Unsupported framebuffer layout; no pixels written\n");goto done;
    }
    tty=open("/dev/tty8",O_RDWR|O_NOCTTY|O_CLOEXEC);
    if (tty<0 || ioctl(tty,VT_GETSTATE,&vt) || ioctl(tty,KDGETMODE,&mode)) goto done;
    if (ioctl(tty,VT_ACTIVATE,8)) goto done;
    activated=1;
    if (ioctl(tty,VT_WAITACTIVE,8) || ioctl(tty,KDSETMODE,KD_GRAPHICS)) goto done;
    graphics=1;
    mapped=mmap(NULL,f.smem_len,PROT_READ|PROT_WRITE,MAP_SHARED,fd,0);
    if (mapped==MAP_FAILED) goto done;
    saved=malloc(f.smem_len);if (!saved) goto done;
    memcpy(saved,mapped,f.smem_len);
    printf("{\"event\":\"visual-test-start\",\"fb\":\"/dev/fb0\",\"width\":%u,\"height\":%u,\"bpp\":%u,\"stride\":%u,\"seconds\":%ld}\n",v.xres,v.yres,v.bits_per_pixel,f.line_length,duration);fflush(stdout);
    draw(mapped,&f,&v);
    for (long i=0;i<duration && !stopped;i++) {struct timespec delay={1,0};nanosleep(&delay,NULL);}
    result=0;
done:
    if (result) fprintf(stderr,"visual-test failed (errno=%d); inspect framebuffer/VT availability\n",errno);
    if (saved) {memcpy(mapped,saved,f.smem_len);free(saved);}
    if (mapped!=MAP_FAILED) munmap(mapped,f.smem_len);
    if (graphics && ioctl(tty,KDSETMODE,mode)) {perror("restore KD mode");result=1;}
    if (activated && ioctl(tty,VT_ACTIVATE,vt.v_active)) {perror("restore VT");result=1;}
    if (tty>=0) close(tty);
    if (fd>=0) close(fd);
    printf("{\"event\":\"visual-test-end\",\"result\":%d,\"interrupted\":%d}\n",result,(int)stopped);
    return result;
#endif
}
