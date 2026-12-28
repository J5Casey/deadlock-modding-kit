# Shared paths and helpers for every kit script:  source "$(dirname "$0")/../lib/env.sh"
KIT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)          # the kit folder
REPO=$(dirname "$KIT")
GAME=${GAME:-$HOME/.local/share/Steam/steamapps/common/Deadlock/game/citadel}
PAK=$GAME/pak01_dir.vpk                                         # the game's own files
ADDONS=$GAME/addons                                             # where mods load from (pakNN_dir.vpk)
CS2=${CS2:-$HOME/.local/share/Steam/steamapps/common/Counter-Strike Global Offensive}   # resourcecompiler lives here
S2V=$KIT/s2v/Source2Viewer-CLI                                  # decompiler / extractor / vpk packer
PY=$KIT/.venv/bin/python                                        # has vpk, pillow, numpy, etcpak, keyvalues3
CACHE=$KIT/.cache; mkdir -p "$CACHE"
game_running() { pgrep -f '^[A-Za-z]:.*[\\/]deadlock\.exe' >/dev/null; }   # the game's argv[0] is its Windows path (S:\...\deadlock.exe); comm is unreliable under Proton
wait_game_closed() { while game_running; do echo "waiting for Deadlock to close..." >&2; sleep 30; done; }
die() { echo "$*" >&2; exit 1; }
