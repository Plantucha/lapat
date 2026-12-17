// Copyright 2026 Michal Planicka
// SPDX-License-Identifier: Apache-2.0
// est_ref.mjs -- reference side of the equality check: runs the SHIPPED detector primitives on raw series.
// Usage: node est_ref.mjs <source root> <list file: one input path per line> <output jsonl>
// Input file: {"s":[number|null,...],"p":[number|null,...]}, raw values. The source files are read, never written.
// The hashes of the source files go into the header; est_eq.py compares them with its pinned values.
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
const get = (name) => {
  // one function of this name, wherever the shipped code keeps it; two different ones are an error, not a choice
  const found = [ctx.OxyDex && ctx.OxyDex[name], ctx.OxyDex && ctx.OxyDex._bare && ctx.OxyDex._bare[name], ctx[name],
    vm.runInContext('typeof ' + name + " === 'function' ? " + name + ' : null', ctx)].filter((f) => typeof f === 'function');
  if (!found.length) throw new Error('not found in the shipped code: ' + name);
  if (found.some((f) => f !== found[0])) throw new Error('more than one function of this name in the shipped code: ' + name);
  return found[0];
};
const baseline = get('computeCeilingBaselineArr');
const detect = get('detectDesatEvents');
const detectGated = get('detectDesatEventsGated');
const detectODI = get('detectODI');
const selfGate = get('selfGateDesat');
const ahi = get('computeAHIestimates');

const ev = (e) => [e.startIdx, e.nadirIdx, e.endIdx, e.nadir, e.durationSec, e.missingSec, e.baseline];
const out = fs.openSync(outFile, 'w');
fs.writeSync(out, JSON.stringify({ header: true, hashes, node: process.version }) + '\n');
const list = fs.readFileSync(listFile, 'utf8').split('\n').filter((x) => x);
for (const inp of list) {
  // The input file holds the RAW values. The input rule of point 2.4 is applied here on its own, with the
  // language's own rounding (Math.round: a half goes up), not with the port's code.
  const raw = JSON.parse(fs.readFileSync(inp, 'utf8'));
  const s = raw.s.map((v) => {
    if (v == null || !Number.isFinite(v)) return null;
    const r = Math.round(v);
    return (r < 50 || r > 100) ? null : r;
  });
  // a series with no pulse at all: an all-missing pulse list of the same length, as the night routine builds it
  const pRaw = raw.p.length === 0 ? new Array(raw.s.length).fill(null) : raw.p;
  if (pRaw.length !== raw.s.length) throw new Error('pulse and saturation differ in length: ' + path.basename(inp));
  const p = pRaw.map((v) => ((v == null || !Number.isFinite(v)) ? null : Math.round(v)));
  let nMeas = 0;
  for (let i = 0; i < s.length; i++) if (s[i] != null && isFinite(s[i])) nMeas++;
  const bl = baseline(s, 300, 90);
  const blHash = crypto.createHash('sha256').update(Array.from(bl, (v) => (v == null ? 'n' : String(v))).join(',')).digest('hex');
  // the composition of processNight: the 4 % count is found ungated, then its artifacts are taken off
  const odi4 = detectODI(s, 4, nMeas, bl);
  const odi3 = detectODI(s, 3, nMeas, bl, p);
  const ev4all = detect(s, { dropPct: 4, exitPct: 4, blArr: bl });
  ev4all.forEach((e) => { e.onset = e.startIdx; selfGate(e, p, s); });
  const art = ev4all.filter((e) => e.artifact).length;
  const odi4Ungated = odi4.count;
  if (odi4.count != null && art) {
    odi4.count = Math.max(0, (odi4.count || 0) - art);
    odi4.rate = +(odi4.count / Math.max(nMeas / 3600, 0.01)).toFixed(1);
  }
  const ev3 = detectGated(s, { dropPct: 3, exitPct: 3, blArr: bl }, p);
  const ev3all = detect(s, { dropPct: 3, exitPct: 3, blArr: bl });
  const a0 = ahi(odi4.rate, null, null, null).ahiODI4;
  fs.writeSync(out, JSON.stringify({
    name: path.basename(inp), n_measured: nMeas, bl_hash: blHash,
    odi3_count: odi3.count, odi3_rate: odi3.rate, odi4_count: odi4.count, odi4_rate: odi4.rate,
    odi3_ungated: ev3all.length, odi4_ungated: odi4Ungated == null ? ev4all.length : odi4Ungated, a0: a0,
    ev3: ev3.map(ev), ev4: ev4all.filter((e) => !e.artifact).map(ev)
  }) + '\n');
}
fs.closeSync(out);
