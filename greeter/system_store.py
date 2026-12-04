"""Checks for fixed, administrator-owned configuration files."""
import os
import stat
from pathlib import Path

CONFIG_ROOT = Path('/etc')


def check_file(path):
    """Check the directory and an existing regular file before reading it.

    These paths live under /etc. Their containing directories must be owned by
    the service account (root when installed), without write access for others.
    A missing file is allowed for the LightDM snippet, which the helper creates.
    """
    directory = path.parent
    if not path.is_relative_to(CONFIG_ROOT) or directory.resolve(strict=True) != directory:
        raise OSError(f'{directory} is reached through a symbolic link')
    for ancestor in (directory, *directory.parents):
        info = ancestor.stat()
        if info.st_uid != os.geteuid() or info.st_mode & 0o022:
            raise OSError(f'{ancestor} is not a trusted configuration directory')
        if ancestor == CONFIG_ROOT:
            break
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid() or info.st_mode & 0o022:
        raise OSError(f'{path} is not a trusted regular configuration file')
    return True
