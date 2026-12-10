"""Everything a hero uses, to know what to extract/replace: hero.py <name or code name> [--paths]
Model, its materials/textures, each ability with its particles, sound events. --paths prints only extractable paths
(pipe into: xargs tools/dl extract <dir>). Child particles are not followed: extract the hero's particle folders too."""
import sys, re, subprocess
from gamedata import index, PAK, S2V
args = [a for a in sys.argv[1:] if not a.startswith("--")]; only = "--paths" in sys.argv
if not args: sys.exit("hero.py <name> [--paths]")
D = index(); q = args[0].lower()
code = next((c for c, h in D["heroes"].items() if q in (c, h["name"].lower())), None) or \
       next((c for c, h in D["heroes"].items() if q in c or q in h["name"].lower()), None)
if not code: sys.exit(f"no hero matches {q} (try tools/dl heroes)")
h = D["heroes"][code]; paths = []
out = lambda *a: None if only else print(*a)
out(f"{h['name']}  (code name: {code})\nmodel: {h['model']}")
if h["model"]:
    paths.append(h["model"] + "_c")
    r = subprocess.run([str(S2V), "-i", str(PAK), "--vpk_filepath", h["model"] + "_c", "-b", "RERL"], capture_output=True, text=True).stdout
    mats = sorted(set(re.findall(r"\s(\S+\.vmat)\s*$", r, re.M)))
    for m in mats: out("  material:", m); paths.append(m + "_c")
    folder = h["model"].rsplit("/", 1)[0] + "/materials/"; paths.append(folder)
for slot, ab in sorted(h["abilities"].items()):
    a = D["abilities"].get(ab, {"name": "", "refs": []})
    out(f"{slot.replace('ESlot_', ''):<15} {ab}  {a['name']}")
    for r in a["refs"]:
        if r.endswith(".vpcf"): out("    ", r); paths.append(r + "_c")
for f in sorted({p.rsplit("/", 1)[0] + "/" for p in paths if p.startswith("particles/")}): paths.append(f)
snd = sorted({v["file"] for k, v in D["sounds"].items() if code in v["file"]})
for s in snd: out("sounds:", s, " (tools/dl sound <event> for details)")
if only: print("\n".join(sorted(set(paths))))
