#!/bin/bash
# Look at a model without the game: preview.sh <model.glb> <out.png> [texdir|-] [angles...]   (default front + back)
# Headless Blender (workbench, plain texture colors) -> one image, angles side by side. texdir: PNGs there replace the
# model's textures of the same name, so you can preview a recolor before building anything. Glow and shaders not shown.
source "$(dirname "$0")/../lib/env.sh"
[ -n "$2" ] || die "preview.sh <model.glb> <out.png> [texdir|-] [angles...]"
G=$1; O=$2; TD=${3:--}; shift 3 2>/dev/null || shift $#
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
timeout 600 nice blender -b -P "$KIT/model/preview.py" -- "$G" "$T/p" "$TD" "$@" >/dev/null 2>&1 || die "blender failed"
"$PY" - "$O" "$T"/p_*.png <<'P'
import sys
from PIL import Image
ims = [Image.open(f).convert("RGB") for f in sorted(sys.argv[2:])]
ims = [i.crop((int(i.width * .2), 0, int(i.width * .8), i.height)) for i in ims]
o = Image.new("RGB", (sum(i.width for i in ims), ims[0].height)); x = 0
for i in ims: o.paste(i, (x, 0)); x += i.width
o.save(sys.argv[1]); print(sys.argv[1])
P
