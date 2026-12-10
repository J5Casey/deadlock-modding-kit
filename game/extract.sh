#!/bin/bash
# Pull game files out: extract.sh <out_dir> <path_prefix>...   -> out_dir/raw (exact _c files) + out_dir/dec (decompiled:
# .vpcf/.vmat/.vmdl text, .png textures, sounds). A prefix may be a folder ("particles/abilities/gigawatt/") or one file.
source "$(dirname "$0")/../lib/env.sh"
[ $# -ge 2 ] || die "extract.sh <out_dir> <path_prefix>..."
O=$1; shift
for f in "$@"; do
  "$S2V" -i "$PAK" -f "$f" -o "$O/raw" >/dev/null 2>&1
  "$S2V" -i "$PAK" -f "$f" -d -o "$O/dec" >/dev/null 2>&1
done
echo "raw: $(find "$O/raw" -type f 2>/dev/null | wc -l) files, dec: $(find "$O/dec" -type f 2>/dev/null | wc -l) files in $O"
