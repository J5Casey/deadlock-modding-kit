#!/bin/bash
# Any audio file -> Deadlock sound (.vsnd_c): vsnd.sh <in.(wav|mp3|ogg|..)> <out.vsnd_c> [template game sound]
# Mono 44.1 kHz MP3 inside, settings cloned from a game sound (default: a voice line). To replace a game sound, write
# to its exact path. Note: the sound EVENT that plays it can cap the length (vsnd_duration), so long clips may cut off.
source "$(dirname "$0")/../lib/env.sh"
[ -n "$2" ] || die "vsnd.sh <in audio> <out.vsnd_c> [template like sounds/vo/wraith/wraith_use_power4_10.vsnd_c]"
TPL=${3:-sounds/vo/wraith/wraith_use_power4_10.vsnd_c}
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
"$S2V" -i "$PAK" -f "$TPL" -o "$T/tpl" >/dev/null 2>&1; [ -f "$T/tpl/$TPL" ] || die "template not found in game: $TPL"
"$S2V" -i "$T/tpl/$TPL" -b CTRL 2>/dev/null | sed -n '/^<!--/,$p' > "$T/ctrl.kv3"
ffmpeg -hide_banner -loglevel error -y -i "$1" -ac 1 -ar 44100 "$T/a.wav" || die "ffmpeg could not read $1"
N=$("$PY" -c "import wave,sys;print(wave.open(sys.argv[1]).getnframes())" "$T/a.wav")
ffmpeg -hide_banner -loglevel error -y -i "$T/a.wav" -c:a libmp3lame -q:a 4 "$T/a.mp3"
mkdir -p "$(dirname "$2")"; node "$KIT/res/vsnd_wrap.mjs" "$T/tpl/$TPL" "$T/ctrl.kv3" "$T/a.mp3" "$N" 44100 "$2"
echo "$2: $(awk "BEGIN{printf \"%.2f\", $N/44100}") s"
