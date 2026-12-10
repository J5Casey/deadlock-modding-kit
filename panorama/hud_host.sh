#!/bin/bash
# Make a HUD layout that loads your own script: hud_host.sh <src_dir> <script_name> [host]
# Copies Valve's layout for <host> out of the game, adds <include src="s2r://panorama/scripts/<script_name>.vjs"/>,
# and writes <src_dir>/panorama/layout/<host>.xml. Put your code in <src_dir>/panorama/scripts/<script_name>.js
# (starter: panorama/template.js), then panorama/build.sh. Hosts known to work (always loaded in a match):
#   hud_screen_effects_low_health (default)   citadel_hud_modifier_message (also used by the "keyboard overlay" mod)
# NOT hud_screen_effects_muted (only loads while muted). Two mods replacing the same host conflict: pick a free one.
# Recheck the host against the game after Deadlock patches (rerun this, rebuild).
source "$(dirname "$0")/../lib/env.sh"
[ -n "$2" ] || die "hud_host.sh <src_dir> <script_name> [host layout name]"
HOST=${3:-hud_screen_effects_low_health}; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
F=$("$KIT/game/find.sh" "panorama/layout/(.*/)?$HOST\.vxml_c$" | head -1); [ -n "$F" ] || die "no layout $HOST in the game"
"$S2V" -i "$PAK" -f "$F" -d -o "$T" >/dev/null 2>&1
X=$(find "$T" -name "$HOST.xml" | head -1); [ -f "$X" ] || die "could not decompile $F"
mkdir -p "$1/panorama/layout" "$1/panorama/scripts"
"$PY" - "$X" "$1/panorama/layout/$HOST.xml" "$2" <<'P'
import sys, re
t = open(sys.argv[1], encoding="utf-8-sig").read(); inc = f'\t\t<include src="s2r://panorama/scripts/{sys.argv[3]}.vjs" />\n'
if "<scripts>" in t: t = t.replace("<scripts>\n", "<scripts>\n" + inc, 1)
else: t = re.sub(r"(</styles>\s*\n)", r"\1\t<scripts>\n" + inc + "\t</scripts>\n", t, count=1) if "</styles>" in t else t.replace("<root>", "<root>\n\t<scripts>\n" + inc + "\t</scripts>", 1)
open(sys.argv[2], "w").write(t)
P
[ -f "$1/panorama/scripts/$2.js" ] || sed "s/MYMOD/$2/g" "$KIT/panorama/template.js" > "$1/panorama/scripts/$2.js"
echo "$1/panorama/layout/$HOST.xml (loads $2.vjs)"; cat "$1/panorama/layout/$HOST.xml"
