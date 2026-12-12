import pathlib,subprocess,re
out=pathlib.Path('/out')
rom=out/'probe.bin';rom.write_bytes(b'local test, no game data')
for name,profile in [('baseline',None),('mgba-log','mgba-log'),('mgba-sync','mgba-sync'),('sync-audio','sync-audio')]:
 cfg=out/(name+'.cfg')
 cfg.write_text('video_driver = "null"\naudio_driver = "null"\ninput_driver = "null"\ninput_joypad_driver = "null"\nconfig_save_on_exit = "true"\nvideo_vsync = "true"\naudio_sync = "true"\nlibretro_log_level = "0"\n')
 cmd=['/usr/bin/retroarch','--config',str(cfg),'--verbose','--max-frames','3','-L','/out/log-probe.so',str(rom)]
 if profile:cmd+=['--appendconfig','/etc/retroarch/ga36/'+profile+'.cfg']
 result=subprocess.run(cmd,capture_output=True,text=True,errors="replace",timeout=30)
 log=result.stdout+result.stderr;(out/(name+'.log')).write_text(log)
 assert result.returncode==0,log
 assert 'GA36_PROBE_WARN' in log and 'GA36_PROBE_ERROR' in log
 assert ('GA36_PROBE_INFO' in log)==(name in ('baseline','sync-audio'))
 settings=dict(re.findall(r'^(\w+) = "([^"]*)"',cfg.read_text(),re.M))
 assert settings['video_vsync']==('false' if name in ('mgba-sync','sync-audio') else 'true')
 assert settings['audio_sync']=='true'
 print('PASS real ARM RetroArch:',name,'core INFO filtered' if name.startswith('mgba') else 'core INFO present','vsync='+settings['video_vsync'])
