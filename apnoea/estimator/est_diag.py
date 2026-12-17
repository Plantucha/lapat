#!/usr/bin/env python3
# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""est_diag.py -- label-free look at the artifact gate on the prepared stored series (pooled counts per folder), and
the power check of the equality rule on the stored series: faulty ports must differ from the shipped reference.
Usage: python3 -I -B est_diag.py <est dir>    Reads no reference index. Prints no record name.
Status 1 when a faulty port is not found different."""
import json
import os
import re
import shutil
import subprocess
import sys

D = sys.argv[1]
sys.path.insert(0, D)
import est as E  # noqa: E402

W = os.path.join(D, 'eq-stored')
names = [x for x in open(os.path.join(W, 'list.txt')).read().split('\n') if x]


def reasons(ev, p, s):
    onset, nadir, end = ev['start'], ev['nadir_idx'], ev['end']
    n_p = len(p)
    lo, hi = max(0, onset - E.GATE_WIN), min(n_p - 1, end + E.GATE_WIN)
    valid = tot = 0
    for i in range(lo, hi + 1):
        if s[i] is None or p[i] is None:
            continue
        tot += 1
        if E.PULSE_MIN <= p[i] <= E.PULSE_MAX:
            valid += 1
    fall = 0
    for k in range(max(1, onset - 3), min(len(s) - 1, nadir) + 1):
        if s[k - 1] is None or s[k] is None:
            continue
        fall = max(fall, s[k - 1] - s[k])
    edge = False
    if n_p and nadir < n_p:
        pb, pa = p[max(0, onset - 2)], p[min(n_p - 1, nadir)]
        bok = pb is not None and E.PULSE_MIN <= pb <= E.PULSE_MAX
        edge = bok and pa is not None and (pa < E.PULSE_MIN or pa > E.PULSE_MAX or pb - pa >= E.EDGE_PULSE_DROP)
    return fall, (valid / tot if tot else None), edge


G = {}
for path in names:
    g = os.path.basename(path).split('__')[0]
    st = G.setdefault(g, {'rec': 0, 'ev': 0, 'kin': 0, 'perf': 0, 'edge': 0, 'nopulse': 0, 'fall': {},
                          'rec_pulse_none': 0, 'share_out': []})
    j = json.load(open(path))
    s, p = j['s'], j['p']
    st['rec'] += 1
    if sum(1 for v in p if v is not None) == 0:
        st['rec_pulse_none'] += 1
    bl = E.ceiling_baseline(s)
    evs = E.detect_events(s, bl, 3)
    out = 0
    for e in evs:
        fall, pv, edge = reasons(e, p, s)
        st['ev'] += 1
        fk = min(int(fall), 5)
        st['fall'][fk] = st['fall'].get(fk, 0) + 1
        if fall > E.FALL_RATE_MAX:
            st['kin'] += 1
            out += 1
        elif pv is not None and pv < E.PULSE_VALID_FLOOR:
            st['perf'] += 1
            out += 1
        elif edge:
            st['edge'] += 1
            out += 1
        if pv is None:
            st['nopulse'] += 1
    if evs:
        st['share_out'].append(out / len(evs))
print('3 % events before the gate, by the reason the gate takes them out (pooled per folder):')
for g in sorted(G):
    st = G[g]
    so = sorted(st['share_out'])
    med = so[len(so) // 2] if so else None
    print('%-10s recordings %3d (no pulse at all: %d)  events %6d  steep fall %6d  pulse lost %5d  pulse step %4d  '
          'events with no pulse to judge %5d' % (g, st['rec'], st['rec_pulse_none'], st['ev'], st['kin'], st['perf'],
                                                 st['edge'], st['nopulse']))
    print('           steepest fall in one second (points: count): %s' % ', '.join(
        '%s%d: %d' % ('>=' if k == 5 else '', k, st['fall'][k]) for k in sorted(st['fall'])))
    if so:
        print('           share of a recording\'s events taken out: median %.2f, lowest %.2f, highest %.2f; recordings '
              'with over half taken out: %d' % (med, so[0], so[-1], sum(1 for x in so if x > 0.5)))

print('power check on the stored series (each faulty port must differ from the shipped reference):')
src = open(os.path.join(D, 'est.py')).read()
faults = [('entry-strict', 'if v <= b - drop:', 'if v < b - drop:'),
          ('gate-win-9', 'GATE_WIN = 10', 'GATE_WIN = 9'),
          ('fill-59', 'MIN_FILL = 60 ', 'MIN_FILL = 59 '),
          ('length-11', 'MIN_SEC = 10 ', 'MIN_SEC = 11 '),
          ('edge-41', 'EDGE_PULSE_DROP = 40', 'EDGE_PULSE_DROP = 41'),
          ('fall-2.5', 'FALL_RATE_MAX = 1.5', 'FALL_RATE_MAX = 2.5'),
          ('pulse-floor', 'pulse_valid < PULSE_VALID_FLOOR', 'pulse_valid <= PULSE_VALID_FLOOR'),
          ('centile-95', 'PCT = 90 ', 'PCT = 95 '),
          ('window-301', '\nWIN = 300 ', '\nWIN = 301 '),
          ('close-inclusive', 'if v > b - drop:', 'if v >= b - drop:'),
          ('missing-counted', 'dur = end_raw - start - miss', 'dur = end_raw - start'),
          ('round-even', 'rounding=ROUND_HALF_UP', "rounding='ROUND_HALF_EVEN'")]
P = os.path.join(D, 'eq-power-stored')
found = 0
for name, old, new in faults:
    assert src.count(old) == 1, name
    d = os.path.join(P, name)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'est.py'), 'w').write(src.replace(old, new))
    shutil.copy(os.path.join(D, 'est_eq.py'), d)
    for f in ('list.txt', 'ref.jsonl'):
        shutil.copy(os.path.join(W, f), d)
    subprocess.run([sys.executable, '-I', '-B', os.path.join(d, 'est_eq.py'), 'py', d], capture_output=True, text=True)
    r = subprocess.run([sys.executable, '-I', '-B', os.path.join(d, 'est_eq.py'), 'cmp', d], capture_output=True, text=True)
    last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip()[-200:]
    print('  %-16s rc %d  %s' % (name, r.returncode, last))
    # found: the comparison ran to its end and gave fewer equal series than series (an error in a stage is no find)
    found += 1 if r.returncode == 1 and re.match(r'RESULT: \d+ of \d+ series equal$', last) else 0
print('faulty ports found different: %d of %d' % (found, len(faults)))
if found != len(faults):
    print('stop: a faulty port was not found different: the equality check has no power for it on these series')
    sys.exit(1)
