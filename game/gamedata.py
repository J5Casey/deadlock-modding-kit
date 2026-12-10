"""Game data index (heroes, abilities, sound events), built from the game's own files and cached per game build.
Used by heroes.py, hero.py, sound.py. Regex slicing of the decompiled text, so it is fast and survives schema changes."""
import re, json, subprocess, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lib"))
from paths import PAK, GAME, S2V, KIT
CACHE = KIT / ".cache"; CACHE.mkdir(exist_ok=True)
STAMP = int(PAK.stat().st_mtime)
def _decompile(prefix, out):
    subprocess.run([str(S2V), "-i", str(PAK), "-f", prefix, "-d", "-o", str(out)], capture_output=True)
def _blocks(text):   # top level "\tname = \n\t{ ... }" -> {name: body}
    out, keys = {}, [(m.group(1), m.start()) for m in re.finditer(r"^\t([A-Za-z0-9_.]+) = ?$", text, re.M)]
    for i, (k, at) in enumerate(keys): out[k] = text[at: keys[i + 1][1] if i + 1 < len(keys) else len(text)]
    return out
RES = re.compile(r'(?:resource_name|resource|soundevent):"([^"]+)"')
def _loc():
    names = {}
    for f in (GAME / "resource/localization").glob("*/*_english.txt"):
        for k, v in re.findall(r'^\s*"([^"]+)"\s+"([^"]*)"', f.read_text(encoding="utf-8", errors="replace"), re.M):
            names.setdefault(k.lower(), v)
    return names
def index():
    p = CACHE / f"gamedata_{STAMP}.json"
    if p.exists(): return json.loads(p.read_text())
    for old in CACHE.glob("gamedata_*.json"): old.unlink()
    tmp = CACHE / "gd_tmp"; shutil.rmtree(tmp, ignore_errors=True)
    for f in ("scripts/heroes.vdata_c", "scripts/abilities.vdata_c", "soundevents/"): _decompile(f, tmp)
    loc = _loc()
    heroes, abilities, sounds = {}, {}, {}
    for k, body in _blocks((tmp / "scripts/heroes.vdata").read_text()).items():
        if not k.startswith("hero_") or "m_HeroID" not in body: continue
        slots = dict(re.findall(r"(ESlot_[A-Za-z_0-9]+) = \"([^\"]+)\"", body))
        model = re.search(r'm_strModelName = resource_name:"([^"]+)"', body)
        heroes[k[5:]] = {"name": loc.get(k + ":n") or loc.get(k, k[5:]), "disabled": "m_bDisabled = true" in body,
                         "in_development": "m_bInDevelopment = true" in body, "model": model.group(1) if model else None,
                         "abilities": {s: a for s, a in slots.items() if s.startswith(("ESlot_Signature", "ESlot_Weapon"))},
                         "refs": sorted(set(RES.findall(body)))}
    for k, body in _blocks((tmp / "scripts/abilities.vdata").read_text()).items():
        abilities[k] = {"name": loc.get(k, ""), "refs": sorted(set(RES.findall(body)))}
    for f in (tmp / "soundevents").rglob("*.vsndevts"):
        rel = str(f.relative_to(tmp))
        for k, body in _blocks(f.read_text(errors="replace")).items():
            d = re.search(r"vsnd_duration = ([0-9.]+)", body)
            sounds[k] = {"file": rel, "vsnd": re.findall(r'"(sounds/[^"]+\.vsnd)"', body), "duration": float(d.group(1)) if d else None,
                         "base": (re.search(r'base = "([^"]+)"', body) or [None, None])[1]}
    shutil.rmtree(tmp, ignore_errors=True)
    data = {"heroes": heroes, "abilities": abilities, "sounds": sounds}
    p.write_text(json.dumps(data)); return data
