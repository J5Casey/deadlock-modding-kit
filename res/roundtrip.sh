#!/bin/bash
# Check a rebuilt resource decodes to the text you meant: roundtrip.sh <built.X_c> <expected.txt> [BLOCK]
# Numbers are compared to 4 decimals (floats are stored as doubles/floats). Exit 1 and a diff on mismatch.
source "$(dirname "$0")/../lib/env.sh"
[ -f "$2" ] || die "roundtrip.sh <built.X_c> <expected.txt> [BLOCK]"
n() { "$PY" -c "import re,sys;t=open(sys.argv[1]).read();t=t[t.index('-->')+3:];t=re.sub(r'-?\d+\.\d+',lambda m:'%.4f'%float(m.group()),t);print(re.sub(r'[ \t]+',' ',t))" "$1"; }
T=$(mktemp); "$KIT/game/block.sh" "$1" "${3:-DATA}" > "$T"
if diff <(n "$T") <(n "$2") >/dev/null; then echo "ok $1"; rm "$T"; else diff <(n "$T") <(n "$2") | head -20; rm "$T"; exit 1; fi
