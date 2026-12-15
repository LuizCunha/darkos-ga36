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
change('   var.key = "desmume_screens_layout";','''   if(getenv("GA36_DS_SAFEJIT")) CommonSettings.jit_max_block_size = 12;
   var.key = "desmume_screens_layout";''')
change('   bool skipped = frameIndex <= frameSkip;', '   bool skipped = ds_skip();')
change('   frameIndex = skipped ? frameIndex : 0;', '   frameIndex = 0;\n   ds_stats(skipped);')
p.write_text(s)
p=Path('src/rasterize.cpp')
s=p.read_text()
assert s.count('(left->Y & SLI_MASK)')==2
p.write_text(s.replace('(left->Y & SLI_MASK)','(SLI_MASK==2 ? (left->Y % 3) : (left->Y & SLI_MASK))'))
shutil.copyfile(Path(__file__).with_name('ga36-ds.h'),'src/libretro/ga36-ds.h')
