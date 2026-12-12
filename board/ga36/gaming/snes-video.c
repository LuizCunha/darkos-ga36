/* Link to the unmodified core with --no-as-needed. All other entry points
 * are resolved through its DT_NEEDED dependency. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
typedef void (*refresh_fn)(const void *,unsigned,unsigned,size_t);
extern void ga36_frame(int duplicate);
static refresh_fn downstream;
static void observe(const void *data,unsigned w,unsigned h,size_t pitch){
    ga36_frame(data==NULL);
    downstream(data,w,h,pitch);
}
void retro_set_video_refresh(refresh_fn fn){
    void (*install)(refresh_fn)=dlsym(RTLD_NEXT,"retro_set_video_refresh");
    if(!install)abort();
    downstream=fn;
    install(fn?observe:NULL);
}
