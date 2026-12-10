# Shared paths and helpers for every kit script:  source "$(dirname "$0")/../lib/env.sh"
KIT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)          # tools/
REPO=$(dirname "$KIT")
GAME=${GAME:-$HOME/.local/share/Steam/steamapps/common/Deadlock/game/citadel}
PAK=$GAME/pak01_dir.vpk                                         # the game's own files
ADDONS=$GAME/addons                                             # where mods load from (pakNN_dir.vpk)
CS2=${CS2:-$HOME/.local/share/Steam/steamapps/common/Counter-Strike Global Offensive}   # resourcecompiler lives here
S2V=$KIT/s2v/Source2Viewer-CLI                                  # decompiler / extractor / vpk packer
PY=$REPO/.venv/bin/python                                       # has vpk, pillow, numpy, etcpak, keyvalues3
CACHE=$KIT/.cache; mkdir -p "$CACHE"
game_running() { ps -eo comm | grep -qix deadlock.exe; }        # never grep args: the grep matches itself
wait_game_closed() { while game_running; do echo "waiting for Deadlock to close..." >&2; sleep 30; done; }
die() { echo "$*" >&2; exit 1; }
