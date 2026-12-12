/* Local test program: no game assets. Exercises the libretro log callback. */
#include "libretro.h"
#include <string.h>
static retro_environment_t env;
static retro_video_refresh_t video;
static retro_log_printf_t logger;
void retro_set_environment(retro_environment_t cb){env=cb;}
void retro_set_video_refresh(retro_video_refresh_t cb){video=cb;}
void retro_set_audio_sample(retro_audio_sample_t cb){(void)cb;}
void retro_set_audio_sample_batch(retro_audio_sample_batch_t cb){(void)cb;}
void retro_set_input_poll(retro_input_poll_t cb){(void)cb;}
void retro_set_input_state(retro_input_state_t cb){(void)cb;}
void retro_init(void){struct retro_log_callback cb;if(env(RETRO_ENVIRONMENT_GET_LOG_INTERFACE,&cb))logger=cb.log;}
void retro_deinit(void){}
unsigned retro_api_version(void){return RETRO_API_VERSION;}
void retro_get_system_info(struct retro_system_info *s){memset(s,0,sizeof(*s));s->library_name="GA36 log probe";s->library_version="1";s->valid_extensions="bin";}
void retro_get_system_av_info(struct retro_system_av_info *s){memset(s,0,sizeof(*s));s->geometry.base_width=s->geometry.max_width=16;s->geometry.base_height=s->geometry.max_height=16;s->timing.fps=60;s->timing.sample_rate=48000;}
void retro_set_controller_port_device(unsigned port,unsigned device){(void)port;(void)device;}
bool retro_load_game(const struct retro_game_info *g){(void)g;return true;}
bool retro_load_game_special(unsigned type,const struct retro_game_info *g,size_t n){(void)type;(void)g;(void)n;return false;}
void retro_unload_game(void){}
void retro_reset(void){}
void retro_run(void){static unsigned short pixels[256];if(logger){logger(RETRO_LOG_INFO,"GA36_PROBE_INFO\n");logger(RETRO_LOG_WARN,"GA36_PROBE_WARN\n");logger(RETRO_LOG_ERROR,"GA36_PROBE_ERROR\n");}video(pixels,16,16,32);}
size_t retro_serialize_size(void){return 0;}
bool retro_serialize(void *d,size_t n){(void)d;(void)n;return false;}
bool retro_unserialize(const void *d,size_t n){(void)d;(void)n;return false;}
void retro_cheat_reset(void){}
void retro_cheat_set(unsigned i,bool enabled,const char *code){(void)i;(void)enabled;(void)code;}
unsigned retro_get_region(void){return RETRO_REGION_NTSC;}
void *retro_get_memory_data(unsigned id){(void)id;return 0;}
size_t retro_get_memory_size(unsigned id){(void)id;return 0;}
