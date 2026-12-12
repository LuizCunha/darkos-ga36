from pathlib import Path
import json,re,statistics,collections
b=Path('/mnt/c/Users/Luiz Henrique/Documents/Codex/2026-12-08/referenced-chatgpt-conversation-this-is-an/outputs/performance-round2-20261211')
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
 reports.append(report)
summary={'sessions':reports,'note':'CPU is process utime+stime delta, 100%=one core. No measured frame times. Interrupted logs may be incomplete.'}
(b/'performance-summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
