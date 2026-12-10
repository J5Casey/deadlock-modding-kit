#!/bin/bash
# Search the game's file list: find.sh <regex> [-s]   (-s adds sizes). Hero code names: tools/README.md.
# The list is cached per game build in tools/.cache (rebuilt when pak01_dir.vpk changes).
source "$(dirname "$0")/../lib/env.sh"
[ -n "$1" ] || die "find.sh <regex> [-s]"
L=$CACHE/files_$(stat -c %Y "$PAK").txt
[ -s "$L" ] || { rm -f "$CACHE"/files_*.txt; "$S2V" -i "$PAK" --vpk_list 2>/dev/null > "$L"; }
R="$1" SZ="$2" awk 'BEGIN{IGNORECASE=1; r=ENVIRON["R"]} $1 ~ r {print (ENVIRON["SZ"] == "-s") ? $1 " " $NF : $1}' "$L"
