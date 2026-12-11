#include <stdio.h>
#include <SDL.h>
#include <GLES/gl.h>
int main(void) {
 if(SDL_Init(SDL_INIT_VIDEO)!=0){fprintf(stderr,"SDL init: %s\n",SDL_GetError());return 1;}
 SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK,SDL_GL_CONTEXT_PROFILE_ES);
 SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION,1);
 SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION,0);
 SDL_GL_SetAttribute(SDL_GL_RED_SIZE,8); SDL_GL_SetAttribute(SDL_GL_GREEN_SIZE,8);
 SDL_GL_SetAttribute(SDL_GL_BLUE_SIZE,8); SDL_GL_SetAttribute(SDL_GL_DEPTH_SIZE,24);
 SDL_GL_SetAttribute(SDL_GL_DOUBLEBUFFER,1);
 SDL_Window *w=SDL_CreateWindow("probe",0,0,640,480,SDL_WINDOW_OPENGL);
 if(!w){fprintf(stderr,"SDL window: %s\n",SDL_GetError());return 2;}
 SDL_GLContext c=SDL_GL_CreateContext(w);
 if(!c){fprintf(stderr,"SDL context: %s\n",SDL_GetError());return 3;}
 if(SDL_GL_MakeCurrent(w,c)!=0){fprintf(stderr,"SDL current: %s\n",SDL_GetError());return 4;}
 const GLubyte *v=glGetString(GL_VERSION),*r=glGetString(GL_RENDERER);
 fprintf(stderr,"GL version=%s renderer=%s error=%x\n",v?v:(const GLubyte*)"NULL",r?r:(const GLubyte*)"NULL",glGetError());
 SDL_GL_DeleteContext(c);SDL_DestroyWindow(w);SDL_Quit();return v&&r?0:5;
}
