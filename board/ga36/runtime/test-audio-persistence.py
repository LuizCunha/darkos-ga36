import runpy,unittest,tempfile,pathlib,contextlib,io
from unittest.mock import patch
m=runpy.run_path('/usr/local/bin/ga36-audio');main=m['main'];g=main.__globals__
class AudioPersistence(unittest.TestCase):
    def test_output_read_only(self):
        for value,want in [('on','speaker'),('off','headphones')]:
            calls=[]
            def mix(*a):calls.append(a);return '[35%] [on]' if a[0]=='sget' else ': values='+value
            out=io.StringIO()
            with patch.dict(g,amixer=mix),contextlib.redirect_stdout(out):main(['output'])
            self.assertEqual(out.getvalue().strip(),want)
            self.assertTrue(all(a[0] in ['sget','cget'] for a in calls))
    def test_store_and_restore_without_default_reset(self):
        with tempfile.TemporaryDirectory() as d:
            state=pathlib.Path(d)/'audio.state';calls=[]
            payload='volume=35; speaker=off'
            def mix(*a):return '[35%] [on]' if a[0]=='sget' else ': values=off'
            def command(args,**kw):
                calls.append(args)
                if args[0]=='alsactl' and 'store' in args:pathlib.Path(args[2]).write_text(payload)
            with patch.dict(g,amixer=mix,STATE=state),patch('subprocess.run',side_effect=command):main(['store'])
            self.assertEqual(state.read_text(),payload);self.assertFalse(state.with_suffix('.tmp').exists())
            with patch.dict(g,amixer=mix,STATE=state),patch('subprocess.run',side_effect=command),contextlib.redirect_stdout(io.StringIO()):main(['initialize'])
            self.assertIn(['alsactl','-I','-f',str(state),'restore','GA36mbAudio'],calls)
    def test_store_failure_keeps_previous_state(self):
        with tempfile.TemporaryDirectory() as d:
            state=pathlib.Path(d)/'audio.state';state.write_text('old state')
            with patch.dict(g,amixer=lambda *a:'',STATE=state),patch('subprocess.run',side_effect=OSError('failure')):
                with self.assertRaises(OSError):main(['store'])
            self.assertEqual(state.read_text(),'old state')
unittest.main()
