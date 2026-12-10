"""Hue maps shared by the color tools. Spec: "FROM-TO:TARGET,..." in degrees, ranges may wrap ("300-75:100" = magenta
through red, orange and yellow -> lime). Colors inside a range move to TARGET, keeping SPREAD of their offset from the
range middle (0 = all exactly TARGET, 1 = keep the full spread). Ranges are checked in order; first match wins."""
import numpy as np
def parse(spec):
    out = []
    for part in spec.split(","):
        rng, tgt = part.split(":"); a, b = (float(x) for x in rng.split("-"))
        out.append((a, b, float(tgt)))
    return out
def _inside(h, a, b):  # h in degrees (array), range a..b possibly wrapping
    return ((h >= a) & (h <= b)) if a <= b else ((h >= a) | (h <= b))
def _mid(a, b): return ((a + ((b - a) % 360) / 2) % 360)
def shift(hd, ranges, spread=0.35):
    """hd: hues in degrees (array). Returns (new hues, matched mask)."""
    hd = np.asarray(hd, float); new = hd.copy(); done = np.zeros(hd.shape, bool)
    for a, b, t in ranges:
        m = _inside(hd, a, b) & ~done
        off = ((hd - _mid(a, b) + 180) % 360) - 180
        new = np.where(m, (t + off * spread) % 360, new); done |= m
    return new, done
def soft_weight(hd, ranges, feather=12.0):
    """0..1 membership with soft edges (for textures, so boundaries don't band): 0.5 exactly on a range edge."""
    hd = np.asarray(hd, float); w = np.zeros(hd.shape)
    for a, b, _ in ranges:
        span = (b - a) % 360; d = (hd - a) % 360
        din = np.minimum(d, span - d); dout = np.minimum(d - span, 360 - d)
        w = np.maximum(w, np.where(d <= span, np.clip(0.5 + din / feather, 0, 1), np.clip(0.5 - dout / feather, 0, 1)))
    return w
