"""Shared paths for the kit's Python scripts (mirror of lib/env.sh)."""
import os, subprocess
from pathlib import Path
KIT = Path(__file__).resolve().parent.parent
REPO = KIT.parent
GAME = Path(os.environ.get("GAME", Path.home() / ".local/share/Steam/steamapps/common/Deadlock/game/citadel"))
PAK, ADDONS = GAME / "pak01_dir.vpk", GAME / "addons"
S2V = KIT / "s2v" / "Source2Viewer-CLI"
def game_running():
    return any(l.strip().lower() == "deadlock.exe" for l in subprocess.run(["ps", "-eo", "comm"], capture_output=True, text=True).stdout.splitlines())
