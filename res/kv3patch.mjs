// Swap one block of a compiled resource for edited KV3 text: kv3patch.mjs <in.X_c> <edited.txt> <out.X_c> [BLOCK]
// BLOCK defaults to DATA (vpcf, vmat, vsnd CTRL...). The text is what `dl block` prints; it is re-encoded in the same
// format (guid from its header) and every other block is copied byte for byte, so references stay valid as long as
// you only change values, not resource paths. Binary blobs (#[..]) in the text are not supported.
import { readFileSync, writeFileSync } from "fs";
import { encodeKV3 } from "../../truejectiles/src/kv3.js";
import { parseKV3Text } from "../../truejectiles/src/kv3text.js";
const [inp, txt, outp, which = "DATA"] = process.argv.slice(2);
if (!outp) { console.error("kv3patch.mjs <in.X_c> <edited.txt> <out.X_c> [BLOCK]"); process.exit(1); }
const src = new Uint8Array(readFileSync(inp)), dv = new DataView(src.buffer, src.byteOffset);
const text = readFileSync(txt, "utf8").replace(/^[^]*?(?=<!--)/, "");
const guid = /format:[^:]*:version\{([0-9a-f-]+)\}/.exec(text)[1];
const { value } = parseKV3Text(text);
const count = dv.getUint32(12, true), blocks = [];
let found = false;
for (let i = 0; i < count; i++) {
  const e = 16 + 12 * i, tag = String.fromCharCode(...src.subarray(e, e + 4));
  const at = e + 4 + dv.getUint32(e + 4, true), size = dv.getUint32(e + 8, true);
  if (tag === which) found = true;
  blocks.push([tag, tag === which ? encodeKV3(value, { format: guid }) : src.subarray(at, at + size)]);
}
if (!found) { console.error(`no ${which} block in ${inp}`); process.exit(1); }
const headerEnd = dv.getUint32(0, true), tail = src.subarray(headerEnd);   // streamed payload after the blocks (vsnd audio, vtex mips)
let pos = 16 + 12 * count;
const placed = blocks.map(([tag, b], i) => { if (i > 0) pos = (pos + 15) & ~15; const at = pos; pos += b.length; return [tag, b, at]; });
if (tail.length) pos = (pos + 15) & ~15;
const out = new Uint8Array(pos + tail.length), o = new DataView(out.buffer);
out.set(src.subarray(0, 16)); o.setUint32(0, pos, true);
placed.forEach(([tag, b, at], i) => {
  const e = 16 + 12 * i;
  for (let k = 0; k < 4; k++) out[e + k] = tag.charCodeAt(k);
  o.setUint32(e + 4, at - (e + 4), true); o.setUint32(e + 8, b.length, true); out.set(b, at);
});
out.set(tail, pos);
writeFileSync(outp, out);
