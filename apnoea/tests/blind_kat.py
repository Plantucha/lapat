#!/usr/bin/env python3
# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""blind_kat.py -- Lapat: known-answer test of the blind-read runner, on made-up rows and made-up series files only.

  python3 -I -B blind_kat.py [folder of run_blind.py]

It reads no recording and no reference of a real set. Each expected figure is made here by hand or by a second,
separate piece of code: the bootstrap by person, the rank correlation, the mean and the median below do not call
the ones of the runner. The weighted kappa of one table line is the one exception (it has its own test on the fit side).
"""
import contextlib
import io
import math
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BLIND = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), 'blind')
sys.path.insert(0, BLIND)
import run_blind as RB      # noqa: E402

E, F, S = RB.E, RB.F, RB.S
N_BOOT = 300
OUT = []


def ok(name, cond):
    OUT.append((name, bool(cond)))


def count_cells(text, skip=('left out',)):
    """The cells of the tables of `text` that hold a digit: a figure or a whole count. Not looked at: the words of a
    small group ('under 10'), the names of the arms, the label columns, and the columns of `skip`."""
    labels = ('test', 'arm', 'split', 'cohort', 'group', 'reason', 'answer', 'stratum left out')
    out = []
    head = None
    for ln in text.split('\n'):
        if not ln.startswith('|'):
            head = None
            continue
        cells = [c.strip() for c in ln.strip().strip('|').split('|')]
        if head is None:
            head = cells
            continue
        if set(ln) <= set('|- '):
            continue
        for h, c in zip(head, cells):
            if h in labels or h.startswith('arm, against') or h in skip:
                continue
            rest = re.sub(r'\bA[0-9][A-Za-z0-9-]*', '', c.replace('not printed (under 10 recordings)', '').replace('under 10', ''))
            if re.search(r'\d', rest):
                out.append((h, c))
    return out


def close(a, b, tol=1e-9):
    return a is not None and b is not None and abs(a - b) <= tol


def h_ranks(v):
    order = sorted(range(len(v)), key=lambda k: v[k])
    r = [0.0] * len(v)
    k = 0
    while k < len(order):
        j = k
        while j + 1 < len(order) and v[order[j + 1]] == v[order[k]]:
            j += 1
        for m in range(k, j + 1):
            r[order[m]] = (k + j) / 2.0 + 1.0
        k = j + 1
    return r


def h_spearman(pairs):
    """Second code of the rank correlation of (estimate, reference) pairs."""
    if len(pairs) < 3:
        return None
    a, b = h_ranks([p[0] for p in pairs]), h_ranks([p[1] for p in pairs])
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    saa, sbb = sum((u - ma) ** 2 for u in a), sum((u - mb) ** 2 for u in b)
    if saa == 0 or sbb == 0:
        return None
    return sum((u - ma) * (w - mb) for u, w in zip(a, b)) / math.sqrt(saa * sbb)


def h_mae(pairs):
    d = sorted(abs(e - r) for e, r in pairs)
    n = len(d)
    return None if n == 0 else (d[n // 2] if n % 2 else (d[n // 2 - 1] + d[n // 2]) / 2.0)


def h_bias(pairs):
    return sum(e - r for e, r in pairs) / len(pairs)


# ---- 1. table and series files -> rows ----

def series(n, nan_at=()):
    s = [96.0] * n
    for start in range(600, n - 100, 300):
        for k in range(40):
            s[start + k] = 90.0
    for k in nan_at:
        s[k] = float('nan')
    p = [60.0 + (k % 7) for k in range(n)]
    return s, p


def part_files():
    import numpy as np
    d = tempfile.mkdtemp()
    made = {}

    def save(name, s, p):
        np.savez(os.path.join(d, name), spo2=np.array(s, dtype='float64'), pulse=np.array(p, dtype='float64'))
        made[name] = (s, p)

    save('a.npz', *series(7200))
    save('b.npz', *series(7200))
    save('c.npz', *series(7200, nan_at=(5000,)))
    s5, _ = series(9000)
    save('e.npz', s5, [])
    save('g.npz', *series(3000))
    lines = [  # rec, age, series
        ('r1', '18', 'a.npz'), ('r2', '17.9', 'b.npz'), ('r3', '40', 'c.npz'), ('r4', '40', 'none.npz'),
        ('r5', '', 'e.npz'), ('r6', '17', 'none2.npz'), ('r7', '40', 'g.npz')]
    table = os.path.join(d, 'table.tsv')
    with open(table, 'w', newline='') as f:
        f.write('\t'.join(RB.COLUMNS) + '\n')
        for k, (rec, age, ser) in enumerate(lines):
            f.write('\t'.join(['kappa', 'kappa', 'q%d' % k, rec, age, 'F', '12.5', '', ser]) + '\n')
    raw = RB.read_table(table)
    ok('files: the made-up table has no fault of form', RB.check_table(raw) == [])
    ok('files: the series files have no fault, two are absent', RB.check_series(table, raw) == ([], 2))
    rows, left, no_age = RB.build_rows(raw, RB.terms_from_file(table))
    ok('files: the recordings that enter are the adult at 18 with 7200 measured seconds and the one with no age',
       sorted(r['id'] for r in rows) == ['kappa/r1', 'kappa/r5'])
    ok('files: left out by the first reason that holds (17.9 years; 7199 seconds; absent file; under 18 before absent)',
       left == {('kappa', 'under 18'): 2, ('kappa', 'no stored series'): 1, ('kappa', 'under 2 h of measured oximetry'): 2})
    ok('files: the row with no stored age is counted', no_age == {'kappa': 1})
    r1 = [r for r in rows if r['id'] == 'kappa/r1'][0]
    t1 = E.terms(*made['a.npz'])
    ok('files: the terms of a row are the terms of its series', all(r1[k] == v for k, v in t1.items()) and t1['odi3u_rate'] > 0)
    ok('files: the references of a row are the cells of the table', r1['ref'] == 12.5 and r1['ref2'] is None and r1['set'] == 'kappa')
    r5 = [r for r in rows if r['id'] == 'kappa/r5'][0]
    ok('files: a series with no pulse gets no pulse term and still its dip terms', r5['rises'] is None and r5['odi3u_rate'] > 0)
    # files of a wrong form
    np.savez(os.path.join(d, 'f2d.npz'), spo2=np.zeros((2, 5)), pulse=np.zeros((2, 5)))
    np.savez(os.path.join(d, 'fint.npz'), spo2=np.zeros(5, dtype='int64'), pulse=np.zeros(5))
    np.savez(os.path.join(d, 'fkey.npz'), spo2=np.zeros(5))
    np.savez(os.path.join(d, 'flen.npz'), spo2=np.zeros(5), pulse=np.zeros(4))
    np.savez(os.path.join(d, 'fobj.npz'), spo2=np.array([1.0, None], dtype=object), pulse=np.zeros(2))
    open(os.path.join(d, 'ftxt.npz'), 'w').write('not an array file\n')
    for name in ('f2d', 'fint', 'fkey', 'flen', 'fobj', 'ftxt'):
        why = RB.series_fault(os.path.join(d, name + '.npz'))
        ok('files: a series file of a wrong form is a fault (%s)' % name, why is not None and why != 'absent')
    bad = [dict(raw[0], series='ftxt.npz'), dict(raw[1], rec='r9', series='a.npz')]
    ok('files: the fault of a series file names its line', RB.check_series(table, bad)[0] == [(2, 'a series file that cannot be read')])
    # the check mode and the real mode, as commands
    me = [sys.executable, '-I', '-B', os.path.join(BLIND, 'run_blind.py')]
    r = subprocess.run(me + ['check', table], capture_output=True, text=True)
    ok('command check: status 0 and the counts, and no recording name in the output',
       r.returncode == 0 and 'lines 7; cohorts 1; strata 1; faults of the table 0; faults of series files 0; absent series files 2' in r.stdout
       and 'r1' not in r.stdout and '12.5' not in r.stdout)
    with open(table, 'a') as f:
        f.write('\t'.join(['kappa', 'kappa', 'q9', 'r1', '40', 'F', 'x77.7', '', 'a.npz']) + '\n')
    r = subprocess.run(me + ['check', table], capture_output=True, text=True)
    ok('command check: a faulty table gives status 1, the line numbers and no cell value',
       r.returncode == 1 and 'line 9: a recording named twice' in r.stdout and '77.7' not in r.stdout)
    out = os.path.join(d, 'out')
    r = subprocess.run(me + ['real', table, d, out, os.path.join(d, 'stamp.py'), os.path.join(d, 'text.md'), d], capture_output=True, text=True)
    ok('command real: with no stamp tool it stops, writes no marker and no out dir',
       r.returncode == 2 and r.stdout.strip() == 'stop: the stamp tool is not there'
       and not os.path.exists(os.path.join(d, RB.MARKER)) and not os.path.exists(out))
    shutil.rmtree(d)


# ---- 2. the two primary tests and the recommendation ----

def made_rows(seed=11):
    rng = random.Random(seed)
    rows = []
    for k in range(30):
        for cohort in (('alpha-1', 'alpha-2') if k < 10 else ('alpha-1',)):
            rows.append({'id': '%s/r%02d' % (cohort, k), 'set': 'alpha', 'cohort': cohort, 'person': 'p%02d' % k,
                         'ref': rng.uniform(0.0, 80.0), 'ref2': None, 'age': 50.0, 'sex': 'F'})
    for k in range(30):
        rows.append({'id': 'beta/r%02d' % k, 'set': 'beta', 'cohort': 'beta', 'person': 'p%02d' % k,
                     'ref': rng.uniform(0.0, 80.0), 'ref2': None, 'age': 50.0, 'sex': 'M'})
    rng.shuffle(rows)                                   # the order of the table must not matter
    return rows, rng


def hand_boot(rows, est_a, est_b, fn, q, n_boot=N_BOOT):
    """Second code of the bootstrap by person: (point, the q-th percentile of the resampled values)."""
    by = {}
    for r in sorted(rows, key=lambda r: r['id']):
        a, b = est_a.get(r['id']), est_b.get(r['id'])
        if a is None or b is None or r['ref'] is None:
            continue
        by.setdefault(r['set'], {}).setdefault(r['person'], []).append((a, b, r['ref']))

    def stat(items):
        a, b = fn([(i[0], i[2]) for i in items]), fn([(i[1], i[2]) for i in items])
        return None if a is None or b is None else a - b

    rng = random.Random(20261215)
    vals = []
    for _ in range(n_boot):
        sample = []
        for s in sorted(by):
            subs = [by[s][p] for p in sorted(by[s])]
            for _j in range(len(subs)):
                sample.extend(subs[rng.randrange(len(subs))])
        v = stat(sample)
        if v is not None:
            vals.append(v)
    vals.sort()
    if not vals:
        return stat([it for s in sorted(by) for p in sorted(by[s]) for it in by[s][p]]), None
    pos = (q / 100) * (len(vals) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(vals) - 1)
    everything = [it for s in sorted(by) for p in sorted(by[s]) for it in by[s][p]]
    return stat(everything), vals[lo] + (vals[hi] - vals[lo]) * (pos - lo)


def part_tests():
    rows, rng = made_rows()
    ref = {r['id']: r['ref'] for r in rows}
    noisy = {i: max(0.0, v + rng.gauss(0, 15)) for i, v in ref.items()}
    est = {'A2b': dict(ref), 'A1-3': noisy, 'A0': {i: v - 20 for i, v in ref.items()}, 'A2a': {i: v + 1 for i, v in ref.items()}}
    pt = RB.primary_tests(rows, est, N_BOOT)
    p1, low1 = hand_boot(rows, est['A2b'], est['A1-3'], h_spearman, 1.25)
    _, low1_95 = hand_boot(rows, est['A2b'], est['A1-3'], h_spearman, 2.5)
    ok('Q1: the point is Spearman of the four-term arm minus that of the plain count, by a second code', close(pt['q1']['point'], p1, 1e-12) and p1 > 0)
    ok('Q1: the lower limit is the 1.25th percentile of the bootstrap by person, by a second code', close(pt['q1']['low'], low1, 1e-12))
    ok('Q1: the lower limit of the runner is not the 2.5th percentile of the second code (the levels can be told apart)',
       abs(low1_95 - low1) > 1e-6 and not close(pt['q1']['low'], low1_95, 1e-9))
    p2, low2 = hand_boot(rows, est['A0'], est['A2a'], h_mae, 1.25)
    ok('Q2: the median absolute error of the shipped estimate minus that of the refitted count is 19 on rows made that way',
       close(pt['q2']['point'], 19.0) and close(pt['q2']['low'], 19.0) and close(pt['q2']['point'], p2) and close(pt['q2']['low'], low2))
    ok('counts: 70 recordings of 60 persons in both tests', (pt['n1'], pt['persons1'], pt['n2'], pt['persons2']) == (70, 60, 70, 60))
    top = [(est['A1-3'][i], v) for i, v in ref.items() if v >= 30]
    ok('bias: the top-band figures are the hand figures, on the recordings at 30 or over',
       pt['top_n'] == len(top) and close(pt['top_a'], 0.0) and close(pt['top_b'], sum(e - r for e, r in top) / len(top)))
    ok('case A (ranks better, no bias): Q1 yes, Q2 yes, the condition holds, recommended A2b',
       pt['read_out'] == {'q1': 'yes', 'q2': 'yes', 'bias_condition': True, 'recommended': 'A2b'})
    est_b = dict(est, **{'A2b': {i: v * 0.5 for i, v in ref.items()}})
    pb = RB.primary_tests(rows, est_b, N_BOOT)
    ok('case B (ranks better, large bias at the severe end): Q1 yes, the condition does not hold, recommended A2a',
       pb['read_out'] == {'q1': 'yes', 'q2': 'yes', 'bias_condition': False, 'recommended': 'A2a'} and pb['top_a'] < -15)
    est_c = dict(est_b, **{'A0': dict(est['A2a'])})
    pc = RB.primary_tests(rows, est_c, N_BOOT)
    ok('case C (as B, and the two arms of Q2 equal): the difference is 0, Q2 no, recommended the dip count',
       pc['q2']['point'] == 0 and pc['q2']['low'] == 0 and pc['read_out']['q2'] == 'no' and pc['read_out']['recommended'] == 'dip count')
    est_r = dict(est, **{'A2b': noisy, 'A1-3': dict(ref)})
    pr = RB.primary_tests(rows, est_r, N_BOOT)
    ok('case R (the plain count ranks better): Q1 no', pr['q1']['point'] < 0 and pr['read_out']['q1'] == 'no')
    pd = RB.primary_tests(rows[:2], est, N_BOOT)
    ok('case D (two recordings): Q1 has no value and counts as not yes, Q2 yes, recommended A2a',
       pd['read_out'] == {'q1': 'no value', 'q2': 'yes', 'bias_condition': any(r['ref'] >= 30 for r in rows[:2]), 'recommended': 'A2a'})
    ok('bias: equal absolute figures hold, a larger one does not, no recording in the band does not (items: first arm, second arm, reference)',
       S.bias_not_larger([(40.0, 30.0, 35.0)]) is True and S.bias_not_larger([(41.0, 30.0, 35.0)]) is False
       and not S.bias_not_larger([(20.0, 20.0, 20.0)]))
    pe = RB.primary_tests([], est, N_BOOT)
    ok('case E (no recording): both tests have no value, the condition does not hold, recommended the dip count',
       pe['read_out'] == {'q1': 'no value', 'q2': 'no value', 'bias_condition': False, 'recommended': 'dip count'})
    holes = dict(est, **{'A1-3': {i: (None if k % 7 == 0 else v) for k, (i, v) in enumerate(sorted(noisy.items()))}})
    ph = RB.primary_tests(rows, holes, N_BOOT)
    ok('a recording without the estimate of one arm is left out of that test only, and counted',
       ph['n1'] == 60 and ph['left1']['no estimate (A1-3)'] == 10 and ph['n2'] == 70 and close(ph['q1']['low'], hand_boot(rows, holes['A2b'], holes['A1-3'], h_spearman, 1.25)[1], 1e-12))
    # the unit that is drawn
    st = RB.subject_strata(rows, est['A2b'])
    ok('subjects: 30 in each stratum, ten of them with two recordings, in the order of the person keys',
       sorted(st) == ['alpha', 'beta'] and [len(st[s]) for s in sorted(st)] == [30, 30]
       and [len(sub) for sub in st['alpha']] == [2] * 10 + [1] * 20)
    one = [r for r in rows if r['cohort'] != 'alpha-2']
    flat = {}
    for r in sorted(one, key=lambda r: (r['set'], r['person'], r['id'])):
        flat.setdefault(r['set'], []).append((est['A1-3'][r['id']], r['ref']))
    a = S.bootstrap_subjects(RB.subject_strata(one, est['A1-3']), S.spearman, n_boot=N_BOOT, level=95.0)
    b = S.bootstrap(flat, S.spearman, n_boot=N_BOOT, level=95.0)
    ok('subjects: with one recording per person the result is that of the bootstrap over recordings', a == b)
    many = RB.boot_many(st, {m: S.MEASURES[m] for m in RB.CI_MEASURES}, N_BOOT, 95.0)
    stn = RB.subject_strata(rows, est['A1-3'])
    many_n = RB.boot_many(stn, {m: S.MEASURES[m] for m in RB.CI_MEASURES}, N_BOOT, 95.0)
    ok('several statistics on one call: each of the six measures has the figures of its own call',
       all(many_n[m] == S.bootstrap_subjects(stn, S.MEASURES[m], n_boot=N_BOOT, level=95.0) for m in RB.CI_MEASURES)
       and many['bias']['point'] == 0)
    calls = [0]

    def counter(items):
        calls[0] += 1
        return float(calls[0])

    ok('several statistics on one call: the resamples give the limits and the last call gives the point',
       RB.boot_many(st, {'c': counter}, 7, 100.0)['c'] == {'point': 8.0, 'low': 1.0, 'high': 7.0, 'n_boot': 7, 'no_value': 0})


# ---- 3. the run on made-up rows: estimates and tables ----

def part_run():
    objects, raw, terms_of = RB.synthetic(60)
    rows, left, no_age = RB.build_rows(raw, terms_of)
    d = tempfile.mkdtemp()
    res = RB.run(rows, left, no_age, objects, os.path.join(d, 'out'), n_boot=60, header='# made-up rows')
    shutil.rmtree(d)
    est = res['est']
    fixed = {'A0': 'a0', 'A1-3': 'odi3u_rate', 'A1-4': 'odi4u_rate', 'A1-3g': 'odi3_rate', 'A1-4g': 'odi4_rate'}
    ok('estimates: each arm with no fit is its own figure of the terms',
       all(est[a][r['id']] == r[k] for a, k in fixed.items() for r in rows))
    arms = {'A2a': ('odi3u_rate',), 'A2b': ('odi3u_rate', 'burden_u', 'delta', 't90'), 'A2a-g': ('odi3_rate',),
            'A2b-g': ('odi3_rate', 'burden', 'delta', 't90'), 'A2c': ('odi3u_rate', 'burden_u', 'delta', 't90', 'rises')}
    good = True
    for a, ts in arms.items():
        c = objects[a]['coef']
        for r in rows:
            if any(r[t] is None for t in ts):
                good = good and est[a][r['id']] is None
            else:
                z = c[0] + sum(cc * math.log(1 + r[t]) for cc, t in zip(c[1:], ts))
                good = good and close(est[a][r['id']], max(0.0, math.exp(z) - 1), 1e-9 * max(1.0, math.exp(z)))
    ok('estimates: each fitted arm is its own object on its own terms, by a second code', good)
    ok('estimates: the five fitted arms differ from each other on these rows',
       len({tuple(round(est[a][r['id']] or -1, 6) for r in rows[:40]) for a in arms}) == 5)
    T = res['tables'].split('\n')
    k = T.index('## Against the secondary reference, point figures')
    pr2 = [(est['A2b'][r['id']], r['ref2']) for r in rows]
    pr1 = [(est['A2b'][r['id']], r['ref']) for r in rows if r['ref'] is not None]
    want = '| pooled | A2b | %d | 0 | %.3f | %.2f | %.2f | %.3f |' % (len(pr2), h_spearman(pr2), h_bias(pr2), h_mae(pr2), S.weighted_kappa(pr2))
    ok('tables: the secondary table is against the secondary reference, on all rows that have it', want in T[k:] and len(pr1) < len(pr2))
    k1 = T.index('### pooled')
    line = [ln for ln in T[k1:] if ln.startswith('| A2b | ')][0]
    ok('tables: the pooled primary line of the four-term arm has its count and its point figures',
       line.startswith('| A2b | %d | no reference %d | %.3f (' % (len(pr1), len(pr2) - len(pr1), h_spearman(pr1)))
       and '| %.2f (' % h_mae(pr1) in line)
    ok('tables: the small cohort has its name and no figure',
       any(ln.startswith('| gamma | A2b | under 10 |') and ln.endswith('| n/a | n/a | n/a | n/a |') for ln in T))
    kg = T.index('### gamma')
    ok('tables: the small cohort has no figure in its own table of measures',
       [ln for ln in T[kg:] if ln.startswith('| A2b | ')][0].startswith('| A2b | under 10 | ')
       and [ln for ln in T[kg:] if ln.startswith('| A2b | ')][0].endswith('|' + ' n/a |' * 7))
    small = [r for r in rows if r['cohort'] == 'gamma']
    d2 = tempfile.mkdtemp()
    rs = RB.run(small, {}, {}, objects, os.path.join(d2, 'out'), n_boot=20, header='# made-up rows, one small cohort')
    shutil.rmtree(d2)
    Ts = rs['tables'].split('\n')
    after = '\n'.join(Ts[Ts.index('## Figures against the primary reference (descriptive)'):])
    ok('tables: with under 10 recordings in all, no table of measures, of comparisons, of splits or of the secondary '
       'reference holds a figure', 0 < len(small) < 10 and not re.search(r'\d\.\d\d', after) and after.count('under 10') > 40)
    block = '\n'.join(Ts[Ts.index('## Primary tests (rule 8.4) and the recommendation (rule 8.5)'):Ts.index('## Figures against the primary reference (descriptive)')])
    ok('tables: with under 10 recordings in all, the primary block has the answers and the recommendation and no figure and no count',
       not re.search(r'\d\.\d\d', block) and block.count('not printed (under 10 recordings)') == 3
       and block.count('| under 10 | under 10 |') == 2 and 'on the under 10 recordings' in block and 'Recommended by rule 8.5: **' in block)
    ok('tables: with under 10 recordings in all, no cell of a table holds a figure or a whole count (the columns "left out" '
       'are not looked at: they hold counts)', count_cells(block) == [] and count_cells(after) == [] and len(count_cells(after, skip=())) > 0)
    ok('tables: with enough recordings the same look finds the counts and the figures', len(count_cells('\n'.join(T))) > 100)
    full = '\n'.join(T[T.index('## Primary tests (rule 8.4) and the recommendation (rule 8.5)'):T.index('## Figures against the primary reference (descriptive)')])
    ok('tables: with enough recordings the primary block has its intervals and its bias figures',
       'not printed' not in full and 'under 10' not in full and len(re.findall(r'\d\.\d\d', full)) >= 8)
    q = T.index('## The primary tests with one stratum left out (descriptive)')
    lo_lines = [ln for ln in T[q:T.index('## Figures against the primary reference (descriptive)')]
                if ln.startswith('| ') and not ln.startswith('| stratum left out')]
    ok('left out: one line for each stratum, in the order of the names', [ln.split(' | ')[0] for ln in lo_lines] == ['| alpha', '| beta', '| gamma'])
    good = len(lo_lines) == 3
    for ln in lo_lines:
        cells = ln.split(' | ')
        rest = [r for r in rows if r['set'] != cells[0][2:]]
        p1, l1 = hand_boot(rest, est['A2b'], est['A1-3'], h_spearman, 1.25, n_boot=60)
        p2, l2 = hand_boot(rest, est['A0'], est['A2a'], h_mae, 1.25, n_boot=60)
        both = [r for r in rest if r['ref'] is not None and est['A2b'][r['id']] is not None and est['A1-3'][r['id']] is not None]
        top = [(est['A2b'][r['id']] - r['ref'], est['A1-3'][r['id']] - r['ref']) for r in both if r['ref'] >= 30]
        word = 'holds' if top and abs(sum(a for a, _ in top)) <= abs(sum(b for _, b in top)) else 'does not hold'
        good = (good and len(cells) == 6 and cells[1] == '%d' % len(both) and cells[2].startswith('%.3f (%.3f to ' % (p1, l1))
                and cells[4].startswith('%.2f (%.2f to ' % (p2, l2)) and cells[5] == word + ' |')
    ok('left out: each line has the count, the two differences and the bias word of the rows of the other strata, by a second code', good)
    ok('left out: the three lines differ from each other in the Q1 cell and in the Q2 cell',
       len({ln.split(' | ')[2] for ln in lo_lines}) == 3 and len({ln.split(' | ')[4] for ln in lo_lines}) == 3)
    ok('left out: with one stratum there is no line', 'One stratum only: no line.' in Ts and rs['left_out'] == {}
       and not any(ln.startswith('| stratum left out') for ln in Ts))
    d3 = tempfile.mkdtemp()
    r3 = RB.run(small + [r for r in rows if r['set'] == 'beta'], {}, {}, objects, os.path.join(d3, 'out'), n_boot=20,
                header='# made-up rows, a small stratum and a large one')
    shutil.rmtree(d3)
    lb = [ln for ln in r3['tables'].split('\n') if ln.startswith('| beta | under 10 | ')]
    ok('left out: a line with under 10 recordings has no figure and no count',
       len(lb) == 1 and lb[0].count('not printed (under 10 recordings)') == 2 and lb[0].count('under 10 |') == 2
       and not re.search(r'\d\.\d\d', lb[0]) and sorted(r3['left_out']) == ['beta', 'gamma'])
    ok('left out: the heading of the table names the level of the primary tests for both tests',
       sum(1 for ln in T if ln.startswith('| stratum left out | Q1: recordings | Q1: difference (97.5 % interval) | Q2: recordings '
                                          '| Q2: difference (97.5 % interval) |')) == 1)
    d4 = tempfile.mkdtemp()
    rows_q = [dict(r, a0=None) if k % 5 == 0 else r for k, r in enumerate(rows)]
    r4 = RB.run(rows_q, {}, {}, objects, os.path.join(d4, 'out'), n_boot=20, header='# made-up rows, the shipped estimate absent in each fifth row')
    shutil.rmtree(d4)
    e4 = r4['est']
    T4 = r4['tables'].split('\n')
    good, seen = True, 0
    for ln in T4[T4.index('## The primary tests with one stratum left out (descriptive)'):T4.index('## Figures against the primary reference (descriptive)')]:
        if not ln.startswith('| ') or ln.startswith('| stratum left out'):
            continue
        cells = ln.split(' | ')
        rest = [r for r in rows_q if r['set'] != cells[0][2:]]
        n1 = sum(1 for r in rest if r['ref'] is not None and e4['A2b'][r['id']] is not None and e4['A1-3'][r['id']] is not None)
        n2 = sum(1 for r in rest if r['ref'] is not None and e4['A0'][r['id']] is not None and e4['A2a'][r['id']] is not None)
        good = good and cells[1] == '%d' % n1 and cells[3] == '%d' % n2 and 10 <= n2 < n1
        seen += 1
    ok('left out: the count of each test is its own count (rows with no shipped estimate are out of Q2 only)', good and seen == 3)
    ok('tables: the header states the levels and the seed',
       'Level of the two primary tests: 97.5 %; of every other interval: 95 %' in res['tables'] and 'seed 20261215' in res['tables'])
    sp = [ln for ln in T if ln.startswith('| reference 30 and over | A2b | ')][0]
    top = [(est['A2b'][r['id']], r['ref']) for r in rows if r['ref'] is not None and r['ref'] >= 30]
    ok('tables: the split of the band 30 and over is on the recordings of that band', sp.startswith('| reference 30 and over | A2b | %d | 0 | %.3f | %.2f |' % (len(top), h_spearman(top), h_bias(top))))


# ---- 4. the real mode, every stop, on made-up files ----

def part_real():
    import numpy as np
    d = tempfile.mkdtemp()
    pre = os.path.join(d, 'pre')
    od = os.path.join(d, 'objects')
    td = os.path.join(d, 'table')
    for p in (pre, od, td):
        os.makedirs(p)
    tool = os.path.join(pre, 'stamp.py')
    open(tool, 'w').write("import sys\nif sys.argv[1:2] != ['verify'] or len(sys.argv) != 3:\n    sys.exit(3)\n"
                          "print('stamp: 2 stamps of 1 files checked')\nprint('stamp: all checks hold')\n")
    pin = RB._sha_file(tool)
    objects, _, _ = RB.synthetic(20)
    opin = {}
    for arm, obj in objects.items():
        F.save_object(obj, os.path.join(od, arm + '.json'))
        opin[arm] = RB._sha_file(os.path.join(od, arm + '.json'))

    def text(name, code=True, objs=True):
        body = '# Pre-statement of the read\n\nA made-up text.\n\n'
        if code:
            body += ''.join('| `%s` | %s |\n' % (os.path.basename(p), RB._sha_file(p)) for p in RB.CODE_FILES)
        if objs:
            body += ''.join('| `%s.json` | %s |\n' % (a, h) for a, h in sorted(opin.items()))
        p = os.path.join(pre, name)
        open(p, 'w').write(body)
        with open(os.path.join(pre, RB.LIST_NAME), 'a') as f:
            f.write('%s  %s\n' % (RB._sha_file(p), name))
        return p

    good, nocode, noobj = text('read.md'), text('nocode.md', code=False), text('noobj.md', objs=False)
    lines = []
    for k in range(12):
        n = 7200 + 60 * k
        s = [96.0] * n
        for start in range(600, n - 100, 200 + 60 * (k % 6)):
            for j in range(40):
                s[start + j] = 90.0 - (k % 3)
        np.savez(os.path.join(td, 's%02d.npz' % k), spo2=np.array(s, dtype='float64'), pulse=np.array([60.0 + (j % 7) for j in range(n)], dtype='float64'))
        st = 'st-a' if k < 6 else 'st-b'
        lines.append([st, st, 'q%02d' % k, 'zz%02d' % k, '40', 'F' if k % 2 else 'M', '%.1f' % (5 + 4 * k), '%.1f' % (4 + 3 * k), 's%02d.npz' % k])

    def write_table(name, rows):
        p = os.path.join(td, name)
        with open(p, 'w', newline='') as f:
            f.write('\t'.join(RB.COLUMNS) + '\n')
            for cells in rows:
                f.write('\t'.join(cells) + '\n')
        return p

    table = write_table('table.tsv', lines)
    faulty = write_table('faulty.tsv', [lines[0][:6] + ['x'] + lines[0][7:]] + lines[1:])
    open(os.path.join(td, 'bad.npz'), 'w').write('not a series file\n')
    sfault = write_table('sfault.tsv', [lines[0][:8] + ['bad.npz']] + lines[1:])
    count = [0]

    def start(text_path, table_path=table, marker=None, out=None, **kw):
        count[0] += 1
        marker = os.path.join(d, 'm%d' % count[0]) if marker is None else marker
        if not kw.pop('no_marker_dir', False) and not os.path.isdir(marker):
            os.makedirs(marker)
        out = os.path.join(d, 'out%d' % count[0]) if out is None else out
        kw.setdefault('stamp_pin', pin)
        kw.setdefault('object_pin', opin)
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                rc = RB.real_mode(table_path, od, out, tool, text_path, marker, n_boot=40, **kw)
        except Exception as e:      # an error out of the real mode is a value: the check that asked then fails with its name
            return 99, 'error: %s' % type(e).__name__, os.path.exists(os.path.join(marker, RB.MARKER)), os.path.exists(out), marker, out
        return rc, buf.getvalue().strip(), os.path.exists(os.path.join(marker, RB.MARKER)), os.path.exists(out), marker, out

    def stopped(got, words):
        return got[0] == 2 and got[1].startswith('stop: ' + words) and got[2] is False and got[3] is False

    ok('real: the pin of the real run refuses a made-up stamp tool', stopped(start(good, stamp_pin=RB.STAMP_TOOL_SHA256), 'the stamp tool is not the pinned file'))
    ok('real: a text that does not name the code files stops before the marker', stopped(start(nocode), 'the stamped text does not name the hash of'))
    ok('real: a text that does not name the objects stops before the marker', stopped(start(noobj), 'the stamped text does not name the object file'))
    ok('real: the pins of the real run refuse made-up objects', stopped(start(good, object_pin=None), 'the object file of arm A2a is not the pinned one'))
    there = os.path.join(d, 'there')
    os.makedirs(there)
    got = start(good, out=there)
    ok('real: an out dir that exists stops before the marker', got[0] == 2 and got[1] == 'stop: the out dir exists' and got[2] is False and os.listdir(there) == [])
    got = start(good, marker=os.path.join(d, 'absent'), no_marker_dir=True)
    ok('real: no marker dir stops', got[0] == 2 and got[1] == 'stop: the marker dir is not there' and got[3] is False)
    ok('real: a table with a fault of form stops before the marker', stopped(start(good, table_path=faulty), 'the table or a series file does not have the stated form (1 and 0 faults)'))
    ok('real: a table with a series file of a wrong form stops before the marker',
       stopped(start(good, table_path=sfault), 'the table or a series file does not have the stated form (0 and 1 faults)'))
    ok('real: a table that is not there stops before the marker', stopped(start(good, table_path=os.path.join(td, 'none.tsv')), 'the table cannot be read'))
    seen = {}
    keep_build, keep_run = RB.build_rows, RB.run

    def build(raw, terms_of):
        seen.setdefault('marker at the first use of a reference', sorted(os.listdir(seen['dir'])))
        return keep_build(raw, terms_of)

    seen['dir'] = os.path.join(d, 'mgood')
    RB.build_rows = build
    try:
        got = start(good, marker=seen['dir'])
    finally:
        RB.build_rows = keep_build
    ok('real: the run on made-up files is done, with the marker, the tables and the per-recording file',
       got[:3] == (0, 'done: 12 rows; tables in the out dir', True) and sorted(os.listdir(got[5])) == [RB.ROWS_NAME, 'tables.md'])
    ok('real: the marker is there before a reference is used', seen.get('marker at the first use of a reference') == [RB.MARKER])
    tables = open(os.path.join(got[5], 'tables.md')).read() if got[3] else ''
    ok('real: the tables name the hash of the text and of the table, and no recording, person key or path',
       RB._sha_file(good) in tables and RB._sha_file(table) in tables and not re.search(r'zz\d\d|q\d\d\b|\.npz|%s' % re.escape(d), tables))
    got2 = start(good, marker=seen['dir'])
    ok('real: a second start with the same marker dir stops and makes no out dir', got2[0] == 2 and got2[1].startswith('stop: a blind read was started before') and got2[3] is False)

    def broken(*a, **k):
        raise RuntimeError('made-up error text with %s in it' % td)

    RB.run = broken
    try:
        got3 = start(good)
    finally:
        RB.run = keep_run
    ok('real: an error after the marker gives status 3, the kind of the error and not its text; the marker stays',
       got3[:3] == (3, 'stop after the marker: an error of the kind RuntimeError; the marker stays', True))
    shutil.rmtree(d)


def main():
    stop = ''
    try:
        part_files()
        part_tests()
        part_run()
        part_real()
    except Exception as e:      # the checks that failed before the stop are still printed; the status is 1
        import traceback
        traceback.print_exc()
        stop = type(e).__name__
    for name, cond in OUT:
        print('%s: %s' % ('ok  ' if cond else 'FAIL', name))
    bad = sum(1 for _, c in OUT if not c)
    if stop:
        print('STOPPED on an error of the kind %s: the checks after it did not run' % stop)
    print('checks %d, failed %d' % (len(OUT), bad))
    return 0 if bad == 0 and OUT and not stop else 1


if __name__ == '__main__':
    sys.exit(main())
