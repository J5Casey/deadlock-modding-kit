"""Every hero: code name (what game files use), display name, model.  heroes.py [regex]   (e.g. heroes.py seven)"""
import sys, re
from gamedata import index
d = index()["heroes"]; pat = re.compile(sys.argv[1] if len(sys.argv) > 1 else ".", re.I)
for code, h in sorted(d.items(), key=lambda x: x[1]["name"].lower()):
    if not (pat.search(code) or pat.search(h["name"])): continue
    flag = " (disabled)" if h["disabled"] else " (in development)" if h["in_development"] else ""
    print(f"{h['name']:<16} {code:<14} {h['model'] or ''}{flag}")
