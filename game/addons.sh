#!/bin/bash
# The game's addons folder:  addons.sh list | who <regex> | install <file.vpk> [NN] | remove <NN>
#  list: every pakNN with size, owner (mod manager id / ours) and date.  who: which paks override matching game paths.
#  install/remove refuse while Deadlock runs. Mods the user tracks belong in Deadlock Mod Manager (My Mods > Add mod);
#  install here is for quick tests only, and the mod manager does not know about it.
source "$(dirname "$0")/../lib/env.sh"
dmm() { "$PY" - "$ADDONS/.dmm.json" <<'P'
import json, sys, os
try: d = json.load(open(sys.argv[1]))["mods"]
except Exception: d = {}
for k, v in d.items():
    for p in v.get("currentVpks", []): print(p, k, ",".join(v.get("originalVpkNames", [])))
P
}
case "$1" in
  list) m=$(dmm); for p in "$ADDONS"/pak*_dir.vpk; do b=$(basename "$p"); o=$(echo "$m" | awk -v b="$b" '$1==b{print "dmm:"$2" ("$3")"}')
          printf '%-14s %6sM  %s  %s\n' "$b" $(( $(stat -c %s "$p") / 1048576 )) "$(date -r "$p" +%F)" "${o:-not in mod manager}"; done ;;
  who) for p in "$ADDONS"/pak*_dir.vpk; do n=$("$S2V" -i "$p" --vpk_list 2>/dev/null | awk '{print $1}' | grep -ciE "$2"); [ "$n" -gt 0 ] && echo "$(basename "$p"): $n matching files"; done; true ;;
  install) game_running && die "Deadlock is running"; [ -f "$2" ] || die "no such vpk: $2"
           n=${3:-$(for i in $(seq 10 99); do [ -e "$ADDONS/pak${i}_dir.vpk" ] || { echo $i; break; }; done)}
           cp "$2" "$ADDONS/pak${n}_dir.vpk" && echo "installed as pak${n}_dir.vpk (not tracked by the mod manager)" ;;
  remove) game_running && die "Deadlock is running"; f="$ADDONS/pak${2}_dir.vpk"; [ -f "$f" ] || die "no $f"
          dmm | grep -q "^pak${2}_dir.vpk " && die "pak$2 belongs to the mod manager: remove it there"
          rm "$f" && echo "removed pak${2}_dir.vpk" ;;
  *) die "addons.sh list | who <regex> | install <file.vpk> [NN] | remove <NN>" ;;
esac
