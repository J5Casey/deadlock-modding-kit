# Deadlock modding kit

One front-end for everything we've built: `tools/dl <command>` (`tools/dl help` lists them, each script's top comment
is its manual). Generic versions live here; per-mod build scripts stay in their mods.

Setup: `tools/s2v/Source2Viewer-CLI` (gitignored), repo `.venv` with `vpk pillow numpy etcpak keyvalues3`, node 18+,
ffmpeg, blender (previews), CS2 + Wine prefix `~/Games/prefixes/cs2wine` with DXVK (only for `rc`/`panorama`).
Caches (file list, game data index) go to `tools/.cache`, rebuilt automatically after game updates.

## Commands
| area | command | what |
|---|---|---|
| game | `running [--wait]` | is Deadlock running (check before installs and GPU compiles) |
| | `gameinfo check\|fix` | do mods load at all? Steam updates reset gameinfo.gi; fix re-adds the addons path |
| | `addons list\|who\|install\|remove` | the addons folder, which pak belongs to the mod manager, who overrides what |
| | `heroes [regex]` | display name <-> code name <-> model (Seven = gigawatt, Rem = familiar...) |
| | `hero <name> [--paths]` | a hero's model, materials, abilities with their particles, sound files |
| | `sound <regex> [-v]` | sound events -> vsnd files + `vsnd_duration` (the cut-off) |
| | `find <regex> [-s]` | search the game's file list |
| | `extract <dir> <prefix>...` | game files -> dir/raw (exact) + dir/dec (decompiled) |
| | `block <file_c> [BLOCK\|--info]` | a compiled file's block as editable KV3 text (or header info) |
| resources | `kv3patch <in_c> <txt> <out_c> [BLOCK]` | put edited KV3 text back; other blocks byte-exact (particles, materials, sound CTRL) |
| | `roundtrip <out_c> <txt>` | verify a patched file decodes to what you meant |
| | `vtex <png> <out.vtex_c> [--rgba]` | image -> texture, BC7 by default (4x smaller than our old RGBA writer) |
| | `vsnd <audio> <out.vsnd_c> [template]` | any audio -> game sound |
| | `vpk <dir> <out.vpk>` / `vpk-shared` | pack; vpk-shared lets thousands of paths share a few blobs |
| color | `hue-kv3` / `hue-tex` | recolor particles/materials text and textures with one hue-map syntax |
| | `pattern <army\|veins\|camo\|mottle>` | texture on big cloth areas so recolors don't look flat (veins can glow) |
| | `swatch` | before/after chart of a particle recolor |
| model | `export <vmdl> <dir>` | game model -> glb + textures |
| | `preview <glb> <out.png> [texdir] [angles]` | headless Blender render, optionally with replacement textures |
| | `rc ...` | CS2 resourcecompiler (models, panorama), headless |
| HUD | `hud-host <src> <name> [host]` | Valve HUD layout + include of your script, plus a starter script |
| | `panorama <src> <out>` | compile panorama xml/js/css + images |

## Recipes
**Recolor a hero** (Green Seven did exactly this):
```sh
tools/dl hero seven                                   # code name, model, ability particles
tools/dl extract w particles/abilities/gigawatt/ particles/weapon_fx/gigawatt/ models/heroes_staging/gigawatt_prisoner/materials/
for f in w/dec/particles/*/gigawatt/*.vpcf; do                          # particles
  tools/dl hue-kv3 $f t.txt --map "150-290:150,300-75:100" --keep-lum 150-290
  tools/dl kv3patch w/raw/${f#w/dec/}_c t.txt out/${f#w/dec/}_c; done
tools/dl hue-tex body.png green.png --map "330-60:135" --sat .8 --min-val .3 --mask m.png   # outfit
tools/dl pattern veins green.png m.png final.png      # optional texture
tools/dl vtex final.png out/<same path as the game's color texture>.vtex_c
tools/dl block w/raw/.../x.vmat_c > m.txt; (edit g_vSelfIllumTint1); tools/dl kv3patch ...   # glow tint
tools/dl vpk out green.vpk
```
Preview the outfit before building: `tools/dl export <model> e; tools/dl preview e/.../x.glb p.png <dir of edited pngs>`.

**Replace a sound**: `tools/dl sound <event or path regex>` -> `tools/dl vsnd clip.mp3 out/<that vsnd path>_c` -> `vpk`.
Long clips get cut at the event's `vsnd_duration` (VisualNovel.PlayAs2D is 0.10 s).

**HUD script** (skeleton, live K/D nerf): `tools/dl hud-host src mymod` -> edit `src/panorama/scripts/mymod.js` ->
`tools/dl panorama src out` -> `tools/dl vpk out pak.vpk` -> test with `addons install` (set TEST=false before release).

**Ship**: users install through Deadlock Mod Manager (GameBanana, or My Mods > Add mod for a local vpk). `addons install`
is only for quick tests and the manager doesn't track it.

## Gotchas we paid for
- Check the game with `ps -eo comm | grep -cix deadlock.exe` (an args grep matches itself). Never compile (GPU) while it runs.
- "Mods stopped loading" after a Steam update = gameinfo.gi reset: `dl gameinfo fix` (needs Mod/Write citadel, or the game
  dies with user_keys_default).
- Model mods: never add a BodyGroup. Other players' visible parts come from a server mask built from Valve's model, so an
  extra group is always off for them (Rem was naked to everyone else). Put meshes in Valve's existing choices.
- Shared materials (e.g. materials/blue_illum.vmat on Seven's hands) are used elsewhere: changing them recolors other things.
- Panorama: panel ids are read-only; top-panel layers outlive the HUD (delete by id prefix); clicks only work with the
  cursor free (shop); hud_screen_effects_muted only loads when muted.
- Textures: power-of-two sides. Use the exact game path (including the hash suffix) of what you replace.
- Recolors: green reads much brighter than blue/orange, so match brightness back (`--keep-lum`); flat saturated colors on
  big cloth look like a green screen (lower saturation, or `pattern`); bright accent colors on enemies are distracting.
- GameBanana: upload new files first and archive old ones (never delete right away); wait ~60 s after upload before saving.

## Project-specific (not generic)
`build_presets.py`, `make_presets.py`, `shot_site.py`, `extract_icons.py` (TRUEjectiles site), `gb/` (GameBanana form
automation), per-mod `mods/*/tools`. The binary writers are shared with the site: `truejectiles/src/{kv3,kv3text,vpcf,vtex,vpk}.js`.
