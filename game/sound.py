"""Find sound events and the files they play: sound.py <regex> [-v]
Shows event name, the vsnd files (replace those paths with dl vsnd), and vsnd_duration (the event cuts the sound off
there: a longer replacement gets truncated unless you also change the event). -v also shows the base event and file."""
import sys, re
from gamedata import index
if len(sys.argv) < 2: sys.exit("sound.py <regex> [-v]")
pat = re.compile(sys.argv[1], re.I); S = index()["sounds"]; n = 0
for k, s in sorted(S.items()):
    if not (pat.search(k) or any(pat.search(v) for v in s["vsnd"])): continue
    n += 1
    if n > 200: print("... more: narrow the regex"); break
    dur = f"{s['duration']:.2f}s" if s["duration"] else "-"
    print(f"{k}  [{dur}]" + (f"  base={s['base']}  in {s['file']}" if "-v" in sys.argv else ""))
    for v in s["vsnd"][:6]: print("    ", v)
    if len(s["vsnd"]) > 6: print(f"     ... {len(s['vsnd']) - 6} more")
