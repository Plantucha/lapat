// Copyright 2026 Michal Planicka
// SPDX-License-Identifier: Apache-2.0
// sarm.mjs -- estimated sleep hours of a stored series, from the RELEASED oximeter formula, run unchanged.
// Usage: node sarm.mjs <release root> <list file: one input path per line> <output jsonl>
// Input file: {"s":[number|null,...],"p":[number|null,...]} (one value a second, as stored). Reads no reference and
// no stage label. The wrapper applies the input rule of point 2.4 of the pre-statement itself: each value is rounded
// to a whole number (a half goes up), then the limits are applied to the rounded value; a series with no pulse at
// all (no pulse list, or an empty one) gets a pulse list of the same length with every second missing; a series
// with an element that is no number and not missing is refused.
// The release code is imported, never copied: stageNight() and figures() of examples/my_night.mjs.
// The four files of the stager are pinned: with another file the wrapper stops with status 3 and writes nothing.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { pathToFileURL } from 'node:url';

const [root, listFile, outFile] = process.argv.slice(2);
const PINNED = {
  'examples/my_night.mjs': 'b69dee5d22f1a21b3c23a0e4a7f65b648840e226f684a7d2bc6b951da8d9e507',
  'features/oximeter/stage-lab-oxyblocks.mjs': '76a218694578cfc77e24e8ad8667249baaa2e4d581aa5ca52e2d095b4ec04da2',
  'formulas/stage_ref.mjs': '411b11a7703e466f3d87fab827c571a4256eb03fa4882d5fedd59ea8d49b8323',
  'formulas/oximeter/oxy-two-pass-f4-dis-2026-11-24.json': 'c0e28fd2da9f7a04833257a5d96098d269eaf210e08fc5eaaceef7c653638aaf'
};
const MODEL = path.join(root, 'formulas', 'oximeter', 'oxy-two-pass-f4-dis-2026-11-24.json');
const MIN_SECONDS = 3600; /* under one hour the stager refuses; the wrapper says so itself, before the stager runs */
const MIN_VALID = 0.5; /* under half of the seconds measured: the same */
const hashes = {};
for (const f of Object.keys(PINNED)) {
  hashes[f] = crypto.createHash('sha256').update(fs.readFileSync(path.join(root, f))).digest('hex');
  if (hashes[f] !== PINNED[f]) {
    console.error('stop: not the pinned file of the stager: ' + f);
    process.exit(3);
  }
}
const { stageNight, figures } = await import(pathToFileURL(path.join(root, 'examples', 'my_night.mjs')).href);
const model = JSON.parse(fs.readFileSync(MODEL, 'utf8'));

/* point 2.4: the value is rounded to a whole number first (a half goes up). The limits are those of onSeconds() of the
   release example (saturation 50 to 100, pulse 30 to 200; the stager runs unchanged, so its pulse limit is 200 and
   not the 220 of the estimators), applied to the rounded value: outside them a value is not a measurement.
   An element is a number or a missing value (null). Any other element (a text, true, a list, an object) is a fault
   of the input file: the series is refused. A number that is not finite is outside the limits. */
function grid(v, lo, hi) {
  const d = new Float64Array(v.length).fill(NaN);
  for (let i = 0; i < v.length; i++) {
    const x = v[i];
    if (x == null) continue;
    if (typeof x !== 'number') throw new Error('wrapper: a value that is no number and not missing');
    const r = Math.floor(x + 0.5);
    if (r >= lo && r <= hi) d[i] = r;
  }
  return d;
}

function share(d) {
  let k = 0;
  for (let i = 0; i < d.length; i++) if (Number.isFinite(d[i])) k++;
  return d.length ? k / d.length : 0;
}

/* the sum of the measured values of a series as the stager gets it: a test can then see the values themselves */
function total(d) {
  let k = 0;
  for (let i = 0; i < d.length; i++) if (Number.isFinite(d[i])) k += d[i];
  return k;
}

function sleepOf(s, p) {
  if (!Array.isArray(s)) throw new Error('wrapper: no saturation list');
  const none = p == null || (Array.isArray(p) && p.length === 0);
  if (!none && (!Array.isArray(p) || p.length !== s.length)) throw new Error('wrapper: the pulse list has another length');
  if (s.length < MIN_SECONDS) throw new Error('wrapper: under one hour of series');
  const spo2 = grid(s, 50, 100);
  const pulse = none ? new Float64Array(s.length).fill(NaN) : grid(p, 30, 200);
  const valid = share(spo2);
  if (valid < MIN_VALID) throw new Error('wrapper: under half of the seconds measured');
  const r = stageNight({ spo2, pulse, step: 1, seconds: s.length }, model);
  const q = figures(r.stages);
  return {
    est_sleep_h: q.asleep / 60, scored_epochs: q.scored, epochs: r.stages.length, valid: r.valid,
    pulse_given: !none, pulse_valid: share(pulse), sat_sum: total(spo2), pulse_sum: total(pulse)
  };
}

const out = fs.openSync(outFile, 'wx');
fs.writeSync(out, JSON.stringify({ header: true, hashes, node: process.version }) + '\n');
for (const inp of fs.readFileSync(listFile, 'utf8').split('\n').filter((x) => x)) {
  const rec = { name: path.basename(inp) };
  try {
    const { s, p } = JSON.parse(fs.readFileSync(inp, 'utf8'));
    Object.assign(rec, sleepOf(s, p));
  } catch (e) {
    rec.est_sleep_h = null;
    rec.refused = String((e && e.message) || e).slice(0, 160);
  }
  fs.writeSync(out, JSON.stringify(rec) + '\n');
}
fs.closeSync(out);
