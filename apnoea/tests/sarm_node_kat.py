# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# sarm_node_kat.py -- known-answer test of the stager wrapper sarm.mjs. Made-up series only; reads no recording.
# Usage: python3 -I -B sarm_node_kat.py <sarm.mjs> <release root> <work dir (made new)>
# The expected sleep time comes from a second, direct call of the released stager (direct.mjs, written here), with the
# input rule of point 2.4 (whole numbers, a half goes up; then the limits; an all-missing pulse list for a series with
# no pulse) applied by this file in its own code (decimal arithmetic), not by the wrapper.
import decimal
import hashlib
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys

wrapper, root, work = sys.argv[1:4]
os.makedirs(work)
MODEL = 'formulas/oximeter/oxy-two-pass-f4-dis-2026-11-24.json'
FILES = ('examples/my_night.mjs', 'features/oximeter/stage-lab-oxyblocks.mjs', 'formulas/stage_ref.mjs', MODEL)
n_ok = 0
bad = []


def ck(name, cond):
    global n_ok
    if cond:
        n_ok += 1
    else:
        bad.append(name)


DIRECT = r"""
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const [root, inp] = process.argv.slice(2);
const { stageNight, figures } = await import(pathToFileURL(path.join(root, 'examples', 'my_night.mjs')).href);
const model = JSON.parse(fs.readFileSync(path.join(root, 'formulas', 'oximeter', 'oxy-two-pass-f4-dis-2026-11-24.json'), 'utf8'));
const { s, p } = JSON.parse(fs.readFileSync(inp, 'utf8'));
const arr = (v) => Float64Array.from(v, (x) => (x == null ? NaN : x));
const r = stageNight({ spo2: arr(s), pulse: p ? arr(p) : null, step: 1, seconds: s.length }, model);
const q = figures(r.stages);
console.log(JSON.stringify({ asleep_min: q.asleep, scored: q.scored, valid: r.valid }));
"""
direct_path = os.path.join(work, 'direct.mjs')
open(direct_path, 'w').write(DIRECT)


def night(n, seed):
    """A made-up night: whole percent with slow drift and blocks of dips; pulse with slow waves."""
    rng = random.Random(seed)
    s, p = [], []
    for t in range(n):
        base = 96 + (1 if (t // 900) % 3 == 0 else 0)
        dip = 0
        if (t // 1800) % 2 == 1 and t % 75 < 25:
            dip = 4 + (t // 75) % 3
        s.append(int(base - dip + (1 if rng.random() < 0.1 else 0)))
        p.append(int(round(58 + 6 * math.sin(t / 700.0) + (8 if dip else 0) + rng.choice((-1, 0, 0, 1)))))
    return s, p


def put(name, s, p):
    path = os.path.join(work, name + '.json')
    json.dump({'s': s, 'p': p}, open(path, 'w'))
    return path


def whole(v):
    """A half goes up, in decimal arithmetic (the wrapper uses floor(x + 0.5) in binary)."""
    return int(decimal.Decimal(repr(float(v))).quantize(decimal.Decimal(1), rounding=decimal.ROUND_HALF_UP))


def rule24(s, p):
    """The series as point 2.4 wants the stager to get it."""
    cs = [None if v is None else (whole(v) if 50 <= whole(v) <= 100 else None) for v in s]
    if p is None or len(p) == 0:
        return cs, [None] * len(s)
    return cs, [None if v is None else (whole(v) if 30 <= whole(v) <= 200 else None) for v in p]


N = 4 * 3600
s0, p0 = night(N, 11)
cases = {}
cases['night'] = put('night', s0, p0)
# values at and beyond the limits: 49 and 101 are no saturation, 50 and 100 are; 29 and 201 are no pulse, 30 and 200 are
s1, p1 = list(s0), list(p0)
for a, v in ((600, 49), (1200, 50), (1800, 101), (2400, 100)):
    for t in range(a, a + 600):
        s1[t] = v
for a, v in ((3600, 29), (4200, 30), (4800, 201), (5400, 200)):
    for t in range(a, a + 600):
        p1[t] = v
cases['edges'] = put('edges', s1, p1)
s1c = [None if v in (49, 101) else v for v in s1]
p1c = [None if v in (29, 201) else v for v in p1]
edges_clean = put('edges-clean', s1c, p1c)
cases['nopulse'] = put('nopulse', s0, [])
cases['nullpulse'] = put('nullpulse', s0, None)
nopulse_direct = put('nopulse-direct', *rule24(s0, []))
nopulse_old = put('nopulse-old', s0, None)       # the direct call with no pulse object at all: for one printed note only
# values that are not whole. Each second is the whole night plus a part of -0.5, 0.375, -0.25 or 0.25: point 2.4 gives
# the whole night back, and the series as it is has a different value in every second
PARTS = (-0.5, 0.375, -0.25, 0.25)
sf = [v + PARTS[t % 4] for t, v in enumerate(s0)]
pf = [v + PARTS[(t + 1) % 4] for t, v in enumerate(p0)]
cases['frac'] = put('frac', sf, pf)
# values that are not whole, at the limits: 49.5 is 50 and 100.25 is 100 (measured); 49.25 is 49 and 100.5 is 101 (not);
# 29.5 is 30 and 200.25 is 200 (a pulse); 29.25 is 29 and 200.5 is 201 (no pulse)
s2, p2 = list(s0), list(p0)
for a, v in ((600, 49.5), (1200, 49.25), (1800, 100.25), (2400, 100.5)):
    for t in range(a, a + 600):
        s2[t] = v
for a, v in ((3600, 29.5), (4200, 29.25), (4800, 200.25), (5400, 200.5)):
    for t in range(a, a + 600):
        p2[t] = v
cases['fedges'] = put('fedges', s2, p2)
fedges_clean = put('fedges-clean', *rule24(s2, p2))
# the high pulse limit of the stager is 200 (the estimators have 220): 201, 210, 220 and 220.4 are no pulse for the
# stager; 200.4 and 199.5 are 200
s3, p3 = list(s0), list(p0)
for a, v in ((3600, 201), (4200, 210), (4800, 220), (5400, 220.4), (6000, 200.4), (6600, 199.5)):
    for t in range(a, a + 600):
        p3[t] = v
cases['phigh'] = put('phigh', s3, p3)
phigh_clean = put('phigh-clean', *rule24(s3, p3))
# an element that is no number and not missing: the series is refused
for tag, where, v in (('badtext', 's', '97'), ('badtrue', 'p', True), ('badlist', 's', [97]), ('badobject', 'p', {'v': 60}),
                      ('badfalse', 's', False)):
    sb, pb = list(s0), list(p0)
    (sb if where == 's' else pb)[777] = v
    cases[tag] = put(tag, sb, pb)
BAD = ('badtext', 'badtrue', 'badlist', 'badobject', 'badfalse')
cases['short2400'] = put('short2400', s0[:2400], p0[:2400])
cases['s3599'] = put('s3599', s0[:3599], p0[:3599])
cases['s3600'] = put('s3600', s0[:3600], p0[:3600])
sparse = [v if t % 5 < 2 else None for t, v in enumerate(s0)]                 # 40 % measured
cases['sparse'] = put('sparse', sparse, p0)
half = [v if t < N // 2 else None for t, v in enumerate(s0)]                 # exactly half measured
cases['half'] = put('half', half, p0)
under = list(half)
under[0] = None                                                              # one second under half
cases['underhalf'] = put('underhalf', under, p0)
cases['mismatch'] = put('mismatch', s0, p0[:-1])
cases['mismatch1'] = put('mismatch1', s0, p0[:1])
order = sorted(cases)
list_path = os.path.join(work, 'list.txt')
open(list_path, 'w').write(''.join(cases[k] + '\n' for k in order))


def run_wrapper(rt, lst, out):
    return subprocess.run(['node', wrapper, rt, lst, out], capture_output=True, text=True, timeout=900)


def run_direct(rt, inp):
    r = subprocess.run(['node', direct_path, rt, inp], capture_output=True, text=True, timeout=900)
    if r.returncode != 0:
        return None
    return json.loads(r.stdout.strip().splitlines()[-1])


out_path = os.path.join(work, 'out.jsonl')
r = run_wrapper(root, list_path, out_path)
ck('the wrapper ends with status 0 on the pinned files', r.returncode == 0)
lines = [json.loads(x) for x in open(out_path)] if os.path.exists(out_path) else []
head = lines[0] if lines else {}
rec = {x['name'][:-5]: x for x in lines[1:]}
ck('one line per series, in the order of the list', [x['name'][:-5] for x in lines[1:]] == order)
disk = {f: hashlib.sha256(open(os.path.join(root, f), 'rb').read()).hexdigest() for f in FILES}
ck('the header holds the hashes of the four files as they are on disk', head.get('header') is True and head.get('hashes') == disk)
ck('the header names the version of the runtime', isinstance(head.get('node'), str) and head.get('node', '').startswith('v'))
pins = dict(re.findall(r"'([^']+)': '([0-9a-f]{64})'", open(wrapper).read()))
ck('the pins in the wrapper are those four hashes', pins == disk)


def wrapper_refused(name):
    x = rec.get(name, {})
    return x.get('est_sleep_h') is None and str(x.get('refused', '')).startswith('wrapper: ')


d_night = run_direct(root, cases['night'])
d_edges = run_direct(root, edges_clean)
d_nop = run_direct(root, nopulse_direct)
d_old = run_direct(root, nopulse_old)
d_fed = run_direct(root, fedges_clean)
d_phi = run_direct(root, phigh_clean)
ck('direct calls ran', None not in (d_night, d_edges, d_nop, d_old, d_fed, d_phi))
for tag in BAD:
    ck('an element that is no number and not missing: refused by the wrapper: ' + tag,
       wrapper_refused(tag) and 'no number' in rec[tag]['refused'])
if None not in (d_night, d_edges, d_nop, d_old, d_fed, d_phi):
    print('note: the made-up night with a pulse: %s sleep minutes of %s' % (d_night['asleep_min'], N / 60))
    ck('night: the stager names every epoch of the made-up night with a pulse sleep', d_night['asleep_min'] == N / 60)
    c3s, c3p = rule24(s3, p3)
    ck('high pulse: the rule of this file keeps 200.4 and 199.5 as 200 and drops 201, 210, 220 and 220.4',
       sum(1 for v in c3p if v is None) == 2400 and all(c3p[t] == 200 for t in range(6000, 7200)))
    ck('high pulse: 201, 210, 220 and 220.4 are no pulse for the stager; 200.4 and 199.5 are',
       rec['phigh'].get('pulse_valid') == (N - 2400) / N)
    ck('high pulse: the stager gets the values of point 2.4 (their sums)',
       rec['phigh'].get('pulse_sum') == sum(v for v in c3p if v is not None) and rec['phigh'].get('sat_sum') == sum(s0))
    ck('high pulse: hours equal the direct call on the series of point 2.4',
       rec['phigh'].get('est_sleep_h') == d_phi['asleep_min'] / 60)
    print('note: the stager with an all-missing pulse list and with no pulse object gives %s sleep minutes (%s and %s)'
          % ('the same' if d_nop['asleep_min'] == d_old['asleep_min'] else 'different', d_nop['asleep_min'], d_old['asleep_min']))
    ck('the rule of point 2.4 in this file gives the whole night back from the series that is not whole',
       rule24(sf, pf) == (s0, p0))
    ck('not whole: hours equal those of the whole night', rec['frac'].get('est_sleep_h') == d_night['asleep_min'] / 60)
    # the sleep minutes of the stager do not move with a part of a percent on these made-up nights, so the values that
    # the stager gets are checked themselves, by their sums
    ck('whole night: the sums of the values given to the stager are the sums of the series',
       rec['night'].get('sat_sum') == sum(s0) and rec['night'].get('pulse_sum') == sum(p0))
    ck('not whole: the stager gets the whole values (their sums are those of the whole night, not of the series as it is)',
       rec['frac'].get('sat_sum') == sum(s0) != sum(sf) and rec['frac'].get('pulse_sum') == sum(p0) != sum(pf))
    c2s, c2p = rule24(s2, p2)
    ck('not whole, at the limits: the stager gets the values of point 2.4 (their sums)',
       rec['fedges'].get('sat_sum') == sum(v for v in c2s if v is not None)
       and rec['fedges'].get('pulse_sum') == sum(v for v in c2p if v is not None))
    ck('no pulse: the sum of the pulse values is 0', rec['nopulse'].get('pulse_sum') == 0)
    ck('not whole, at the limits: hours equal the direct call on the series of point 2.4',
       rec['fedges'].get('est_sleep_h') == d_fed['asleep_min'] / 60)
    ck('not whole, at the limits: 49.5 and 100.25 are saturation, 49.25 and 100.5 are not',
       rec['fedges'].get('valid') == (N - 1200) / N == d_fed['valid'])
    ck('not whole, at the limits: 29.5 and 200.25 are a pulse, 29.25 and 200.5 are not',
       rec['fedges'].get('pulse_valid') == (N - 1200) / N)
    ck('night: the count of scored epochs is that of the direct call', rec['night'].get('scored_epochs') == d_night['scored'])
    ck('no pulse list: the same line as an empty pulse list',
       {k: v for k, v in rec['nullpulse'].items() if k != 'name'} == {k: v for k, v in rec['nopulse'].items() if k != 'name'})
    ck('night: hours are the stager minutes over 60', rec['night'].get('est_sleep_h') == d_night['asleep_min'] / 60)
    ck('night: the stager names sleep', d_night['asleep_min'] > 0)
    ck('edges: the made-up series has sleep and other epochs', 0 < d_edges['asleep_min'] < N / 60)
    ck('night: pulse given', rec['night'].get('pulse_given') is True and rec['night'].get('pulse_valid') == 1.0)
    ck('edges: hours equal the direct call on the cleaned series', rec['edges'].get('est_sleep_h') == d_edges['asleep_min'] / 60)
    ck('edges: 49 and 101 are no saturation, 50 and 100 are', rec['edges'].get('valid') == (N - 1200) / N == d_edges['valid'])
    ck('edges: 29 and 201 are no pulse, 30 and 200 are', rec['edges'].get('pulse_valid') == (N - 1200) / N)
    ck('no pulse: hours equal the direct call with a pulse list of the same length and every second missing',
       rec['nopulse'].get('est_sleep_h') == d_nop['asleep_min'] / 60)
    ck('no pulse: said so', rec['nopulse'].get('pulse_given') is False and rec['nopulse'].get('pulse_valid') == 0)
    ck('epochs counted', rec['night'].get('epochs') == N // 30)
ck('40 minutes: refused by the wrapper', wrapper_refused('short2400') and 'one hour' in rec['short2400']['refused'])
ck('3599 s: refused by the wrapper', wrapper_refused('s3599') and 'one hour' in rec['s3599']['refused'])
ck('3600 s: not refused by the wrapper', not str(rec.get('s3600', {}).get('refused', '')).startswith('wrapper: ') and 's3600' in rec)
ck('40 % measured: refused by the wrapper', wrapper_refused('sparse') and 'half' in rec['sparse']['refused'])
ck('one second under half: refused by the wrapper', wrapper_refused('underhalf') and 'half' in rec['underhalf']['refused'])
ck('exactly half measured: not refused by the wrapper', not str(rec.get('half', {}).get('refused', '')).startswith('wrapper: ') and 'half' in rec)
ck('pulse list of another length: refused by the wrapper', wrapper_refused('mismatch') and 'length' in rec['mismatch']['refused'])
ck('pulse list of one value: refused by the wrapper', wrapper_refused('mismatch1') and 'length' in rec['mismatch1']['refused'])
ck('a refused series has no hours', all(x.get('est_sleep_h') is None for x in lines[1:] if 'refused' in x))

# the pooled summary of the sleep-hours run (sarm_sum.py, beside the wrapper) reads the lines as the wrapper writes them
summ = os.path.join(os.path.dirname(os.path.abspath(wrapper)), 'sarm_sum.py')
rs = subprocess.run([sys.executable, '-I', '-B', summ, out_path], capture_output=True, text=True, timeout=300)
n_est = sum(1 for x in lines[1:] if x.get('est_sleep_h') is not None)
n_nop = sum(1 for x in lines[1:] if x.get('est_sleep_h') is not None and x.get('pulse_given') is False)
want = 'ALL n=%d estimate=%d refused=%d ' % (len(lines) - 1, n_est, len(lines) - 1 - n_est)
ck('the summary script reads the file of the wrapper: status 0, the counts of its lines, the count of series with no pulse',
   rs.returncode == 0 and n_nop >= 1
   and any(ln.startswith(want) and ' no_pulse=%d ' % n_nop in ln for ln in rs.stdout.splitlines()))

before = open(out_path, 'rb').read() if os.path.exists(out_path) else b''
r2 = run_wrapper(root, list_path, out_path)
ck('an output file that exists is not written again', r2.returncode != 0 and open(out_path, 'rb').read() == before)

# a copy of the stager with one changed file: the wrapper must stop with status 3 and write nothing
root2 = os.path.join(work, 'root2')
os.makedirs(os.path.join(root2, 'examples'))
shutil.copy(os.path.join(root, 'examples', 'my_night.mjs'), os.path.join(root2, 'examples'))
shutil.copytree(os.path.join(root, 'features', 'oximeter'), os.path.join(root2, 'features', 'oximeter'))
shutil.copytree(os.path.join(root, 'formulas'), os.path.join(root2, 'formulas'))
one = os.path.join(work, 'one.txt')
open(one, 'w').write(cases['night'] + '\n')
c = run_wrapper(root2, one, os.path.join(work, 'copy.jsonl'))
copy_lines = [json.loads(x) for x in open(os.path.join(work, 'copy.jsonl'))] if c.returncode == 0 else []
ck('control: an unchanged copy of the stager runs and gives the same hours',
   len(copy_lines) == 2 and copy_lines[1].get('est_sleep_h') == rec.get('night', {}).get('est_sleep_h') and copy_lines[1].get('est_sleep_h') is not None)
for k, f in enumerate(FILES):
    target = os.path.join(root2, f)
    keep = open(target, 'rb').read()
    open(target, 'ab').write(b'\n')
    outk = os.path.join(work, 'changed%d.jsonl' % k)
    c = run_wrapper(root2, one, outk)
    ck('a changed file of the stager stops the wrapper with status 3 and no output: ' + f,
       c.returncode == 3 and not os.path.exists(outk) and f in c.stderr)
    open(target, 'wb').write(keep)

print('sarm_node_kat: %d checks pass, %d fail' % (n_ok, len(bad)))
for b in bad:
    print('  FAILED:', b)
sys.exit(1 if bad else 0)
