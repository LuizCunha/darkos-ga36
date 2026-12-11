#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdlib.h>
#include <string.h>
#include <SDL.h>
#include <GLES/gl.h>
static int mode(const char *value){const char *m=getenv("GA36_TEST_FAULT");return m&&strcmp(m,value)==0;}
SDL_GLContext SDL_GL_CreateContext(SDL_Window *w){
 if(mode("create")){SDL_SetError("GA36 injected create failure");return NULL;}
 SDL_GLContext (*f)(SDL_Window*)=dlsym(RTLD_NEXT,"SDL_GL_CreateContext");return f(w);
}
int SDL_GL_MakeCurrent(SDL_Window *w,SDL_GLContext c){
 if(mode("current"))return SDL_SetError("GA36 injected make-current failure");
 int (*f)(SDL_Window*,SDL_GLContext)=dlsym(RTLD_NEXT,"SDL_GL_MakeCurrent");return f(w,c);
}
const GLubyte *glGetString(GLenum n){
 if(mode("query"))return NULL;
 const GLubyte *(*f)(GLenum)=dlsym(RTLD_NEXT,"glGetString");return f(n);
}
