"""VPK where many paths can share one data blob, so thousands of replaced files cost a few.
vpk_shared.py <mapping.tsv: path<TAB>blob file> <out_dir.vpk>"""
import sys, struct, zlib, hashlib, os
rows = [l.rstrip("\n").split("\t") for l in open(sys.argv[1]) if l.strip()]
data, where = bytearray(), {}
for _, b in rows:
    if b not in where:
        d = open(b, "rb").read(); where[b] = (len(data), len(d), zlib.crc32(d) & 0xFFFFFFFF); data += d
tree = {}
for p, b in rows:
    d, f = os.path.split(p); n, e = f.rsplit(".", 1)
    tree.setdefault(e, {}).setdefault(d or " ", {})[n] = where[b]
t = bytearray()
for e, dirs in sorted(tree.items()):
    t += e.encode() + b"\0"
    for d, names in sorted(dirs.items()):
        t += d.encode() + b"\0"
        for n, (off, ln, crc) in sorted(names.items()):
            t += n.encode() + b"\0" + struct.pack("<IHHIIH", crc, 0, 0x7FFF, off, ln, 0xFFFF)
        t += b"\0"
    t += b"\0"
t += b"\0"
head = struct.pack("<7I", 0x55AA1234, 2, len(t), len(data), 0, 48, 0)
tree_md5, arch_md5 = hashlib.md5(t).digest(), hashlib.md5(b"").digest()
whole = hashlib.md5(head + t + data + tree_md5 + arch_md5).digest()
open(sys.argv[2], "wb").write(head + t + data + tree_md5 + arch_md5 + whole)
print("VPK", len(rows), "paths,", len(where), "blobs ->", os.path.getsize(sys.argv[2]) // 1024, "KiB")
