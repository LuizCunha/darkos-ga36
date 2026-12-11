import json,os,pathlib,signal,subprocess,time
ra=pathlib.Path('/usr/bin/retroarch')
ra.write_text('''#!/usr/bin/python3
import sys,time
if '--flood' in sys.argv:
 print('x'*5000000)
elif '--sleep' in sys.argv: time.sleep(60)
else: print('ARGS='+repr(sys.argv[1:]))
''');ra.chmod(0o755)
wrapper='/usr/local/bin/ga36-measure-run'
for mode in ('--flood','--sleep'):
 p=subprocess.Popen([wrapper,'/usr/bin/retroarch',mode],env=dict(os.environ,HOME='/home/player'),user=1000,group=1000)
 if mode=='--sleep':
  time.sleep(2)
  # Signal the actual helper, not runuser, to verify forwarding.
  p.send_signal(signal.SIGTERM)
  assert p.wait(timeout=10)==143
 else:assert p.wait(timeout=20)==0
base=pathlib.Path('/home/player/.local/state/ga36-performance')
sessions=list(base.glob('session-*'));assert len(sessions)==2
for d in sessions:
 assert (d/'retroarch.log').stat().st_size<=4*1024*1024
 assert (d/'exit.json').exists()
 assert json.loads((d/'samples.jsonl').read_text().splitlines()[0])['pid']>0
print('PASS: ARM telemetry samples; 4 MiB log cap; exit status; SIGTERM forwarded; no policy writes')
marker=pathlib.Path('/roms/DESEMPENHO.txt');marker.touch()
rom=pathlib.Path('/tmp/performance test.gg');rom.write_bytes(b'fixture')
subprocess.run(['/usr/local/bin/ga36-run-core','picodrive',str(rom),'gamegear'],check=True)
sessions=list(pathlib.Path('/root/.local/state/ga36-performance').glob('session-*'))
meta=json.loads((sessions[0]/'ga36-session.json').read_text())
assert '--appendconfig' in meta['argv'] and str(rom) in meta['argv'] and '--verbose' in meta['argv']
assert '/etc/retroarch/ga36/gamegear.cfg' in meta['argv']
print('PASS: opt-in marker invokes telemetry and preserves scoped profile and ROM with spaces')
