// Copyright 2026 Michal Planicka
// SPDX-License-Identifier: Apache-2.0
// est_pn.mjs -- runs the SHIPPED whole-night routine (processNight) on prepared series. Reads no reference.
// Usage: node est_pn.mjs <source root> <list file: one input path per line> <output jsonl>
// Input file: {"s":[int|null,...],"p":[int|null,...]}. The source files are read, never written.
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import crypto from 'node:crypto';

const [root, listFile, outFile] = process.argv.slice(2);
const noop = () => {};
const el = () => ({
  style: {}, classList: { add: noop, remove: noop, toggle: noop, contains: () => false }, dataset: {},
  setAttribute: noop, getAttribute: () => null, appendChild: noop, append: noop, removeChild: noop,
  querySelector: () => null, querySelectorAll: () => [], addEventListener: noop, removeEventListener: noop
});
const sb = {
  console, setTimeout, clearTimeout, TextEncoder, TextDecoder, crypto: globalThis.crypto,
  navigator: { userAgent: 'node' }, location: { href: 'file:///' },
  document: {
    getElementById: () => null, createElement: el, createTextNode: () => ({}), querySelector: () => null,
    querySelectorAll: () => [], head: el(), body: el(), documentElement: el(), addEventListener: noop, readyState: 'complete'
  },
  localStorage: { getItem: () => null, setItem: noop, removeItem: noop, clear: noop }
};
sb.window = sb; sb.self = sb; sb.globalThis = sb;
const ctx = vm.createContext(sb);
const stripEsm = (t) => t.replace(/^export\s.*$/gm, '');
const files = ['kernel-constants.js', 'clock.js', 'clock-seam.js', 'oxydex-util.js', 'oxydex-dsp.js'];
const hashes = {};
for (const f of files) {
  const text = fs.readFileSync(path.join(root, f), 'utf8');
  hashes[f] = crypto.createHash('sha256').update(fs.readFileSync(path.join(root, f))).digest('hex');
  vm.runInContext(stripEsm(text), ctx, { filename: f });
}
const PN = (ctx.OxyDex && ctx.OxyDex.processNight) || (ctx.OxyDex && ctx.OxyDex._bare && ctx.OxyDex._bare.processNight);
if (typeof PN !== 'function') throw new Error('not found in the shipped code: processNight');

const T0 = Date.UTC(2020, 0, 1, 22, 0, 0);
const num = (v) => (v == null || !isFinite(v) ? null : v);
const out = fs.openSync(outFile, 'wx');
fs.writeSync(out, JSON.stringify({ header: true, hashes, node: process.version }) + '\n');
const list = fs.readFileSync(listFile, 'utf8').split('\n').filter((x) => x);
for (const inp of list) {
  const rec = { name: path.basename(inp) };
  const t1 = Date.now();
  try {
    const { s, p } = JSON.parse(fs.readFileSync(inp, 'utf8'));
    const rows = new Array(s.length);
    for (let i = 0; i < s.length; i++) {
      const tMs = T0 + i * 1000;
      rows[i] = { tMs, t: new Date(tMs), spo2: num(s[i]), hr: p && i < p.length ? num(p[i]) : null, motion: 0 };
    }
    rec.n_in = s.length;
    rec.pulse_given = !!(p && p.length);
    const n = PN(rows, 'series.csv');
    const st = (n && n.stats) || {};
    const o4 = (n && n.odi4) || {};
    const o3 = (n && n.odi3) || {};
    rec.n_rows = rows.length;
    rec.trim_head = st.sensorWarmupTrimmed || 0;
    rec.trim_tail = st.sensorCooldownTrimmed || 0;
    rec.hr_cleaned = st.artifactHrCleaned || 0;
    rec.spo2_oor = st.spo2OutOfRange || 0;
    rec.odi4_count = num(o4.count);
    rec.odi4_rate = num(o4.rate);
    rec.odi4_ungated = o4.countUngated == null ? num(o4.count) : num(o4.countUngated);
    rec.odi4_art = o4.artifactExcluded || 0;
    rec.odi3_count = num(o3.count);
    rec.odi3_rate = num(o3.rate);
    rec.a0 = n && n.ahiEst ? num(n.ahiEst.ahiODI4) : null;
    rec.keys = n ? Object.keys(n).length : 0;
  } catch (e) {
    rec.err = String((e && e.message) || e).slice(0, 200);
  }
  rec.ms = Date.now() - t1;
  fs.writeSync(out, JSON.stringify(rec) + '\n');
}
fs.closeSync(out);
