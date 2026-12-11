import importlib.machinery
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

path = Path(__file__).resolve().parents[1]/'overlay/usr/local/bin/ga36-display'
loader = importlib.machinery.SourceFileLoader('display', str(path))
spec = importlib.util.spec_from_loader(loader.name, loader)
d = importlib.util.module_from_spec(spec); loader.exec_module(d)

class DisplayTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.drm = self.root/'drm'; self.drm.mkdir()
        self.dev = self.root/'dev'; self.dev.mkdir()

    def panel(self, index=1, status='connected', modes='640x480', name='DSI-1'):
        p = self.drm/f'card{index}-{name}'; p.mkdir()
        (p/'status').write_text(status); (p/'modes').write_text(modes)
        (self.dev/f'card{index}').touch()
        return p

    def scan(self):
        # All fixtures are regular files; no actual devices opened.
        return d.outputs(self.drm, self.dev, lambda p: p.is_file())

    def test_gpu_card0_does_not_hide_panel_card1(self):
        (self.dev/'card0').touch(); self.panel(1)
        selected = d.choose(self.scan())
        self.assertEqual(selected['index'], 1)
        env = d.launch_environment(selected, {'SDL_KMSDRM_DEVICE_INDEX':'0', 'KEEP':'yes'})
        self.assertEqual(env['SDL_KMSDRM_DEVICE_INDEX'], '1')
        self.assertEqual(env['SDL_VIDEODRIVER'], 'kmsdrm')
        self.assertEqual(env['SDL_KMSDRM_REQUIRE_DRM_MASTER'], '1')
        self.assertEqual(env['KEEP'], 'yes')

    def test_panel_on_card0_and_card12(self):
        self.panel(0)
        self.assertEqual(d.choose(self.scan())['index'], 0)
        (self.drm/'card0-DSI-1/status').write_text('disconnected')
        self.panel(12)
        self.assertEqual(d.choose(self.scan())['index'], 12)

    def test_hdmi_is_not_internal_panel(self):
        self.panel(0, name='HDMI-A-1')
        self.assertIsNone(d.choose(self.scan()))

    def test_disconnected_or_missing_mode_is_not_ready(self):
        p = self.panel(status='disconnected')
        self.assertIsNone(d.choose(self.scan()))
        (p/'status').write_text('connected'); (p/'modes').write_text('')
        self.assertIsNone(d.choose(self.scan()))
        (p/'modes').write_text('800x480')
        self.assertIsNone(d.choose(self.scan()))

    def test_missing_or_inaccessible_node(self):
        self.panel(); (self.dev/'card1').unlink()
        self.assertIsNone(d.choose(self.scan()))
        (self.dev/'card1').touch()
        self.assertIsNone(d.choose(d.outputs(self.drm, self.dev, lambda p: False)))
        # Production rejects regular files even when readable/writable.
        self.assertFalse(d.usable_node(self.dev/'card1'))

    def test_ambiguous_panels_fail(self):
        self.panel(0); self.panel(1)
        with self.assertRaisesRegex(RuntimeError, 'Multiple'):
            d.choose(self.scan())

    def test_delayed_panel_and_bounded_timeout(self):
        now = [0.0]
        def sleep(delay): now[0] += delay
        def scan():
            if now[0] >= 0.5 and not list(self.drm.iterdir()): self.panel()
            return self.scan()
        self.assertEqual(d.wait_panel(1, scan, lambda:now[0], sleep)['index'], 1)
        now[0] = 0
        with self.assertRaisesRegex(RuntimeError, 'No accessible'):
            d.wait_panel(1, lambda:[], lambda:now[0], sleep)
        self.assertEqual(now[0], 1)

    def test_missing_status_file(self):
        p = self.panel(); (p/'status').unlink()
        self.assertIsNone(d.choose(self.scan()))

    def test_launch_passes_selected_device_and_propagates_failure(self):
        self.panel()
        panel = d.choose(self.scan())
        with patch.object(d.sys, 'argv', ['ga36-display','launch']), \
             patch.object(d, 'wait_panel', return_value=panel), \
             patch.object(d.os, 'execve', side_effect=OSError('launch failed')) as execute:
            with self.assertRaisesRegex(OSError, 'launch failed'): d.main()
        self.assertEqual(execute.call_args.args[0], '/opt/emulationstation/emulationstation')
        self.assertEqual(execute.call_args.args[2]['SDL_KMSDRM_DEVICE_INDEX'], '1')

    def test_recovery_on_missing_roms_or_display(self):
        for mounted in (False, True):
            with self.subTest(mounted=mounted), \
                 patch.object(d.sys, 'argv', ['ga36-display','recovery']), \
                 patch.object(d.Path, 'exists', return_value=False), \
                 patch.object(d.subprocess, 'run') as run, \
                 patch.object(d, 'wait_panel', side_effect=RuntimeError('No panel')), \
                 patch.object(d.os, 'execv') as execute:
                run.return_value.returncode = 0 if mounted else 1
                d.main(); execute.assert_called_once_with('/usr/bin/chvt',['chvt','2'])

    def test_normal_boot_does_not_switch_to_recovery(self):
        self.panel()
        with patch.object(d.sys, 'argv', ['ga36-display','recovery']), \
             patch.object(d.Path, 'exists', return_value=False), \
             patch.object(d.subprocess, 'run') as run, \
             patch.object(d, 'wait_panel', return_value=d.choose(self.scan())), \
             patch.object(d.os, 'execv') as execute:
            run.return_value.returncode=0
            d.main(); execute.assert_not_called()

    def test_recovery_flag_overrides_ready_display(self):
        with patch.object(d.sys, 'argv', ['ga36-display','recovery']), \
             patch.object(d.Path, 'exists', return_value=True), \
             patch.object(d.subprocess, 'run') as run, \
             patch.object(d, 'wait_panel') as wait, \
             patch.object(d.os, 'execv') as execute:
            d.main()
            execute.assert_called_once_with('/usr/bin/chvt', ['chvt','2'])
            run.assert_not_called(); wait.assert_not_called()

    def brightness_fixture(self, value=1, maximum=10):
        p=self.root/'backlight'; p.mkdir()
        (p/'brightness').write_text(str(value)); (p/'max_brightness').write_text(str(maximum))
        return p, self.root/'state/initialized', self.root/'saved'

    def test_first_boot_brightness_and_user_changes(self):
        p, marker, saved = self.brightness_fixture()
        self.assertTrue(d.initialize_brightness(p,marker,saved)['changed'])
        self.assertEqual((p/'brightness').read_text().strip(),'5')
        (p/'brightness').write_text('1')
        self.assertFalse(d.initialize_brightness(p,marker,saved)['changed'])
        self.assertEqual((p/'brightness').read_text(),'1')

    def test_existing_brightness_and_saved_preference_preserved(self):
        p, marker, saved = self.brightness_fixture(8)
        self.assertFalse(d.initialize_brightness(p,marker,saved)['changed'])
        marker.unlink(); (p/'brightness').write_text('1')
        saved.mkdir(); (saved/'platform-backlight:backlight:backlight').write_text('1')
        self.assertFalse(d.initialize_brightness(p,marker,saved)['changed'])
        self.assertEqual((p/'brightness').read_text(),'1')

    def test_invalid_backlight_does_not_mark_initialized(self):
        p, marker, saved = self.brightness_fixture(1,0)
        with self.assertRaises(RuntimeError): d.initialize_brightness(p,marker,saved)
        self.assertFalse(marker.exists())

    def test_saved_brightness_without_device_id_is_preserved(self):
        p, marker, saved = self.brightness_fixture(0)
        saved.mkdir(); (saved/'backlight:backlight').write_text('0')
        self.assertFalse(d.initialize_brightness(p,marker,saved)['changed'])
        self.assertEqual((p/'brightness').read_text(),'0')

if __name__ == '__main__': unittest.main(verbosity=2)
