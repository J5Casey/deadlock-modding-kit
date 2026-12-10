#!/bin/bash
# Pack a folder laid out like the game (particles/..., materials/...) into a VPK: vpk.sh <dir> <out_dir.vpk>
# Name the output pakNN_dir.vpk when installing by hand; GameBanana zips usually hold pak01_dir.vpk.
# Thousands of paths sharing a few files (sound/texture swaps everywhere): use vpk-shared instead.
source "$(dirname "$0")/../lib/env.sh"
[ -d "$1" ] && [ -n "$2" ] || die "vpk.sh <dir> <out_dir.vpk>"
mkdir -p "$(dirname "$2")"; "$S2V" -i "$1" --vpk_create "$2" -q >/dev/null 2>&1 || die "pack failed"
echo "$2: $(find "$1" -type f | wc -l) files, $(( $(stat -c %s "$2") / 1024 )) KiB"
