#!/usr/bin/python3
"""Bluetooth controls for the Windows 2000 tray, using the user's BlueZ permissions."""
import argparse
import shutil
import subprocess
import sys

from gi.repository import Gio, GLib

ADAPTER = 'org.bluez.Adapter1'
DEVICE = 'org.bluez.Device1'


def call(bus, path, interface, method, parameters=None, timeout=2000):
    return bus.call_sync('org.bluez', path, interface, method, parameters, None,
                         Gio.DBusCallFlags.NO_AUTO_START, timeout, None).unpack()


def devices(bus):
    return call(bus, '/', 'org.freedesktop.DBus.ObjectManager', 'GetManagedObjects')[0]


def snapshot(objects):
    for path, interfaces in sorted(objects.items()):
        if ADAPTER in interfaces:
            adapter = interfaces[ADAPTER]
            print('adapter', path, int(adapter['Powered']), ' '.join(adapter['Alias'].split()), sep='\t')
        elif DEVICE in interfaces and interfaces[DEVICE].get('Paired'):
            device = interfaces[DEVICE]
            print('device', path, int(device['Connected']), ' '.join(device['Alias'].split()), sep='\t')


def change(bus, objects, action, path):
    interfaces = objects.get(path, {})
    if action in ('on', 'off') and ADAPTER in interfaces:
        value = GLib.Variant('(ssv)', (ADAPTER, 'Powered', GLib.Variant('b', action == 'on')))
        call(bus, path, 'org.freedesktop.DBus.Properties', 'Set', value)
    elif action in ('connect', 'disconnect') and interfaces.get(DEVICE, {}).get('Paired'):
        call(bus, path, DEVICE, 'Connect' if action == 'connect' else 'Disconnect', timeout=30000)
    else:
        raise ValueError('Bluetooth device is no longer available')


def manager():
    for command in (['blueman-manager'], ['kcmshell6', 'kcm_bluetooth'], ['gnome-control-center', 'bluetooth']):
        if shutil.which(command[0]):
            subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL, start_new_session=True)
            return
    raise ValueError('No Bluetooth settings application is installed')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['snapshot', 'settings', 'on', 'off', 'connect', 'disconnect'])
    parser.add_argument('path', nargs='?')
    args = parser.parse_args()
    if args.action == 'settings':
        manager()
    else:
        bus = Gio.bus_get_sync(Gio.BusType.SYSTEM)
        objects = devices(bus)
        if args.action == 'snapshot':
            snapshot(objects)
        else:
            change(bus, objects, args.action, args.path)
    print('OK')


if __name__ == '__main__':
    try:
        main()
    except (GLib.Error, ValueError, OSError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
