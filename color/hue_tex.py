"""Recolor a texture by hue: hue_tex.py <in.png> <out.png> --map "FROM-TO:TARGET,..." [options]
  --spread 0.35   keep this much of each color's offset inside its range (variety)
  --sat 0.8       saturation multiplier for moved colors     --val 0.9   value multiplier for moved colors
  --min-sat 0.25  greys below this saturation stay           --min-val 0.3   darks below this stay (leather, shadows)
  --mask out.png  also write the 0..1 "how much moved" mask (feed it to pattern.py)
Example (Green Seven): --map "330-60:135" --sat 0.8 --min-val 0.3   (orange cloth -> emerald, dark leather kept)
Alpha (often a packed mask) is kept as is."""
import sys, argparse, numpy as np
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lib"))
import huemap
from colorsys_np import rgb2hsv, hsv2rgb, smooth
ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("out"); ap.add_argument("--map", required=True)
for k, v in (("spread", .35), ("sat", 1.0), ("val", 1.0), ("min_sat", .25), ("min_val", .0)): ap.add_argument("--" + k.replace("_", "-"), type=float, default=v)
ap.add_argument("--mask")
a = ap.parse_args()
im = Image.open(a.src); px = np.asarray(im.convert("RGBA")).astype(np.float32) / 255
h, s, v = rgb2hsv(px[..., :3]); hd = h * 360
ranges = huemap.parse(a.map)
nh, _ = huemap.shift(hd, ranges, a.spread)
w = huemap.soft_weight(hd, ranges) * smooth(a.min_sat, a.min_sat + 0.15, s)
if a.min_val > 0: w *= smooth(a.min_val, a.min_val + 0.12, v)
moved = hsv2rgb(nh / 360, np.clip(s * a.sat, 0, 1), np.clip(v * a.val, 0, 1))
out = px[..., :3] * (1 - w[..., None]) + moved * w[..., None]
Image.fromarray((np.dstack([out, px[..., 3:]]) * 255 + 0.5).astype(np.uint8), "RGBA").save(a.out)
if a.mask: Image.fromarray((w * 255 + 0.5).astype(np.uint8)).save(a.mask)
print(f"{a.out}: {w.mean() * 100:.1f}% of pixels moved")
