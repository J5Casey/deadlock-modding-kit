#!/bin/bash
# Compile a panorama source tree into game files: build.sh <src_dir> <out_dir>
# <src_dir>/panorama/{layout,scripts,styles}/*.{xml,js,css} -> CS2's compiler (headless; refuses while Deadlock runs)
# -> <out_dir>/panorama/...(vxml_c, vjs_c, vcss_c). PNGs under panorama/images become <name>_png.vtex_c (dl vtex,
# referenced as s2r://panorama/images/<path>_png.vtex). Then: dl vpk <out_dir> pak01_dir.vpk.
source "$(dirname "$0")/../lib/env.sh"
[ -d "$1/panorama" ] && [ -n "$2" ] || die "build.sh <src_dir with panorama/> <out_dir>"
game_running && die "Deadlock is running (the compiler uses the GPU)"
ADDON=${ADDON:-remnyc}   # an existing CS2 addon folder used as scratch space
A="$CS2/content/csgo_addons/$ADDON"; G="$CS2/game/csgo_addons/$ADDON"
rm -rf "$A/panorama" "$G/panorama"; mkdir -p "$A"; cp -r "$1/panorama" "$A/"
fail=0
for f in $(cd "$1" && find panorama -type f \( -name '*.xml' -o -name '*.js' -o -name '*.css' \)); do
  r=$("$KIT/model/rc.sh" -i "Z:$(echo "$A/$f" | tr / '\\')" 2>&1)
  echo "$r" | grep -q ERROR && { echo "$f:"; echo "$r" | grep -E "ERROR" ; fail=1; } || echo "compiled $f"
done
mkdir -p "$2"; cp -r "$G/panorama" "$2/"
for p in $(cd "$1" && find panorama/images -name '*.png' 2>/dev/null); do
  "$PY" "$KIT/res/vtex.py" "$1/$p" "$2/${p%.png}_png.vtex_c"
done
[ $fail = 0 ] || die "compile errors above"
find "$2" -type f | sed "s|^$2/||"
