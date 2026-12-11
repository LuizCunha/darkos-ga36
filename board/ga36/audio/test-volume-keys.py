import runpy,unittest,tempfile
from pathlib import Path
from unittest.mock import patch
import sys
m=runpy.run_path(sys.argv.pop(1));Keys=m['Keys']
class Tests(unittest.TestCase):
    def test_press_release_repeat(self):
        k=Keys()
        self.assertEqual(k.event(1,115,1,0),'up')
        self.assertIsNone(k.event(1,115,1,.1))
        self.assertIsNone(k.event(1,115,2,.1))
        self.assertEqual(k.event(1,115,2,.21),'up')
        self.assertIsNone(k.event(1,115,0,.22))
        self.assertIsNone(k.event(1,115,2,.5))
        self.assertEqual(k.event(1,114,1,.6),'down')
    def test_unrelated_and_drop(self):
        k=Keys()
        for event in [(1,116,1),(1,304,1),(3,115,1),(1,115,9)]:
            self.assertIsNone(k.event(*event,0))
        k.event(1,115,1,0)
        k.event(0,3,0,.1)
        self.assertIsNone(k.event(1,114,1,.2))
        k.event(0,0,0,.3)
        self.assertIsNone(k.event(1,115,2,.4))
        self.assertEqual(k.event(1,114,1,.5),'down')
    def test_exact_device_and_ambiguity(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for i,name in enumerate(['GA36-MB Gamepad','axp20x-pek','1c22800.lradc']):
                p=root/('event'+str(i))/'device';p.mkdir(parents=True);(p/'name').write_text(name)
            self.assertEqual(m['find_device'](root),Path('/dev/input/event2'))
            (root/'event0/device/name').write_text('1c22800.lradc')
            with self.assertRaises(RuntimeError):m['find_device'](root)
    def test_action_command(self):
        with patch('subprocess.run') as run:
            run.return_value.returncode=0;run.return_value.stderr=''
            m['adjust']('down')
            self.assertEqual(run.call_args.args[0],['/usr/local/bin/ga36-audio','down'])
            with self.assertRaises(ValueError):m['adjust']('poweroff')
    def test_event_abi(self):
        e=m['EVENT'];self.assertIn(e.size,[16,24])
        self.assertEqual(e.unpack(e.pack(0,0,1,115,1))[2:],(1,115,1))
unittest.main()
