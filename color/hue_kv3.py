"""Recolor every color in a particle/material KV3 text: hue_kv3.py <in.txt> <out.txt> --map "FROM-TO:TARGET,..."
  --spread 0.3   keep some variety     --keep-lum "150-290"   hue ranges whose moved colors get brightness matched back
  (green looks far brighter than blue at the same value: matching half the difference keeps glows from blowing out)
Touches m_*Color* / m_*Tint* fields (ints 0-255 and float vectors), m_vecColorScale; greys (sat < 0.15) stay.
Example (Green Seven): --map "150-290:150,300-75:100" --keep-lum 150-290. Prints how many colors changed."""
import re, sys, argparse, colorsys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lib"))
import huemap, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("out"); ap.add_argument("--map", required=True)
ap.add_argument("--spread", type=float, default=0.3); ap.add_argument("--keep-lum", default="")
a = ap.parse_args()
ranges = huemap.parse(a.map); lumr = huemap.parse(a.keep_lum.replace(",", ":0,") + ":0") if a.keep_lum else []
lum = lambda r, g, b: 0.2126 * r + 0.7152 * g + 0.0722 * b
def move(rgb):
    h, s, v = colorsys.rgb_to_hsv(*rgb)
    if s < 0.15 or v < 0.03: return rgb
    nh, hit = huemap.shift(np.array([h * 360]), ranges, a.spread)
    if not hit[0]: return rgb
    n = colorsys.hsv_to_rgb(nh[0] / 360, s, v)
    if lumr and huemap.shift(np.array([h * 360]), lumr)[1][0]:
        yo, yn = lum(*rgb), lum(*n)
        if yn > yo > 0: k = (yo / yn) ** 0.5; n = tuple(c * k for c in n)
    return n
pat = re.compile(r'^(\s*)(m_(?!b[A-Z]|n[A-Z]|fl[A-Z])[A-Za-z0-9]*(?:Colou?r|Tint)[A-Za-z0-9]*|m_vecColorScale|m_vecTailColorScale) = \[ ([^\]]*) \]', re.M)
count = 0
def fix(m):
    global count
    parts = [p.strip() for p in m.group(3).split(",")]
    if len(parts) not in (3, 4): return m.group(0)
    try: vals = [float(p) for p in parts]
    except ValueError: return m.group(0)
    isf = any("." in p for p in parts); scale = 255.0 if not isf else max(1.0, max(vals[:3]))
    new = move(tuple(x / scale for x in vals[:3]))
    if all(abs(x * scale - y) < 1e-6 for x, y in zip(new, vals[:3])): return m.group(0)
    count += 1
    o = [str(max(0, min(255, round(x * 255)))) for x in new] if not isf else [f"{x * scale:.6f}" for x in new]
    return f"{m.group(1)}{m.group(2)} = [ {', '.join(o + parts[3:])} ]"
t = pat.sub(fix, open(a.src).read()); open(a.out, "w").write(t); print(count)
