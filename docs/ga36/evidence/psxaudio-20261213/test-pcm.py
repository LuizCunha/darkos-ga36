from pathlib import Path
import tempfile,subprocess as sp,json
b=Path('/home/lcunha/ga36-build/psxaudio-20261213')
root=b.parent/'sync-image-20261212/image-debian-k76eoi5j/root'
with tempfile.TemporaryDirectory(dir=b) as t:
 d=Path(t)
 (d/'mock.c').write_text("""
 #include <errno.h>
 long snd_pcm_writei(void *p,const void *b,unsigned long n){return n?42:-EPIPE;}
 int snd_pcm_recover(void *p,int err,int silent){return err==-EPIPE?0:err;}
 """)
 (d/'test.c').write_text("""
 #include <errno.h>
 #include <assert.h>
 long snd_pcm_writei(void *,const void *,unsigned long);
 int snd_pcm_recover(void *,int,int);
 int main(void){
 assert(snd_pcm_writei(0,0,1)==42);
 assert(snd_pcm_writei(0,0,0)==-EPIPE);
 assert(snd_pcm_recover(0,-EPIPE,0)==0);
 assert(snd_pcm_recover(0,-EINVAL,0)==-EINVAL);
 }
 """)
 cc='arm-linux-gnueabihf-gcc'
 sp.run([cc,'-shared','-fPIC','mock.c','-o','mock.so'],cwd=d,check=True)
 sp.run([cc,'test.c','./mock.so','-o','test'],cwd=d,check=True)
 sp.run(['qemu-arm-static','-L',root,'-E','LD_PRELOAD='+str(b/'ga36-psx-audio.so'),'-E','GA36_PCM_REPORT=pcm.json','./test'],cwd=d,check=True)
 result=json.loads((d/'pcm.json').read_text())
 print(result)
 assert result==dict(writes=2,write_epipe=1,recoveries=2,recover_epipe=1,recovery_failures=1)
