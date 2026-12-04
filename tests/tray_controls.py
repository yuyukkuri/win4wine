#!/usr/bin/python3
"""Exercise the host operations used by the Windows 2000 tray without changing the desktop."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'xp-explorer/helpers'))
import audio
import bluetooth


class AudioTest(unittest.TestCase):
    def setUp(self):
        self.sink = dict(index=8, name='card', description='Sound', volume={}, mute=False,
                         active_port='speaker', ports=[
                             dict(name=n, description=n.title(), availability=a) for n, a in
                             [('speaker', 'available'), ('headphones', 'availability unknown'),
                              ('hdmi', 'not available')]])
        self.streams = [dict(index=2, sink=1), dict(index=3, sink=8)]
        self.calls = []
        self.default = 'card'

    def pactl(self, command, *args):
        self.calls.append((command, *args))
        if command == 'get-default-sink':
            return self.default
        if command == 'set-default-sink':
            self.default = args[0]
        if command == 'set-sink-port':
            self.sink['active_port'] = args[1]
        if command == 'move-sink-input':
            self.streams[0]['sink'] = 8

    def test_route_change(self):
        with patch.object(audio, 'pactl', self.pactl), patch.object(
                audio, 'entries', side_effect=lambda kind: [self.sink] if kind == 'sinks' else self.streams):
            audio.set_output(8, 'headphones')
            self.assertEqual(self.sink['active_port'], 'headphones')
            self.assertEqual(self.streams[0]['sink'], 8)
            self.assertNotIn(('move-sink-input', 3, 'card'), self.calls)
            with self.assertRaises(ValueError):
                audio.set_output(8, 'hdmi')

    def test_snapshot(self):
        with patch.object(audio, 'pactl', self.pactl), patch.object(
                audio, 'entries', side_effect=lambda kind: [self.sink] if kind == 'sinks' else []), \
                redirect_stdout(StringIO()) as out:
            audio.snapshot()
        rows = [line.split('\t') for line in out.getvalue().splitlines()]
        self.assertEqual([(r[0], bytes.fromhex(r[4]).decode()) for r in rows],
                         [('default', 'speaker'), ('sink', 'headphones')])


class BluetoothTest(unittest.TestCase):
    adapter = '/org/bluez/hci0'
    device = adapter + '/dev_11_22_33_44_55_66'
    objects = {adapter: {bluetooth.ADAPTER: dict(Powered=True, Alias='USB')},
               device: {bluetooth.DEVICE: dict(Paired=True, Connected=False, Alias='試験用\t音声')},
               adapter+'/other': {bluetooth.DEVICE: dict(Paired=False)}}

    def test_controls_address_the_selected_object(self):
        with patch.object(bluetooth, 'call') as call:
            for action, method in [('connect', 'Connect'), ('disconnect', 'Disconnect')]:
                bluetooth.change(None, self.objects, action, self.device)
                call.assert_called_with(None, self.device, bluetooth.DEVICE, method, timeout=30000)
            bluetooth.change(None, self.objects, 'off', self.adapter)
            self.assertEqual(call.call_args.args[-1].unpack(), (bluetooth.ADAPTER, 'Powered', False))
            with self.assertRaises(ValueError):
                bluetooth.change(None, self.objects, 'connect', self.adapter+'/other')

    def test_only_paired_devices_listed(self):
        with redirect_stdout(StringIO()) as out:
            bluetooth.snapshot(self.objects)
        self.assertEqual(out.getvalue().splitlines(), [
            f'adapter\t{self.adapter}\t1\tUSB', f'device\t{self.device}\t0\t試験用 音声'])

    def test_missing_manager(self):
        with patch('shutil.which', return_value=None), self.assertRaises(ValueError):
            bluetooth.manager()


if __name__ == '__main__':
    unittest.main()
