"""Before/after color chart of a KV3 recolor: swatch.py <out.png> <before_dir_or_file> <after_dir_or_file>
Pairs the changed lines of matching files; top = before, bottom = after. Look at it before testing in game."""
import re, sys
from pathlib import Path
from PIL import Image, ImageDraw
out, A, B = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
files = [(A, B)] if A.is_file() else [(f, B / f.relative_to(A)) for f in sorted(A.rglob("*")) if f.is_file() and (B / f.relative_to(A)).exists()]
num = lambda s: [float(v) for v in re.search(r"\[ ([^\]]*) \]", s).group(1).split(",")[:3]]
pairs = set()
for fa, fb in files:
    for x, y in zip(fa.read_text().splitlines(), fb.read_text().splitlines()):
        if x != y and "[" in x:
            try: p, q = num(x), num(y)
            except Exception: continue
            sc = 1 if "." not in x else 255 / max(1.0, *p)   # ints are 0-255 already
            pairs.add((tuple(int(min(255, c * sc)) for c in p), tuple(int(min(255, c * sc)) for c in q)))
pairs = sorted(pairs); W = 16; rows = max(1, (len(pairs) + W - 1) // W)
im = Image.new("RGB", (W * 44, rows * 52), (30, 30, 30)); d = ImageDraw.Draw(im)
for i, (p, q) in enumerate(pairs):
    x, y = (i % W) * 44, (i // W) * 52; d.rectangle([x + 3, y + 3, x + 41, y + 24], fill=p); d.rectangle([x + 3, y + 25, x + 41, y + 48], fill=q)
im.save(out); print(f"{out}: {len(pairs)} distinct changes")
