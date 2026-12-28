// node js/vtex_rgba.mjs <in.rgba> <w> <h> <out.vtex_c>
import { readFileSync, writeFileSync } from "fs";
import { encodeVtex } from "./vtex.js";
const [i, w, h, o] = process.argv.slice(2);
writeFileSync(o, encodeVtex(new Uint8Array(readFileSync(i)), +w, +h));
