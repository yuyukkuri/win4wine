#!/bin/bash
# Install the optional authority for Win2k logon and Plymouth settings.
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
case "${1:-}" in
    ''|--remove) ;;
    *) echo 'Usage: greeter/install-settings.sh [--remove]' >&2; exit 2 ;;
esac
[[ $# -le 1 ]] || exit 2
if [[ $EUID != 0 ]]; then exec sudo "$here/install-settings.sh" "$@"; fi
lib=/usr/local/lib/win4wine
unit=/etc/systemd/system/win4wine-autologin-reconcile.service
policy=/usr/share/polkit-1/actions/org.win4wine.settings.policy
if [[ ${1:-} == --remove ]]; then
    if [[ -f $lib/win4wine_autologin.py ]]; then
        /usr/bin/python3 -I - <<'PYREVOKE'
import sys
sys.path.insert(0, '/usr/local/lib/win4wine')
import win4wine_autologin as autologin
with autologin.locked():
    if autologin.is_managed(autologin.current() or ''):
        autologin.apply(None)
PYREVOKE
    fi
    if [[ -f $unit ]]; then systemctl disable win4wine-autologin-reconcile.service; fi
    rm -f -- "$policy" "$unit" "$lib"/{win4wine-settings-helper,win4wine-autologin-reconcile,win4wine_autologin.py,system_store.py,w2kconfig.py}
    systemctl daemon-reload
    exit 0
fi
install -d -m755 "$lib" /etc/lightdm/lightdm.conf.d /etc/win4wine
install -m644 "$here"/{system_store,w2kconfig,win4wine_autologin}.py "$lib/"
install -m755 "$here/win4wine-settings-helper.py" "$lib/win4wine-settings-helper"
install -m755 "$here/win4wine-autologin-reconcile.py" "$lib/win4wine-autologin-reconcile"
install -Dm644 "$here/win4wine-autologin-reconcile.service" "$unit"
install -Dm644 "$here/org.win4wine.settings.policy" "$policy"
systemctl daemon-reload
systemctl enable win4wine-autologin-reconcile.service
