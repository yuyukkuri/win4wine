"""Validate and stage artwork prepared from local Windows 2000 media."""

import argparse
import os
import shutil
import stat
from pathlib import Path

ARTWORK = ('art-top.png', 'art-bot.png', 'band.png', 'block.png', 'mark.png', 'wave.png')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('artwork', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    source, output = args.artwork.resolve(), args.output.resolve()
    if not {'.local', 'localres'}.intersection(source.parts) or '.local' not in output.parts:
        parser.error('keep the artwork under localres/ or .local/')
    output.mkdir(parents=True, exist_ok=True)
    directory = os.open(source, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for name in ARTWORK:
            flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
            with os.fdopen(os.open(name, flags, dir_fd=directory), 'rb') as stream:
                if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                    parser.error(f'{name} must be a regular file')
                signature = stream.read(8)
                if signature != b'\x89PNG\r\n\x1a\n':
                    parser.error(f'{name} must be PNG')
                with (output / name).open('xb') as dest:
                    dest.write(signature)
                    shutil.copyfileobj(stream, dest)
    finally:
        os.close(directory)


if __name__ == '__main__':
    main()
