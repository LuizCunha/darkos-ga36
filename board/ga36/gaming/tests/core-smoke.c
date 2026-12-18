#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#include <stdint.h>
#include <dlfcn.h>
#include "libretro.h"
static unsigned video_frames, audio_frames, last_width, last_height;
static struct {char key[128],value[128];} options[128];
static unsigned option_count;
static const char *directory="/tmp";
static bool environment(unsigned command,void *data){
 switch(command){
 case RETRO_ENVIRONMENT_GET_CAN_DUPE: *(bool*)data=true;return true;
 case RETRO_ENVIRONMENT_GET_SYSTEM_DIRECTORY:
 case RETRO_ENVIRONMENT_GET_SAVE_DIRECTORY: *(const char**)data=directory;return true;
 case RETRO_ENVIRONMENT_SET_PIXEL_FORMAT:return *(enum retro_pixel_format*)data<=RETRO_PIXEL_FORMAT_RGB565;
 case RETRO_ENVIRONMENT_GET_CORE_OPTIONS_VERSION:*(unsigned*)data=0;return true;
 case RETRO_ENVIRONMENT_SET_VARIABLES:{
  const struct retro_variable *v=data;option_count=0;
  for(;v->key && option_count<128;v++){
   const char *start=strstr(v->value,"; ");if(!start)continue;start+=2;
   size_t length=strcspn(start,"|");if(length>=128)length=127;
   snprintf(options[option_count].key,128,"%s",v->key);
   memcpy(options[option_count].value,start,length);options[option_count].value[length]=0;option_count++;
  }return true;
 }
 case RETRO_ENVIRONMENT_GET_VARIABLE:{
  struct retro_variable *v=data;
#ifdef GA36_LAYOUT_TEST
  if(!strcmp(v->key,"desmume_screens_layout")){v->value="quick switch";return true;}
#endif
  for(unsigned i=0;i<option_count;i++)if(!strcmp(v->key,options[i].key)){v->value=options[i].value;return true;}
  v->value=NULL;return false;
 }
 case RETRO_ENVIRONMENT_GET_VARIABLE_UPDATE:*(bool*)data=false;return true;
 case RETRO_ENVIRONMENT_GET_LANGUAGE:*(unsigned*)data=RETRO_LANGUAGE_PORTUGUESE_BRAZIL;return true;
 case RETRO_ENVIRONMENT_GET_INPUT_BITMASKS:return true;
 case RETRO_ENVIRONMENT_GET_AUDIO_VIDEO_ENABLE:*(int*)data=3;return true;
 case RETRO_ENVIRONMENT_SET_INPUT_DESCRIPTORS:
 case RETRO_ENVIRONMENT_SET_CONTROLLER_INFO:
 case RETRO_ENVIRONMENT_SET_SUPPORT_NO_GAME:
 case RETRO_ENVIRONMENT_SET_GEOMETRY:
 case RETRO_ENVIRONMENT_SET_SYSTEM_AV_INFO:return true;
 default:return false;
 }
}
static void video(const void *data,unsigned width,unsigned height,size_t pitch){
 if(data && width && height && pitch){video_frames++;last_width=width;last_height=height;}
}
static void sample(int16_t left,int16_t right){(void)left;(void)right;audio_frames++;}
static size_t batch(const int16_t *data,size_t count){if(data)audio_frames+=(unsigned)count;return count;}
static void poll_input(void){}
static int16_t input(unsigned port,unsigned device,unsigned index,unsigned id){(void)port;(void)device;(void)index;(void)id;
#ifdef GA36_LAYOUT_TEST
 if(device==RETRO_DEVICE_JOYPAD && id==RETRO_DEVICE_ID_JOYPAD_L2)return video_frames==3 || video_frames==4 || video_frames==12;
 if(device==RETRO_DEVICE_JOYPAD && id==RETRO_DEVICE_ID_JOYPAD_R3)return video_frames==8;
#endif
 return 0;}
#define LOAD(name) __typeof__(&name) fn_##name=(__typeof__(&name))dlsym(handle,#name); if(!fn_##name){fprintf(stderr,"Missing %s\n",#name);return 2;}
int main(int argc,char **argv){
 if(argc!=4)return 64;
 void *handle=dlopen(argv[1],RTLD_NOW|RTLD_LOCAL);if(!handle){fprintf(stderr,"%s\n",dlerror());return 1;}
 LOAD(retro_set_environment);LOAD(retro_set_video_refresh);LOAD(retro_set_audio_sample);LOAD(retro_set_audio_sample_batch);
 LOAD(retro_set_input_poll);LOAD(retro_set_input_state);LOAD(retro_init);LOAD(retro_get_system_info);LOAD(retro_get_system_av_info);
 LOAD(retro_load_game);LOAD(retro_run);LOAD(retro_serialize_size);LOAD(retro_serialize);LOAD(retro_unserialize);LOAD(retro_unload_game);LOAD(retro_deinit);
 fn_retro_set_environment(environment);fn_retro_set_video_refresh(video);fn_retro_set_audio_sample(sample);fn_retro_set_audio_sample_batch(batch);
 fn_retro_set_input_poll(poll_input);fn_retro_set_input_state(input);fn_retro_init();
 struct retro_system_info info={0};fn_retro_get_system_info(&info);
 if(!info.valid_extensions || !strstr(info.valid_extensions,argv[3])){fprintf(stderr,"Extension not advertised\n");return 3;}
 FILE *f=fopen(argv[2],"rb");if(!f)return 4;fseek(f,0,SEEK_END);long size=ftell(f);rewind(f);
 void *rom=malloc(size);if(!rom || fread(rom,1,size,f)!=(size_t)size)return 5;fclose(f);
 struct retro_game_info game={argv[2],rom,(size_t)size,NULL};
 if(!fn_retro_load_game(&game)){fprintf(stderr,"Load failed\n");return 6;}
 struct retro_system_av_info av={0};fn_retro_get_system_av_info(&av);
#ifdef GA36_LAYOUT_TEST
 for(unsigned i=0;i<18;i++){
    fn_retro_run();
    printf("layout %u %ux%u\n",i,last_width,last_height);
    if(last_height!=((i>=3 && i<12)?384:192))return 8;
 }
 fn_retro_unload_game();fn_retro_deinit();return 0;
#endif
 for(unsigned i=0;i<120;i++)fn_retro_run();
 size_t bytes=fn_retro_serialize_size();void *state=malloc(bytes);bool saved=bytes && state && fn_retro_serialize(state,bytes);
 for(unsigned i=0;i<5;i++)fn_retro_run();
 bool restored=saved && fn_retro_unserialize(state,bytes);
 printf("{\"core\":\"%s\",\"version\":\"%s\",\"extension\":\"%s\",\"video_frames\":%u,\"audio_frames\":%u,\"width\":%u,\"height\":%u,\"fps\":%.3f,\"state_bytes\":%zu,\"state_roundtrip\":%s}\n",info.library_name,info.library_version,argv[3],video_frames,audio_frames,last_width,last_height,av.timing.fps,bytes,restored?"true":"false");
 bool ok=video_frames>0 && audio_frames>0 && restored;
 fn_retro_unload_game();fn_retro_deinit();free(state);free(rom);dlclose(handle);return ok?0:7;
}
