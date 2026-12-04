#!/bin/bash
# Make a locally extracted cursor theme discoverable by Xcursor.
set -euo pipefail
[[ ${1:-} == win2k ]] || exit 2
family=win2k
assets=${2:?Supply the extracted Windows assets}
root=$(cd -- "$(dirname -- "$0")/.." && pwd)
store=/usr/local/share/win4wine/greeter/.local/icons
name=win4wine-$family
alias=/usr/share/icons/$name
sudo() { if [[ $EUID -eq 0 ]]; then "$@"; else command sudo "$@"; fi; }
mkdir -p "$root/.local/tmp"
theme=$(mktemp -d "$root/.local/tmp/cursors.XXXXXXXX")
trap 'rm -rf -- "$theme"' EXIT
python3 "$root/greeter/cursors.py" "$assets/resources/user32.dll" "$theme/$name" --reactos
sudo install -d -m755 "$store"
prepared=$(sudo mktemp -d "$store/theme.XXXXXXXX")
sudo cp -r "$theme/$name" "$prepared/"
sudo chmod -R a+rX "$prepared"
if sudo test -d "$alias" && ! sudo test -L "$alias"; then
    backup=$(sudo mktemp -d "$store/previous.XXXXXXXX")
    sudo mv -T -- "$alias" "$backup/$name"
fi
sudo ln -sfnT -- "$prepared/$name" "$alias"
