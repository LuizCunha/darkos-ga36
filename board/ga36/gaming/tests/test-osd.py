"""No device access. Simulate evdev state, mixer, sysfs and the RetroArch pipe."""
import os
from pathlib import Path
import runpy
import select
import tempfile
import threading
import time
import unittest
from unittest.mock import Mock, patch

board = Path(__file__).resolve().parents[2]
audio = board/'audio/overlay/usr/local/bin'
keys = runpy.run_path(str(audio/'ga36-volume-keys'))
osd = runpy.run_path(str(board/'gaming/overlay/usr/local/bin/ga36-osd'))
power = runpy.run_path(str(board/'power/overlay/usr/local/bin/ga36-power'))


def info(n, status='Discharging'):
    return dict(available=True, percent=n, status=status, charging=status=='Charging')


class Notifications(unittest.TestCase):
    def test_alerts(self):
        check = osd['Alerts']().check
        for sample in [info(16),info(None),info(4,'Charging'),info(10,'Unknown'),info(3,'Full')]:
            self.assertIsNone(check(sample))
        self.assertIn('15%',check(info(15)))
        for level in [14,16,19,15]:
            self.assertIsNone(check(info(level)))
        self.assertIn('Salve',check(info(5)))
        self.assertIsNone(check(info(0)))
        self.assertIsNone(check(info(20)))
        self.assertIn('fraca',check(info(14)))
        self.assertIsNone(check(info(12,'Charging')))
        self.assertIn('Salve',check(info(4)))

    def test_button(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            d = root/'event1/device'
            d.mkdir(parents=True)
            (d/'name').write_text('GA36-MB Gamepad')
            dev = root/'dev'
            dev.mkdir()
            (dev/'event1').touch()
            def mode(fd, code, buf):
                self.assertEqual(code,0x80604518)
                buf[39] = 16
            with patch('fcntl.ioctl',side_effect=mode):
                self.assertTrue(keys['fn_held'](root,dev))
                (d/'name').write_text('Power')
                self.assertFalse(keys['fn_held'](root,dev))

    def test_adjust(self):
        adjust = keys['adjust']
        notify = Mock()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'max_brightness').write_text('100')
            def brightness(value=None):
                return power['brightness'](value,root)
            with patch.dict(adjust.__globals__,fn_held=lambda:True,publish=notify), patch('runpy.run_path',return_value={'brightness':brightness}), patch('subprocess.run') as mixer:
                for start,action,end in [(5,'down',5),(99,'up',100),(50,'up',55),(30,'down',25)]:
                    (root/'brightness').write_text(str(start))
                    adjust(action)
                    notify.assert_called_with('Brilho',end)
                mixer.assert_not_called()
            with patch.dict(adjust.__globals__,fn_held=lambda:False,publish=notify), patch('subprocess.run') as mixer:
                mixer.return_value.returncode=0
                mixer.return_value.stderr=''
                mixer.return_value.stdout='{"volume":43,"muted":false}'
                adjust('up')
                notify.assert_called_with('Volume',43)
                mixer.return_value.stdout='{"volume":4,"muted":true}'
                adjust('down')
                notify.assert_called_with('Volume',0)

    def test_pipe(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            read,write=os.pipe()
            keys['publish']('Volume',10,root)
            t=threading.Thread(target=osd['monitor'],args=(write,lambda:info(15),root/'level',0,0.1),daemon=True)
            t.start()
            try:
                for label in ['Bateria fraca: 15% - Conecte o carregador','Volume: 40%','Brilho: 55%']:
                    if not label.startswith('Bateria'):
                        keys['publish'](label.split(':')[0],int(label[-3:-1]),root)
                    self.assertTrue(select.select([read],[],[],2)[0])
                    self.assertEqual(os.read(read,256).decode(),'SHOW_MSG '+label+'\n')
                (root/'level').write_text('1 Volume 42\nQUIT')
                self.assertFalse(select.select([read],[],[],0.45)[0])
            finally:
                os.close(read)
                t.join(1)
                os.close(write)
            self.assertFalse(t.is_alive())


if __name__=='__main__':
    unittest.main()
