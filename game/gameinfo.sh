#!/bin/bash
# Do mods load? gameinfo.sh check | fix.  Steam updates reset gameinfo.gi, which silently stops every mod.
# The working search paths (what the mod manager writes): Game citadel/addons + Mod/Write citadel, then the vanilla ones.
# Without Mod/Write the game dies with "Unable to read default keybinding configuration (user_keys_default)".
source "$(dirname "$0")/../lib/env.sh"
GI=$GAME/gameinfo.gi
ok() { grep -qE '^\s*Game\s+citadel/addons' "$GI" && grep -qE '^\s*Mod\s+citadel' "$GI" && grep -qE '^\s*Write\s+citadel' "$GI"; }
case "$1" in
  check|"") if ok; then echo "ok: addons load"; else echo "BROKEN: addons are not in the search paths (run: gameinfo.sh fix, or open the mod manager)"; exit 1; fi ;;
  fix) ok && { echo "already ok"; exit 0; }; game_running && die "Deadlock is running"
       cp "$GI" "$CACHE/gameinfo.gi.bak.$(date +%s)"
       "$PY" - "$GI" <<'P'
import re, sys
p = sys.argv[1]; t = open(p, newline="").read()
# right before the first "Game citadel" (language and low-violence paths must stay first); keep the file's CRLFs
m = re.search(r'^([ \t]*)Game[ \t]+citadel[ \t]*\r?$', t, re.M) or sys.exit("no 'Game citadel' line")
ind, nl = m.group(1), "\r\n" if "\r\n" in t else "\n"
ins = "".join(f"{ind}{k}\t\t\t\t{v}{nl}" for k, v in (("Game", "citadel/addons"), ("Mod", "citadel"), ("Write", "citadel")))
open(p, "w", newline="").write(t[:m.start()] + ins + t[m.start():])
P
       ok && echo "fixed (backup in tools/.cache)" ;;
esac
