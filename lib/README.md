The binary writers live in `truejectiles/src/` (the site ships them to browsers), and the kit imports them from there:
`kv3.js` (binary KV3 encoder + format guids), `kv3text.js` (KV3 text parser), `vpcf.js` (particle file from scratch),
`vtex.js` (RGBA texture writer), `vpk.js` (VPK writer). Python: `paths.py`. Shell: `env.sh`.
