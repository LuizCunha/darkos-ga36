/* Original 320 x 240 pixel art, doubled on the GA36 panel. */
static const char font[]="dArkOSG36v08BET.294";
static const unsigned char glyph[][7]={
 {1,1,15,17,17,17,15},{14,17,17,31,17,17,17},{0,0,22,25,16,16,16},
 {16,16,17,18,28,18,17},{14,17,17,17,17,17,14},{15,16,16,14,1,1,30},
 {14,17,16,23,17,17,14},{30,1,1,14,1,1,30},{14,16,16,30,17,17,14},
 {0,0,17,17,17,10,4},{14,17,19,21,25,17,14},{14,17,17,14,17,17,14},
 {30,17,17,30,17,17,30},{31,16,16,30,16,16,31},{31,4,4,4,4,4,4},
 {0,0,0,0,0,6,6},{14,17,1,2,4,8,31},{14,17,17,15,1,1,14},{2,6,10,18,31,2,2}
};
static int label(int x,int y,int top,int scale,const char *s)
{
    int n=strlen(s);
    x-=160-(6*n-1)*scale/2;
    y-=top;
    if(x<0 || y<0 || y>=7*scale || x>=6*n*scale) return 0;
    const char *p=strchr(font,s[x/(6*scale)]);
    return p && (glyph[p-font][y/scale] & (32>>(x/scale%6+1)));
}
static void rgb_at(unsigned u,unsigned v,unsigned *r,unsigned *g,unsigned *b)
{
    int x=u/2,y=v/2,dx=x-160,dy=y-89;
    unsigned c=0x080d20;
    if(y<131){
        c=0x090d23+(y/5)*0x010103;
        unsigned seed=(x*3253u+y*8527u)^(x*y*391u);
        if(seed%449==0) c=0x9abbea;
        if(dx*dx+dy*dy<46*46 && (y<83 || y%6>1))
            c=0xffcf60-(y-43)*0x000202;
        int ridge=106-abs(x%90-45)/2+(x%7)/3;
        if(y>ridge)c=0x453676;
        if(y>114-abs((x+11)%124-62)/2)c=0x221e48;
        if(y>127-abs(dx)/4+abs((x%32)-16)/2)c=0x080d20;
    }
    if(label(x,y,115,6,"dArkOS"))c=x<197?0xf5f8ff:0x53efd3;
    if(label(x,y,174,2,"GA36"))c=0x53efd3;
    if(y==181 && abs(dx)>35 && abs(dx)<95)c=0x28536b;
    if(label(x,y,214,1,"v0.9 BETA 4"))c=0xb1bfd5;
    *r=c>>16; *g=(c>>8)&255; *b=c&255;
}
