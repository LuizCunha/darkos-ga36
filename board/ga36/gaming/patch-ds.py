from pathlib import Path
import shutil
p=Path('src/libretro/libretro.cpp')
s=p.read_text()
def change(old,new):
    global s
    assert s.count(old)==1,old
    s=s.replace(old,new)
change('static uint32_t frameIndex;', 'static uint32_t frameIndex;\n#include "ga36-ds.h"')
change('    check_variables(true);','''    check_variables(true);
    ds_setup();''')
change('    NDS_DeInit();','''    environ_cb(62,NULL);
    NDS_DeInit();''')
change('   var.key = "desmume_cpu_mode";','''   const char *threads = getenv("GA36_DS_THREADS");
   if(threads && threads[0]>='1' && threads[0]<='4' && !threads[1])
      CommonSettings.num_cores = threads[0]-'0';
   var.key = "desmume_cpu_mode";''')
change('   var.key = "desmume_screens_layout";','''   if(getenv("GA36_DS_JIT32")) CommonSettings.jit_max_block_size = 32;
   if(getenv("GA36_DS_SAFEJIT")) CommonSettings.jit_max_block_size = 12;
   var.key = "desmume_screens_layout";''')
change('   bool skipped = frameIndex <= frameSkip;', '   bool skipped = ds_skip();')
change('   frameIndex = skipped ? frameIndex : 0;', '   frameIndex = 0;\n   ds_stats(skipped);')
change('   NDS_exec();','''   const uint64_t startExec=ds_now(),startCpu=ds_cpu_now();
   NDS_exec();
   ds_cpu_us+=ds_cpu_now()-startCpu;
   ds_exec_us+=ds_now()-startExec;''')
change('   video_cb(skipped ?', '''   const uint64_t startVideo=ds_now();
   video_cb(skipped ?''')
change('   ds_stats(skipped);','''   ds_video_us+=ds_now()-startVideo;
   ds_stats(skipped);''')
change('   info->geometry.max_height   = layout.height;', '''   info->geometry.max_height = quick_switch_enable && layout.height<=2*GPU_LR_FRAMEBUFFER_NATIVE_HEIGHT+NDS_MAX_SCREEN_GAP ?
      2*GPU_LR_FRAMEBUFFER_NATIVE_HEIGHT+NDS_MAX_SCREEN_GAP : layout.height;''')
change('   poll_cb();\n   get_layout_params(current_layout, screen_buf, &layout);', '''   poll_cb();
   static bool heldLayout=false,heldSwap=false;
   bool mode=input_cb(0,RETRO_DEVICE_JOYPAD,0,RETRO_DEVICE_ID_JOYPAD_L2);
   bool swap=input_cb(0,RETRO_DEVICE_JOYPAD,0,RETRO_DEVICE_ID_JOYPAD_R3);
   bool simple=quick_switch_enable && (current_layout==LAYOUT_TOP_ONLY || current_layout==LAYOUT_BOTTOM_ONLY ||
                   current_layout==LAYOUT_TOP_BOTTOM || current_layout==LAYOUT_BOTTOM_TOP);
   if(simple && ((mode && !heldLayout) || (swap && !heldSwap))) {
       bool both=current_layout==LAYOUT_TOP_BOTTOM || current_layout==LAYOUT_BOTTOM_TOP;
       bool bottom=current_layout==LAYOUT_BOTTOM_ONLY || current_layout==LAYOUT_BOTTOM_TOP;
       if(mode && !heldLayout) both=!both;
       if(swap && !heldSwap) bottom=!bottom;
       current_layout=both ? (bottom?LAYOUT_BOTTOM_TOP:LAYOUT_TOP_BOTTOM) :
                             (bottom?LAYOUT_BOTTOM_ONLY:LAYOUT_TOP_ONLY);
       retro_system_av_info av={};
       retro_get_system_av_info(&av);
       av.geometry.aspect_ratio=float(av.geometry.base_width)/av.geometry.base_height;
       environ_cb(RETRO_ENVIRONMENT_SET_GEOMETRY,&av.geometry);
       fprintf(stderr,"GA36 layout both=%d bottom=%d\\n",both,bottom);
   }
   heldLayout=mode;
   heldSwap=swap;
   get_layout_params(current_layout, screen_buf, &layout);''')
change('&& quick_switch_enable && delay_timer == 0','&& quick_switch_enable && !simple && delay_timer == 0')
change('input_cb(0, RETRO_DEVICE_JOYPAD, 0, RETRO_DEVICE_ID_JOYPAD_L2) //Lid','(!simple && mode) // Lid outside quick switch')
change('"Lid Close/Open"','"One or two screens (quick switch)"')
p.write_text(s)
p=Path('src/rasterize.cpp')
s=p.read_text()
s="""#include <stdint.h>
#include <time.h>
extern uint64_t ga36_render_us;
struct Ga36RasterTimer {
    static uint64_t now() {
        timespec t={};
        clock_gettime(CLOCK_MONOTONIC,&t);
        return uint64_t(t.tv_sec)*1000000+t.tv_nsec/1000;
    }
    uint64_t start;
    Ga36RasterTimer():start(now()){}
    ~Ga36RasterTimer(){ga36_render_us+=now()-start;}
};
"""+s
for func in ('Render(const GFX3D &engine)','RenderFinish()'):
    key='SoftRasterizerRenderer::'+func+'\n{'
    change(key,key+'\n    Ga36RasterTimer timer;')
assert s.count('(left->Y & SLI_MASK)')==2
p.write_text(s.replace('(left->Y & SLI_MASK)','(SLI_MASK==2 ? (left->Y % 3) : (left->Y & SLI_MASK))'))
shutil.copyfile(Path(__file__).with_name('ga36-ds.h'),'src/libretro/ga36-ds.h')
