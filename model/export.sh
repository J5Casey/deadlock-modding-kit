#!/bin/bash
# Game model -> glTF for Blender/preview: export.sh <models/...vmdl_c | a .vmdl_c file> <out_dir> [anim1,anim2]
# Writes <out_dir>/<name>.glb plus its textures as PNGs (Valve packs masks into alpha: ignore alpha when viewing).
source "$(dirname "$0")/../lib/env.sh"
[ -n "$2" ] || die "export.sh <models/x.vmdl_c | file.vmdl_c> <out_dir> [anim list]"
A=(); [ -n "$3" ] && A=(--gltf_animation_list "$3")
if [ -f "$1" ]; then nice "$S2V" -i "$1" --game "$GAME" -d --gltf_export_format glb --gltf_export_materials "${A[@]}" -o "$2" >/dev/null 2>&1
else nice "$S2V" -i "$PAK" -f "$1" -d --gltf_export_format glb --gltf_export_materials "${A[@]}" -o "$2" >/dev/null 2>&1; fi
find "$2" -name '*.glb' ! -name '*physics*'
