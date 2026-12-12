from pathlib import Path
import json,re,statistics,collections
b=Path('/mnt/c/Users/Luiz Henrique/Documents/Codex/2026-12-08/referenced-chatgpt-conversation-this-is-an/outputs/sync-ac-20261212')
reports=[]
for p in sorted((b/'extracted/ga36-performance').glob('session-*')):
 meta=json.loads((p/'ga36-session.json').read_text());samples=[];bad=0
 for line in (p/'samples.jsonl').read_text(errors='replace').splitlines():
  try:samples.append(json.loads(line))
  except (ValueError,TypeError):bad+=1
 log=(p/'retroarch.log').read_bytes();text=log.decode('utf-8',errors='replace')
 def vals(suffix):return [float(v) for s in samples for k,v in s.items() if k.endswith(suffix)]
 cpu=[]
 for a,z in zip(samples,samples[1:]):
  def ticks(s):
   fields=s[f"/proc/{s['pid']}/stat"].rsplit(')',1)[1].split()
   return int(fields[11])+int(fields[12])
  if a['pid']!=z['pid']:continue
  delta=z['elapsed_monotonic']-a['elapsed_monotonic']
  if delta>0:cpu.append(100*(ticks(z)-ticks(a))/meta['clock_ticks']/delta)
 def rng(v):return {'min':min(v),'median':statistics.median(v),'max':max(v)} if v else None
 lines=text.splitlines();counts=collections.Counter(x for x in lines if 'GBA DMA:' in x)
 report={'session':p.name,'core':next(x for x in meta['argv'] if x.endswith('_libretro.so')),
 'samples':len(samples),'invalid_sample_lines':bad,'sample_duration_seconds':round(samples[-1]['elapsed_monotonic']-samples[0]['elapsed_monotonic'],2) if samples else 0,
 'process_cpu_percent_one_core_100':rng(cpu),'cpu_khz':rng(vals('scaling_cur_freq')),
 'gpu_hz':rng(vals('/cur_freq')),'temperature_millicelsius':rng(vals('/temp')),
 'governors':sorted({v for s in samples for k,v in s.items() if k.endswith('scaling_governor')}),
 'refresh_lines':[x for x in lines if '[DRM]: Mode' in x],
 'renderer_lines':[x for x in lines if 'Vendor:' in x],
 'log_bytes':len(log),'nul_bytes':log.count(b'\0'),'gba_dma_log_lines':sum(counts.values()),
 'exit':json.loads((p/'exit.json').read_text()) if (p/'exit.json').exists() else None}
 argv=meta['argv']
 profile=Path(argv[argv.index('--appendconfig')+1]).name if '--appendconfig' in argv else None
 core=Path(report['core']).name
 mode={('mgba_libretro.so','mgba-sync.cfg'):'A',('mgba_libretro.so','mgba-log.cfg'):'B',
       ('snes9x2005_libretro.so','sync-audio.cfg'):'A',('snes9x2005_libretro.so',None):'B'}.get((core,profile),'unknown')
 report.update(mode=mode,profile=profile,game=Path(argv[argv.index('-L')+2]).name,
               timing=[x for x in lines if re.search('Geometry:|Content ran|underrun|overrun|xrun|audio input rate|frame time|monitor refresh|Estimated|missed frames|Buffer size|synchronous audio',x,re.I)])
 if (core,profile) in [('mgba_libretro.so','mgba-sync-thread.cfg'),('snes9x2005_libretro.so','sync-audio-thread.cfg')]:
  report['mode']='C'
 report['threaded_stats']=[x for x in lines if 'Threaded video stats' in x or 'Starting threaded video' in x]
 if (p/'flips.json').exists() and (p/'flips.json').stat().st_size:
  f=json.loads((p/'flips.json').read_text())
  h=f['intervals_ms_100plus'];n=sum(h)
  assert len(h)==101 and n==max(0,f['accepted']-1)
  report['flips']=f
  if n and f['span_ns']:
   f.update(requests_per_second=round(n*1e9/f['span_ns'],3),long_pct=round(100*sum(h[27:])/n,3),short_pct=round(100*sum(h[:9])/n,3))
   print(report['mode'],core,p.name,n,f['failed'],f['requests_per_second'],f['long_pct'],f['short_pct'],sorted(enumerate(h),key=lambda x:-x[1])[:6])
 print(profile,report['game'],report['sample_duration_seconds'],report['exit'],report['process_cpu_percent_one_core_100'],report['timing'][-1:])
 reports.append(report)
summary={'sessions':reports,'note':'CPU 100%=one core. Successful DRM requests, not scanout. Rounded intervals >=27ms and <=8ms are descriptive thresholds. Bin 100 includes longer intervals.'}
(b/'performance-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
