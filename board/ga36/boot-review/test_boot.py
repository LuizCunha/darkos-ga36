import os,pathlib,subprocess,tempfile,unittest

class Boot(unittest.TestCase):
    def test_console_guard(self):
        with tempfile.TemporaryDirectory() as d:
            command=pathlib.Path(d)/'systemctl'
            command.write_text('#!/bin/sh\nprintf "%s\\n" "$FAKE_STATE"\nexit 1\n');command.chmod(0o755)
            for state,expected in [('starting',0),('running',0),('degraded',0),('stopping',1),('maintenance',1),('offline',1),('unknown',1),('',1)]:
                env=dict(os.environ,PATH=d+':'+os.environ['PATH'],FAKE_STATE=state)
                result=subprocess.run(['/usr/local/sbin/ga36-can-show-console'],env=env)
                self.assertEqual(result.returncode,expected,state)
    def test_failure_isolation(self):
        main=pathlib.Path('/etc/systemd/system/emulationstation.service').read_text()
        self.assertIn('RequiresMountsFor=/roms',main)
        self.assertNotIn('Requires=ga36-audio',main)
        self.assertNotIn('Requires=ga36-diagnostics',main)
        expand=pathlib.Path('/etc/systemd/system/ga36-expand-roms.service').read_text()
        self.assertIn('Before=roms.mount',expand)
        self.assertIn('RequiredBy=roms.mount',expand)
        audio=pathlib.Path('/etc/systemd/system/ga36-audio.service').read_text()
        self.assertIn('Before=emulationstation.service',audio)
        self.assertIn('ExecStop=/usr/local/bin/ga36-audio store',audio)
    def test_recovery_entry_points(self):
        conf=pathlib.Path('/etc/systemd/system/emulationstation.service.d/recovery.conf').read_text()
        self.assertIn('ConditionPathExists=!/roms/RECOVERY.txt',conf)
        self.assertIn('OnFailure=ga36-recovery-console.service',conf)
        self.assertIn('StartLimitBurst=3',conf)
        normal=pathlib.Path('/etc/systemd/system/emulationstation.service.d/normal-exit.conf').read_text()
        self.assertIn('OnSuccess=ga36-recovery-console.service',normal)

unittest.main()
