#!/usr/bin/env python3
# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""est_eq2.py -- second synthetic set of the equality check, aimed at the artifact gate (pulse window, pulse step,
look-back of the fall), with its power check: every faulty port of the list must differ from the shipped reference.
Usage: python3 -I -B est_eq2.py <est dir> <source root> <work dir (new)> <power dir (new)>
Reads no recording and no reference."""
import os
import random
import shutil
import subprocess
import sys

D, SRC, W, P = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
sys.path.insert(0, D)
import est_eq as Q   # noqa: E402

os.makedirs(os.path.join(W, 'in'))
rng = random.Random(2026121502)
names = []
for k in range(400):
    n = 1700
    s = [96] * n
    p = [rng.choice([70, 80, 90])] * n
    for q in range(7):
        at = 150 + 220 * q + rng.randrange(0, 20)
        depth = rng.choice([3, 4, 4, 5, 6])
        hold = rng.choice([7, 8, 9, 10, 11, 12, 17, 25])
        i = at
        for d in range(1, depth):
            s[i] = 96 - d
            i += 1
        first_low = i
        for _ in range(hold):
            s[i] = 96 - depth
            i += 1
        for d in range(depth - 1, 0, -1):
            s[i] = 96 - d
            i += 1
        end = i
        r = rng.random()
        if r < 0.30:                                   # pulse lost over about half of the window
            a = at - rng.randrange(0, 16)
            b = end + rng.randrange(0, 16)
            width = (b - a) // 2 + rng.randrange(-3, 4)
            start = rng.choice([a, b - width, a + rng.randrange(0, max(1, b - a - width))])
            fill = rng.choice([0, 0, 250, 12])
            for j in range(max(0, start), min(n, start + max(0, width))):
                p[j] = fill
            if rng.random() < 0.3:
                for j in range(max(0, a), min(n, a + rng.randrange(1, 8))):
                    p[j] = None
        elif r < 0.60:                                 # pulse step near the start or the lowest point
            j0 = rng.choice([at - 2, at - 1, at, at + 1, at + 2, first_low - 2, first_low - 1, first_low, first_low + 1])
            step = rng.choice([39, 40, 41])
            base = p[j0 - 5]
            for j in range(j0, min(n, end + 30)):
                p[j] = base - step
        elif r < 0.80:                                 # a fall of 2 before the event
            j0 = at - rng.choice([1, 2, 3, 4, 5, 6])
            s[j0] = 98
        elif r < 0.88:                                 # a missing second inside the event
            s[first_low + rng.randrange(0, hold)] = None
    path = os.path.join(W, 'in', 'gate-%04d.json' % k)
    Q.write_input(path, s, p)
    names.append(path)
open(os.path.join(W, 'list.txt'), 'w').write('\n'.join(names) + '\n')
r = subprocess.run(['node', os.path.join(D, 'est_ref.mjs'), SRC, os.path.join(W, 'list.txt'), os.path.join(W, 'ref.jsonl')],
                   capture_output=True, text=True)
if r.returncode != 0:
    print('node failed', r.stderr[-400:])
    sys.exit(2)
Q.run_py(W)
rc = Q.cmp(W)
print('compare rc=%d' % rc)

src = open(os.path.join(D, 'est.py')).read()
faults = [('gate-win-9', 'GATE_WIN = 10', 'GATE_WIN = 9'),
          ('gate-win-11', 'GATE_WIN = 10', 'GATE_WIN = 11'),
          ('gate-hi', 'hi = min(n_p - 1, end + GATE_WIN)', 'hi = min(n_p - 1, end)'),
          ('gate-lo', 'lo = max(0, onset - GATE_WIN)', 'lo = max(0, onset)'),
          ('pulse-floor-0.45', 'PULSE_VALID_FLOOR = 0.5', 'PULSE_VALID_FLOOR = 0.45'),
          ('pulse-floor-incl', 'pulse_valid < PULSE_VALID_FLOOR', 'pulse_valid <= PULSE_VALID_FLOOR'),
          ('pulse-band', 'PULSE_MIN, PULSE_MAX = 30, 220', 'PULSE_MIN, PULSE_MAX = 0, 220'),
          ('edge-41', 'EDGE_PULSE_DROP = 40', 'EDGE_PULSE_DROP = 41'),
          ('edge-39', 'EDGE_PULSE_DROP = 40', 'EDGE_PULSE_DROP = 39'),
          ('edge-strict', '>= EDGE_PULSE_DROP', '> EDGE_PULSE_DROP'),
          ('edge-before', 'p_before = p[max(0, onset - 2)]', 'p_before = p[max(0, onset - 1)]'),
          ('edge-before-3', 'p_before = p[max(0, onset - 2)]', 'p_before = p[max(0, onset - 3)]'),
          ('fall-from-2', 'a = max(1, onset - 3)', 'a = max(1, onset - 2)'),
          ('fall-from-4', 'a = max(1, onset - 3)', 'a = max(1, onset - 4)'),
          ('fall-2.5', 'FALL_RATE_MAX = 1.5', 'FALL_RATE_MAX = 2.5'),
          ('no-gate', 'ev = [e for e in ev_all if not is_artifact(e, p, s)]', 'ev = ev_all'),
          ('missing-counted', 'dur = end_raw - start - miss', 'dur = end_raw - start')]
found = 0
print('power check on the second synthetic set:')
for name, old, new in faults:
    assert src.count(old) == 1, name
    d = os.path.join(P, name)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'est.py'), 'w').write(src.replace(old, new))
    shutil.copy(os.path.join(D, 'est_eq.py'), d)
    for f in ('list.txt', 'ref.jsonl'):
        shutil.copy(os.path.join(W, f), d)
    subprocess.run([sys.executable, '-I', '-B', os.path.join(d, 'est_eq.py'), 'py', d], capture_output=True, text=True)
    c = subprocess.run([sys.executable, '-I', '-B', os.path.join(d, 'est_eq.py'), 'cmp', d], capture_output=True, text=True)
    last = c.stdout.strip().splitlines()[-1] if c.stdout.strip() else c.stderr.strip()[-200:]
    print('  %-18s rc %d  %s' % (name, c.returncode, last))
    found += 1 if c.returncode != 0 else 0
print('faulty ports found different: %d of %d' % (found, len(faults)))
sys.exit(0 if (rc == 0 and found == len(faults)) else 1)
