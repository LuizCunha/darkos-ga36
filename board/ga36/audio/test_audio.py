import contextlib, io, pathlib, runpy, subprocess, tempfile, unittest
from unittest.mock import patch

module=runpy.run_path('/usr/local/bin/ga36-audio')
main=module['main']
globals_=main.__globals__

class Audio(unittest.TestCase):
    def test_boundaries(self):
        for action,current,expected,mute in [('up',99,100,'unmute'),('down',3,0,'mute'),('up',0,5,'unmute'),('down',60,55,'unmute')]:
            calls=[]
            def fake(*args):
                calls.append(args)
                if args==('sget','Headphone'):return 'Mono: [%d%%] [on]'%current
                if args[0]=='cget':return ': values=on'
                return ''
            with patch.dict(globals_,amixer=fake):main([action])
            self.assertEqual(calls[-1],('sset','Headphone',str(expected)+'%',mute))
    def test_output(self):
        for option,value in [('speaker','on'),('headphones','off')]:
            calls=[]
            with patch.dict(globals_,amixer=lambda *args:calls.append(args)):main([option])
            self.assertEqual(calls,[('cset','name=Speaker Switch',value)])
    def test_invalid_no_commands(self):
        calls=[]
        with patch.dict(globals_,amixer=lambda *args:calls.append(args)):
            with self.assertRaises(ValueError):main(['loud'])
        self.assertEqual(calls,[])
    def test_malformed_volume_no_write(self):
        calls=[]
        def fake(*args):calls.append(args);return 'missing control'
        with patch.dict(globals_,amixer=fake):
            with self.assertRaises(RuntimeError):main(['up'])
        self.assertEqual(calls,[('sget','Headphone')])
    def test_default_routes_muted_first(self):
        calls=[]
        def fake(*args):
            calls.append(args)
            return '[30%] [on]' if args[0]=='sget' else ': values=on'
        with patch.dict(globals_,amixer=fake,STATE=pathlib.Path('/nonexistent/ga36-test.state')),patch('subprocess.run'),contextlib.redirect_stdout(io.StringIO()):main(['initialize'])
        self.assertEqual(calls[1],('sset','Headphone','0%','mute'))
        self.assertIn(('sset','Headphone','30%','unmute'),calls)
    def test_saved_state_no_defaults(self):
        with tempfile.NamedTemporaryFile() as saved:
            calls=[]
            def fake(*args):
                calls.append(args)
                return '[20%] [on]' if args[0]=='sget' else ': values=off'
            with patch.dict(globals_,amixer=fake,STATE=pathlib.Path(saved.name)),patch('subprocess.run') as run,contextlib.redirect_stdout(io.StringIO()):main(['initialize'])
            self.assertFalse(any(c[0] in ('sset','cset') for c in calls))
            run.assert_any_call(['alsactl','-I','-f',saved.name,'restore','GA36mbAudio'],check=True)
    def test_missing_card_no_mutation(self):
        calls=[]
        def fake(*args):
            calls.append(args)
            raise subprocess.CalledProcessError(1,['amixer'])
        with patch.dict(globals_,amixer=fake),patch('subprocess.run'):
            with self.assertRaises(subprocess.CalledProcessError):main(['initialize'])
        self.assertEqual(calls,[('info',)])

unittest.main()
