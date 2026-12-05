#!/usr/bin/env bash
set -euo pipefail

project_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)

if [[ ${1:-} == --launch ]]; then
    state_dir="${XDG_STATE_HOME:-$HOME/.local/state}/wind-tunnel"
    mkdir -p -- "$state_dir"
    exec 9>"$state_dir/kiosk.lock"
    flock -n 9 || exit 0
    exec >"$state_dir/kiosk.log" 2>&1
    cd -- "$project_dir"
    export QT_QPA_PLATFORM=xcb
    exec /usr/bin/python3 -u monitor.py --mock-sensors --camera-buttons
fi

if [[ $# -ne 0 ]] || [[ $EUID -eq 0 ]] || ! command -v raspi-config >/dev/null; then
    echo 'Run bash install-kiosk.sh as your normal user on Raspberry Pi OS Desktop.' >&2
    exit 1
fi

sudo apt-get update
sudo apt-get install -y python3-opencv python3-numpy python3-gpiozero python3-lgpio v4l-utils xwayland
sudo raspi-config nonint do_boot_behaviour B4

autostart="$HOME/.config/labwc/autostart"
mkdir -p -- "$(dirname -- "$autostart")"
if [[ ! -e "$autostart" ]]; then
    for default in /etc/xdg/labwc/autostart /usr/share/labwc/autostart; do
        if [[ -f "$default" ]]; then
            cp -- "$default" "$autostart"
            break
        fi
    done
fi
sudo raspi-config nonint do_blanking 1

python3 - "$autostart" "$project_dir/install-kiosk.sh" <<'PY'
from pathlib import Path
import shlex
import sys

path, launcher = Path(sys.argv[1]), shlex.quote(sys.argv[2])
start, end = "# BEGIN Wind Tunnel kiosk", "# END Wind Tunnel kiosk"
previous = path.read_text(encoding="utf-8") if path.exists() else ""
block = f"{start}\n/bin/bash {launcher} --launch &\n{end}\n"
if start in previous and end in previous:
    before, _, rest = previous.partition(start)
    _, _, after = rest.partition(end)
    updated = before + block + after.removeprefix("\n")
else:
    updated = previous.rstrip("\n") + "\n\n" + block if previous else block
if updated != previous:
    path.write_text(updated, encoding="utf-8")
PY

echo 'Wind Tunnel will start fullscreen at the next boot. Run sudo reboot when ready.'
