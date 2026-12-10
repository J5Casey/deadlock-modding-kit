#!/bin/bash
# Print one block of a compiled resource as KV3 text: block.sh <file_c> [DATA|CTRL|RED2...]   (edit it, then kv3patch)
# Also: block.sh <file_c> --info   (header, external refs, block table; for textures: format, size, mips)
source "$(dirname "$0")/../lib/env.sh"
[ -f "$1" ] || die "block.sh <file_c> [BLOCK|--info]"
if [ "$2" = --info ]; then "$S2V" -i "$1" -b DATA 2>&1 | sed '/^<!-- kv3/,$d'; exit; fi
"$S2V" -i "$1" -b "${2:-DATA}" 2>&1 | sed -n '/^<!-- kv3/,$p'
