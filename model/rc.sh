#!/bin/bash
# CS2 resourcecompiler, headless under Wine on a virtual display (:77), for things only Valve compiles: models (.vmdl),
# panorama .xml/.js/.css. rc.sh -i "Z:\full\windows\path\file"   Uses the GPU: refuses while Deadlock runs.
source "$(dirname "$0")/../lib/env.sh"
game_running && die "Deadlock is running (the compiler uses the GPU)"
C="$CS2"
pgrep -x Xvfb >/dev/null || (Xvfb :77 -screen 0 1280x800x24 -nolisten tcp >/dev/null 2>&1 &); sleep 0.5
cd "$C/game/bin/win64"
env -u WAYLAND_DISPLAY DISPLAY=:77 WINEPREFIX=$HOME/Games/prefixes/cs2wine WINEDEBUG=-all WINEDLLOVERRIDES="mscoree,mshtml=;d3d11,dxgi,d3d10core=n" DXVK_LOG_LEVEL=none \
  nice wine ./resourcecompiler.exe -nop4 -game csgo "$@" 2>&1 | grep -vE "MESA|pci id for|dri2|DRI3"
