#!/usr/bin/env python3
# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""est_eq.py -- equality check of the port (est.py) against the shipped detector primitives (est_ref.mjs).
Reads no reference index. Stages:
  gen-synth  <work>          seeded synthetic series -> <work>/in/synth-NNNN.json, <work>/list.txt
  gen-stored <work>          the stored series of the study, prepared -> <work>/in/<name>.json, <work>/list.txt
  py         <work>          the port on every input -> <work>/py.jsonl
  cmp        <work>          <work>/py.jsonl against <work>/ref.jsonl -> pooled counts on stdout, <work>/detail.tsv
"""
import glob
import hashlib
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import est as E  # noqa: E402

STORED = ('ref', 'ref-isl', 'ref-apsaa', 'ref-ipa')
ROOT = os.environ['APNOEA_ROOT']
# SHA-256 of the five app files at the commit of section 0 of the pre-statement (68f1f6ff6). The reference side
# writes the hashes of the files it ran into its header; `cmp` stops on any difference.
PINNED = {
    'kernel-constants.js': '0050ad3f9dc738121e9bccabbcc77cc95f5528f782f1a8978eada8ef436e2fa2',
    'clock.js': '14cfe2fde372afd0cd717e082f90392bb4189ca7615ad0ec42afbf6d1e9be511',
    'clock-seam.js': '2f0de1c7c5c7e0446e6c67325b746b1d6bd1a074977fcaa60f5ce616ba12161e',
    'oxydex-util.js': '9b2280a2b3048d4deb78a1a2477ec1c355d72fd4ce4515f6ae8fa133f5406556',
    'oxydex-dsp.js': 'e46623f70011781215f45c330965dd8a269cd66211d611e9c38dea5ed4150fd6',
}
KEYS = ('n_measured', 'bl_hash', 'odi3_count', 'odi3_rate', 'odi4_count', 'odi4_rate', 'odi3_ungated', 'odi4_ungated',
        'a0', 'ev3', 'ev4')


def synth_one(rng, k):
    n = rng.choice([1, 30, 59, 60, 61, 299, 300, 301, 302, 900, 2000, 4000, 6000, 9000])
    base = rng.choice([93, 94, 95, 96, 97, 98, 99])
    quant = rng.random() < 0.5
    s = []
    drift = 0.0
    for i in range(n):
        drift += rng.gauss(0, 0.01)
        drift = max(-2.0, min(2.0, drift))
        s.append(base + drift + (0 if quant else rng.gauss(0, 0.3)))
    pb = rng.choice([48, 55, 62, 70, 85, 100])
    p = [pb + rng.gauss(0, 1.5) for _ in range(n)]
    n_dips = rng.choice([0, 1, 3, 10, 30, 80]) if n >= 300 else rng.choice([0, 1])
    for _ in range(n_dips):
        at = rng.randrange(0, max(1, n - 5))
        depth = rng.choice([1.5, 2, 2.6, 3, 3.4, 4, 4.5, 6, 9, 15, 30])
        down = rng.choice([0.25, 0.5, 1, 1.5, 2, 3, 6])
        up = rng.choice([0.25, 0.5, 1, 2, 4])
        hold = rng.choice([0, 3, 6, 8, 9, 10, 11, 15, 25, 45, 90])
        i = at
        d = 0.0
        while d < depth and i < n:
            d = min(depth, d + down)
            s[i] -= d
            i += 1
        for _ in range(hold):
            if i >= n:
                break
            s[i] -= depth
            i += 1
        while d > 0 and i < n:
            d = max(0.0, d - up)
            s[i] -= d
            i += 1
        r = rng.random()
        if r < 0.15:                                  # pulse step at the edge
            step = rng.choice([20, 39, 40, 41, 60])
            for j in range(max(0, at - 1), min(n, at + 40)):
                if p[j] is not None:
                    p[j] -= step
        elif r < 0.30:                                # pulse lost around the event
            a = max(0, at - rng.choice([0, 5, 12, 20]))
            b = min(n, i + rng.choice([0, 5, 12, 20]))
            fill = rng.choice([0, None, 250, 12])
            for j in range(a, b):
                if rng.random() < rng.choice([0.4, 0.5, 0.6, 1.0]):
                    p[j] = fill
    for _ in range(rng.choice([0, 0, 1, 2, 5])):       # gaps in the saturation
        ln = rng.choice([1, 2, 5, 30, 120, 241, 300, 301, 400, 700])
        at = rng.randrange(0, max(1, n))
        fill = rng.choice([None, None, float('nan'), 0.0, 37.0, 49.4, 49.5, 100.4, 100.6, 127.0])
        for j in range(at, min(n, at + ln)):
            s[j] = fill
    for _ in range(rng.choice([0, 0, 1, 3])):          # gaps in the pulse
        ln = rng.choice([1, 5, 30, 300, 2000])
        at = rng.randrange(0, max(1, n))
        for j in range(at, min(n, at + ln)):
            p[j] = None
    if rng.random() < 0.05:
        p = [None] * n
    if rng.random() < 0.03:
        s = [None] * n
    if rng.random() < 0.3:                             # values at an exact half, where the rounding rule decides
        s = [v if (v is None or v != v) else round(v * 2) / 2 for v in s]
        p = [v if (v is None or v != v) else round(v * 2) / 2 for v in p]
    if rng.random() < 0.05:
        p = []                                         # a series with no pulse at all
    return s, p


def _raw(vals):
    """Raw values for the input file: a float as it is, a missing value (None or NaN) as null."""
    return [None if (v is None or v != v) else float(v) for v in vals]


def write_input(path, s, p):
    """The input file holds the RAW values. Each side of the check applies the input rule of point 2.4 itself."""
    with open(path, 'w') as f:
        json.dump({'s': _raw(s), 'p': _raw(p)}, f, separators=(',', ':'), allow_nan=False)


def gen_synth(work, count=400, seed=20261215):
    os.makedirs(os.path.join(work, 'in'), exist_ok=True)
    rng = random.Random(seed)
    names = []
    for k in range(count):
        s, p = synth_one(rng, k)
        path = os.path.join(work, 'in', 'synth-%04d.json' % k)
        write_input(path, s, p)
        names.append(path)
    # Series whose rate is at an exact tie of the one-decimal rounding: 4 h measured and an odd count of slow dips
    # give a rate of k / 4 (.25 or .75). A port that rounds a tie another way differs here.
    for k in (1, 3, 5, 7, 9, 11):
        s = [96.0] * 14400
        for q in range(k):
            at = 1000 + 1000 * q
            for j, v in enumerate([95, 94, 93] + [92] * 17 + [93, 94, 95]):
                s[at + j] = float(v)
        path = os.path.join(work, 'in', 'synth-tie-%02d.json' % k)
        write_input(path, s, [60.0] * 14400)
        names.append(path)
    open(os.path.join(work, 'list.txt'), 'w').write('\n'.join(names) + '\n')
    print('synthetic series written:', len(names))


def gen_stored(work):
    import numpy as np
    os.makedirs(os.path.join(work, 'in'), exist_ok=True)
    names = []
    for d in STORED:
        fs = sorted(glob.glob('%s/%s/sig/*.npz' % (ROOT, d)))
        for f in fs:
            z = np.load(f, allow_pickle=False)
            path = os.path.join(work, 'in', '%s__%s.json' % (d, os.path.basename(f)[:-4]))
            write_input(path, z['spo2'].astype('float64').tolist(), z['pulse'].astype('float64').tolist())
            names.append(path)
        print('stored series written:', d, len(fs))
    open(os.path.join(work, 'list.txt'), 'w').write('\n'.join(names) + '\n')


def ev_row(e):
    return [e['start'], e['nadir_idx'], e['end'], e['nadir'], e['dur'], e['missing'], e['baseline']]


def run_py(work):
    names = [x for x in open(os.path.join(work, 'list.txt')).read().split('\n') if x]
    with open(os.path.join(work, 'py.jsonl'), 'w') as out:
        for path in names:
            j = json.load(open(path))
            s, p = E.prepare(j['s'], j['p'])              # the port's own input rule, on the raw values
            d = E.dips(s, p)
            blh = hashlib.sha256(','.join('n' if v is None else str(v) for v in d['bl']).encode()).hexdigest()
            rec = {'name': os.path.basename(path), 'n_measured': d['n_measured'], 'bl_hash': blh,
                   'odi3_count': d['odi3_count'], 'odi3_rate': d['odi3_rate'], 'odi4_count': d['odi4_count'],
                   'odi4_rate': d['odi4_rate'], 'odi3_ungated': d['odi3_ungated'], 'odi4_ungated': d['odi4_ungated'],
                   'a0': d['a0'], 'ev3': [ev_row(e) for e in d['odi3_events']], 'ev4': [ev_row(e) for e in d['odi4_events']]}
            out.write(json.dumps(rec) + '\n')
    print('port ran on', len(names), 'series')


def cmp(work):
    ref = {}
    header = None
    for line in open(os.path.join(work, 'ref.jsonl')):
        j = json.loads(line)
        if j.get('header'):
            header = j
        else:
            ref[j['name']] = j
    py = {}
    for line in open(os.path.join(work, 'py.jsonl')):
        j = json.loads(line)
        py[j['name']] = j
    got = (header or {}).get('hashes') or {}
    pin_ok = (got == PINNED)
    print('reference source hashes (each must be the pinned one):')
    for k in sorted(set(got) | set(PINNED)):
        print('  %s %s %s' % ('ok  ' if got.get(k) == PINNED.get(k) else 'FAIL', got.get(k), k))
    if not pin_ok:
        print('RESULT: the reference did not run the pinned app files: no comparison')
        return 1
    print('series: port %d, reference %d, in both %d' % (len(py), len(ref), len(set(py) & set(ref))))
    groups = {}
    diff_fields = {}
    with open(os.path.join(work, 'detail.tsv'), 'w') as det:
        for name in sorted(set(py) | set(ref)):
            g = name.split('__')[0] if '__' in name else 'synthetic'
            st = groups.setdefault(g, {'n': 0, 'equal': 0, 'ev3': 0, 'ev4': 0, 'ungated3': 0, 'ungated4': 0, 'no_rate': 0,
                                       'artifact3': 0, 'artifact4': 0})
            st['n'] += 1
            a, b = py.get(name), ref.get(name)
            bad = [k for k in KEYS if a is None or b is None or a[k] != b[k]]
            if not bad:
                st['equal'] += 1
            for k in bad:
                diff_fields[k] = diff_fields.get(k, 0) + 1
            if a is not None:
                st['ev3'] += len(a['ev3'])
                st['ev4'] += len(a['ev4'])
                st['ungated3'] += a['odi3_ungated']
                st['ungated4'] += a['odi4_ungated']
                st['artifact3'] += a['odi3_ungated'] - len(a['ev3'])
                st['artifact4'] += a['odi4_ungated'] - len(a['ev4'])
                if a['odi3_rate'] is None:
                    st['no_rate'] += 1
            det.write('%s\t%s\n' % (name, ','.join(bad) if bad else 'equal'))
    tot_n = tot_eq = 0
    for g in sorted(groups):
        st = groups[g]
        tot_n += st['n']
        tot_eq += st['equal']
        print('%-10s series %4d  equal %4d  events 3%% %6d (taken out as artifact %5d)  4%% %6d (artifact %5d)  no rate %d'
              % (g, st['n'], st['equal'], st['ev3'], st['artifact3'], st['ev4'], st['artifact4'], st['no_rate']))
    print('fields that differ:', diff_fields if diff_fields else 'none')
    print('RESULT: %d of %d series equal' % (tot_eq, tot_n))
    return 0 if (tot_eq == tot_n and tot_n > 0 and len(py) == len(ref)) else 1


if __name__ == '__main__':
    stage, work = sys.argv[1], sys.argv[2]
    if stage == 'gen-synth':
        gen_synth(work)
    elif stage == 'gen-stored':
        gen_stored(work)
    elif stage == 'py':
        run_py(work)
    elif stage == 'cmp':
        sys.exit(cmp(work))
    else:
        sys.exit('unknown stage')
