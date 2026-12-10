// Wrap an MP3 as a vsnd_c using a game sound as template (internal; use vsnd.sh). Clones its RED2 and CTRL settings.
// node vsnd_wrap.mjs <template.vsnd_c> <template CTRL as KV3 text> <in.mp3> <sample count> <rate> <out.vsnd_c>
// Layout: resource header (version 5) with RED2, an empty DATA, CTRL (binary KV3), then the MP3 bytes.
import fs from 'node:fs';
import { parseKV3Text } from '../../truejectiles/src/kv3text.js';
import { encodeKV3 } from '../../truejectiles/src/kv3.js';
const [tplPath, ctrlText, mp3Path, samples, rate, out] = process.argv.slice(2);
const tpl = fs.readFileSync(tplPath), tv = new DataView(tpl.buffer, tpl.byteOffset, tpl.byteLength);
const blocks = {};
for (let i = 0, n = tv.getUint32(12, true); i < n; i++) {
  const e = 16 + 12 * i, tag = tpl.subarray(e, e + 4).toString('latin1');
  const at = e + 4 + tv.getUint32(e + 4, true); blocks[tag] = tpl.subarray(at, at + tv.getUint32(e + 8, true));
}
// the text parser cannot read binary blobs; the only one is MP3-irrelevant m_encodedHeader (empty)
const { value } = parseKV3Text(fs.readFileSync(ctrlText, 'utf8').replace(/^[^]*?(?=<!--)/, '').replace(/\s*m_encodedHeader = #\[\s*\]/, ''));
const mp3 = fs.readFileSync(mp3Path), s = value.m_vSound;
Object.assign(s, { m_nRate: +rate, m_nFormat: 'MP3', m_nChannels: 1, m_nLoopStart: -1, m_nLoopEnd: 0,
  m_nSampleCount: +samples, m_flDuration: +samples / +rate, m_nStreamingSize: mp3.length, m_nSeekTable: [] });
const parts = [['RED2', blocks.RED2], ['DATA', new Uint8Array(0)], ['CTRL', encodeKV3(value, { format: 'generic' })]];
let pos = 16 + 12 * parts.length;
const placed = parts.map(([tag, bytes], i) => { if (i === 0) pos = (pos + 15) & ~15; const at = pos; pos += bytes.length; return { tag, bytes, at }; });
const res = new Uint8Array(pos + mp3.length), ov = new DataView(res.buffer);
ov.setUint32(0, pos, true); ov.setUint16(4, 12, true); ov.setUint16(6, 5, true); ov.setUint32(8, 8, true); ov.setUint32(12, parts.length, true);
placed.forEach(({ tag, bytes, at }, i) => {
  const e = 16 + 12 * i;
  for (let k = 0; k < 4; k++) res[e + k] = tag.charCodeAt(k);
  ov.setUint32(e + 4, at - (e + 4), true); ov.setUint32(e + 8, bytes.length, true); res.set(bytes, at);
});
res.set(mp3, pos); fs.writeFileSync(out, res);
