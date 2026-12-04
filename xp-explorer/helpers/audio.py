#!/usr/bin/env python3
"""PulseAudio and PipeWire-Pulse operations for the Win2k audio dialog."""
import argparse
import json
import os
import subprocess
import sys


def pactl(*args):
    return subprocess.run(
        ['pactl', *map(str, args)], env=dict(os.environ, LC_ALL='C'),
        capture_output=True, text=True, check=True, timeout=2,
    ).stdout


def entries(kind):
    return json.loads(pactl('--format=json', 'list', kind))


def level(entry):
    channels = (entry.get('volume') or {}).values()
    return round(max((channel['value'] for channel in channels), default=0) * 100 / 65536)


def emit(kind, entry, label, port=None):
    label = ' '.join(label.split())
    # Only this stable identifier crosses the Windows command-line boundary.
    token = port.encode().hex() if port else '-'
    print(kind, entry['index'], level(entry), int(entry['mute']), token, label, sep='\t')


def available_ports(sink):
    return [port for port in sink.get('ports') or [] if port['availability'] != 'not available']


def snapshot():
    default = pactl('get-default-sink').strip()
    for sink in entries('sinks'):
        current = sink['name'] == default
        ports = available_ports(sink)
        if sink.get('ports'):
            for port in ports:
                selected = current and sink.get('active_port') == port['name']
                emit('default' if selected else 'sink', sink,
                     f"{sink['description']} — {port['description']}", port['name'])
        else:
            emit('default' if current else 'sink', sink, sink['description'])
    for stream in entries('sink-inputs'):
        props = stream['properties']
        label = props.get('application.name') or props.get('media.name') or f"#{stream['index']}"
        emit('application', stream, label)


def set_output(index, port=None):
    target = next((sink for sink in entries('sinks') if sink['index'] == index), None)
    if target is None or (target.get('ports') and not available_ports(target)):
        raise ValueError('audio output is unavailable')
    name = target['name']
    if port:
        if not any(item['name'] == port for item in available_ports(target)):
            raise ValueError('audio port is unavailable')
        if target.get('active_port') != port:
            pactl('set-sink-port', name, port)
    pactl('set-default-sink', name)
    failed = set()
    # Streams can have their own target. Selecting the default also needs
    # to move those streams, including when this device was already default.
    for stream in entries('sink-inputs'):
        if stream['sink'] == index:
            continue
        try:
            pactl('move-sink-input', stream['index'], name)
        except subprocess.CalledProcessError:
            failed.add(stream['index'])
    if failed and any(item['index'] in failed and item['sink'] != index
                      for item in entries('sink-inputs')):
        raise ValueError('could not move all active audio streams')
    if pactl('get-default-sink').strip() != name:
        raise ValueError('default output did not change')
    if port and not any(sink['index'] == index and sink.get('active_port') == port for sink in entries('sinks')):
        raise ValueError('active output port did not change')


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('snapshot')
    output = commands.add_parser('output')
    output.add_argument('index', type=int)
    output.add_argument('port', nargs='?', default='-')
    set_control = commands.add_parser('set')
    set_control.add_argument('target', choices=('sink', 'sink-input'))
    set_control.add_argument('index', type=int)
    set_control.add_argument('control', choices=('volume', 'mute'))
    set_control.add_argument('value', type=int)
    args = parser.parse_args()
    if args.command == 'snapshot':
        snapshot()
    elif args.command == 'output':
        set_output(args.index, bytes.fromhex(args.port).decode() if args.port != '-' else None)
    else:
        value = f'{max(0, min(150, args.value))}%' if args.control == 'volume' else int(bool(args.value))
        pactl(f'set-{args.target}-{args.control}', args.index, value)
    print('OK')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError):
        print('ERROR')
        sys.exit(1)
