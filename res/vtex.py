"""Image -> Source 2 texture (.vtex_c): vtex.py <in.png> <out.vtex_c> [--rgba] [--no-mips] [--size WxH]
Default BC7 (what the game ships: 4x smaller than --rgba, tiny quality cost). Sides must be powers of two
(--size resizes). Use the exact path of the game texture you replace. Check with: dl block <out> --info
Animated sheets (particles): see truejectiles/src/vtex.js (sheet option)."""
import sys, struct, base64, argparse, numpy as np
from pathlib import Path
from PIL import Image
import etcpak
ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("out")
ap.add_argument("--rgba", action="store_true"); ap.add_argument("--no-mips", action="store_true"); ap.add_argument("--size")
a = ap.parse_args()
FMT_RGBA8888, FMT_BC7, FLAG_NO_LOD = 4, 20, 8
FALLBACK, METADATA = 1024, 128
RED2 = base64.b64decode((Path(__file__).resolve().parent.parent / "lib/vtex_red2.b64").read_text().strip())
im = Image.open(a.src).convert("RGBA")
if a.size: im = im.resize(tuple(int(x) for x in a.size.split("x")), Image.LANCZOS)
W, H = im.size
if any(n & (n - 1) or n > 4096 for n in (W, H)): sys.exit(f"{W}x{H}: sides must be powers of two up to 4096 (use --size)")
bc7 = not a.rgba
if bc7 and (W < 4 or H < 4): sys.exit("BC7 needs at least 4x4")
mips = [im]
while not a.no_mips:
    w, h = max(1, mips[-1].width // 2), max(1, mips[-1].height // 2)
    if (bc7 and (w < 4 or h < 4)) or (w, h) == mips[-1].size: break
    mips.append(mips[-1].resize((w, h), Image.BOX))
enc = (lambda m: etcpak.compress_bc7(m.tobytes(), m.width, m.height)) if bc7 else (lambda m: m.tobytes())
blobs = [enc(m) for m in mips]
lin = np.asarray(mips[-1], np.float32) / 255                       # reflectivity: mean linear rgb + alpha
rgb = np.where(lin[..., :3] <= 0.04045, lin[..., :3] / 12.92, ((lin[..., :3] + 0.055) / 1.055) ** 2.4)
refl = [*rgb.reshape(-1, 3).mean(0), lin[..., 3].mean()]
fb = etcpak.compress_bc7(im.resize((32, 32), Image.BOX).tobytes(), 32, 32)
data_start = (0x30 + len(RED2) + 15) // 16 * 16
hdr_len = 40 + 2 * 12
data_size = hdr_len + FALLBACK + METADATA
head_size = data_start + data_size
out = bytearray(head_size)
struct.pack_into("<IHHII", out, 0, head_size, 12, 1, 8, 2)
out[0x10:0x14] = b"RED2"; struct.pack_into("<II", out, 0x14, 0x30 - 0x14, len(RED2))
out[0x1C:0x20] = b"DATA"; struct.pack_into("<II", out, 0x20, data_start - 0x20, data_size)
out[0x30:0x30 + len(RED2)] = RED2
p = data_start
struct.pack_into("<HH4fHHHBBIII", out, p, 1, FLAG_NO_LOD if a.no_mips else 0, *refl, W, H, 1,
                 FMT_BC7 if bc7 else FMT_RGBA8888, len(mips), 0, 8, 2)
e0, e1, fbp = p + 40, p + 52, p + hdr_len; mdp = fbp + FALLBACK
struct.pack_into("<III", out, e0, 1, fbp - (e0 + 4), FALLBACK)   # fallback bits (32x32 BC7)
struct.pack_into("<III", out, e1, 3, mdp - (e1 + 4), METADATA)   # metadata, zero
out[fbp:fbp + FALLBACK] = fb
for b in reversed(blobs): out += b                                # smallest mip first
Path(a.out).write_bytes(out)
print(f"{a.out}: {W}x{H} {'BC7' if bc7 else 'RGBA8888'}, {len(mips)} mips, {len(out) // 1024} KiB")
