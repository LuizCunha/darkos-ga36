import pathlib,runpy,tempfile,unittest
m=runpy.run_path('/usr/local/bin/ga36-power')
class Power(unittest.TestCase):
    def test_brightness(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d);(p/'max_brightness').write_text('10');(p/'brightness').write_text('1')
            for percent,raw in [(5,1),(30,3),(100,10)]:self.assertEqual(m['brightness'](percent,p)['raw'],raw)
            for percent in [0,101,-1]:
                with self.assertRaises(ValueError):m['brightness'](percent,p)
            self.assertEqual((p/'brightness').read_text(),'10\n')
    def test_battery_states(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d);(p/'type').write_text('Battery\n');(p/'capacity').write_text('55\n')
            for state,expected in [('Charging',True),('Discharging',False),('Full',False),('Unknown',False)]:
                (p/'status').write_text(state+'\n');self.assertEqual(m['battery'](p)['charging'],expected)
            for invalid in ['101','-1','oops']:
                (p/'capacity').write_text(invalid);self.assertIsNone(m['battery'](p)['percent'])
    def test_missing_battery(self):
        with tempfile.TemporaryDirectory() as d:
            result=m['battery'](pathlib.Path(d));self.assertFalse(result['available']);self.assertIsNone(result['percent'])
unittest.main()
