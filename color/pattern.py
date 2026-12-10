"""Pattern on big cloth areas so a recolor doesn't read as a flat "green screen":
pattern.py <look> <in.png> <mask.png> <out.png> [--hue 140] [--glow-in emissive.png --glow-out emissive_out.png]
  mask: 0..1 where to pattern (hue_tex --mask); thin parts (cables, trim) are dropped automatically.
  looks: army  - muted drab with fabric mottling       veins - dark base, thin bright crackling lines (they glow too if
         camo  - three-tone camo                              you pass the material's self-illum mask texture)
         mottle - just fabric mottling at the given hue
UV islands are small parts of the texture, so the scales are tuned for a 2048 body texture; preview before shipping."""
import sys, argparse, numpy as np
from pathlib import Path
from PIL import Image, ImageFilter
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lib"))
from colorsys_np import rgb2hsv, hsv2rgb, smooth
ap = argparse.ArgumentParser(); ap.add_argument("look", choices=["army", "veins", "camo", "mottle"])
ap.add_argument("src"); ap.add_argument("mask"); ap.add_argument("out"); ap.add_argument("--hue", type=float, default=140)
ap.add_argument("--accent", type=float, help="vein hue (default hue - 40)"); ap.add_argument("--seed", type=int, default=7)
ap.add_argument("--glow-in"); ap.add_argument("--glow-out")
a = ap.parse_args()
rng = np.random.default_rng(a.seed)
px = np.asarray(Image.open(a.src).convert("RGBA")).astype(np.float32) / 255
N = px.shape[0]; S = N / 2048                       # scale factor for other texture sizes
mimg = Image.open(a.mask).convert("L").resize((px.shape[1], N))
k = max(3, int(25 * S) | 1)
big = np.asarray(mimg.filter(ImageFilter.MinFilter(k)).filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.GaussianBlur(6 * S))).astype(np.float32) / 255
big *= np.asarray(mimg).astype(np.float32) / 255
def noise(cells):
    g = (rng.random((cells, cells)) * 255).astype(np.uint8)
    return np.asarray(Image.fromarray(g).resize((px.shape[1], N), Image.BICUBIC)).astype(np.float32) / 255
def fbm(base, octaves=5):
    t, amp, tot = 0, 1, 0
    for o in range(octaves): t = t + amp * noise(base * 2 ** o); tot += amp; amp *= 0.5
    return t / tot
h, s, v = rgb2hsv(px[..., :3]); H = a.hue / 360; glow = None
if a.look in ("army", "mottle"):
    mot = fbm(16) - 0.5
    nh = H + mot * 0.03 + 0 * h; ns = s * (0.55 if a.look == "army" else 0.85); nv = v * ((0.72 if a.look == "army" else 0.9) + mot * 0.35)
elif a.look == "veins":
    mot = fbm(24) - 0.5
    f = fbm(14, 6); f = (f - f.mean()) / (f.std() * 4) + 0.5
    core = smooth(0.955, 0.985, 1 - np.abs(f - 0.5) * 2)
    halo = np.asarray(Image.fromarray((core * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5 * S))).astype(np.float32) / 255
    vein = np.clip(core + halo * 0.6, 0, 1); AH = (a.accent if a.accent is not None else a.hue - 40) / 360
    nh = H * (1 - vein) + AH * vein + 0 * h; ns = np.clip(s * 0.9, 0, 1) * (1 - vein) + 0.75 * vein
    nv = v * (0.42 + mot * 0.25) * (1 - vein) + vein
    glow = np.clip(core + halo * 0.4, 0, 1) * big
else:  # camo
    t1, t2 = fbm(18, 4), fbm(24, 4); tone = np.where(t1 > 0.53, 2, np.where(t2 > 0.55, 1, 0))
    hs = (np.array([-20, 10, -55]) + a.hue) / 360; vs = np.array([0.40, 0.22, 0.58]); ss = np.array([0.55, 0.6, 0.5])
    mot = fbm(32) - 0.5; ref = max(1e-3, float(np.median(v[big > 0.5]))) if (big > 0.5).any() else 0.5
    nh, ns, nv = hs[tone], ss[tone], vs[tone] * (v / ref) * (1 + mot * 0.25)
pat = hsv2rgb(np.asarray(nh) % 1, np.clip(ns, 0, 1), np.clip(nv, 0, 1))
res = px[..., :3] * (1 - big[..., None]) + pat * big[..., None]
Image.fromarray((np.dstack([res, px[..., 3:]]) * 255 + 0.5).astype(np.uint8), "RGBA").save(a.out)
if a.glow_in and a.glow_out:
    e = np.asarray(Image.open(a.glow_in).convert("RGBA")).astype(np.float32) / 255
    if glow is not None: e[..., :3] = np.maximum(e[..., :3], (glow * 0.8)[..., None])
    Image.fromarray((e * 255 + 0.5).astype(np.uint8), "RGBA").save(a.glow_out)
print(f"{a.out}: {a.look}, {big.mean() * 100:.1f}% patterned")
