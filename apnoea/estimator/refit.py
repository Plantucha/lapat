#!/usr/bin/env python3
# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""refit.py -- Lapat: a repeat of the final fit from reference tables that you made yourself.

  python3 -I -B refit.py selftest
  python3 -I -B refit.py repeat <study root> <folder of the frozen formula files> [<sleep-hours file>]

`run_fit.py real` is the record of the one fit-side run: it starts only on the reference tables with the pinned
checksums, and those hold ids that are hashed with a key that is not published. A second person cannot make the same
bytes. This program is for that person. It reads the tables `ref` and `ref-isl` of a study root that the loaders of
this repository wrote (with any id key), fits each arm again on the sets that the frozen file names, and compares
the coefficients and the counts of recordings with the frozen file. It checks no stamp and no table checksum, writes
no file, makes no decision and prints pooled lines only. The test-only set is not read. Without a sleep-hours file
the sleep-time arm is left out.

Status 0: every compared arm is equal. 1: an arm is not equal. 2: a stop.
"""
import os
import random
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fit as F          # noqa: E402
import run_fit as R      # noqa: E402  (the import joins the sleep-time arm to the tables of fit.py; no gate runs)

TOL = 1e-6               # largest difference of a coefficient that counts as equal (the paper prints four decimals)
REPEAT_TABLES = tuple(t for t in R.TABLES if t[0] != 'ref-apsaa')


def compare(rows, objects, arms):
    """One tuple for each arm: (arm, state, largest coefficient difference or None, counts now, counts frozen)."""
    fit_rows = [r for r in rows if r['set'] in R.FIT_SETS]
    out = []
    for arm in arms:
        old = objects[arm]
        coef_old = F.check_object(old)
        kept = [r for r in fit_rows if r['set'] in old['seen_sets']]
        try:
            new, _ = F.fit(arm, kept)
        except F.ObjectError as e:
            out.append((arm, 'no fit (%s)' % e, None, {}, dict(old['n_by_set'])))
            continue
        d = max(abs(a - b) for a, b in zip(new['coef'], coef_old))
        if new['n_by_set'] != old['n_by_set']:
            state = 'other recordings'
        elif d > TOL:
            state = 'other coefficients'
        else:
            state = 'equal'
        out.append((arm, state, d, dict(new['n_by_set']), dict(old['n_by_set'])))
    return out


def _counts(n):
    return ', '.join('%s %d' % kv for kv in sorted(n.items())) or 'none'


def report(res):
    print('| arm | state | largest coefficient difference | recordings by set, now | recordings by set, frozen |')
    print('|---|---|---|---|---|')
    for arm, state, d, now, old in res:
        print('| %s | %s | %s | %s | %s |' % (arm, state, 'n/a' if d is None else '%.2e' % d, _counts(now), _counts(old)))
    return 0 if res and all(r[1] == 'equal' for r in res) else 1


def selftest():
    rows = R.synthetic_rows(30)
    fit_rows = [r for r in rows if r['set'] in R.FIT_SETS]
    arms = tuple(F.ARMS)
    objects = {a: F.fit(a, fit_rows)[0] for a in arms}
    states = lambda rr, oo=objects: [r[1] for r in compare(rr, oo, arms)]
    checks = []
    checks.append(('the same rows give equal for every arm', states(rows) == ['equal'] * len(arms)))
    mixed = list(rows)
    random.Random(3).shuffle(mixed)
    checks.append(('another order of the rows gives equal', states(mixed) == ['equal'] * len(arms)))
    other = [dict(r) for r in rows]
    k = next(i for i, r in enumerate(other) if r['set'] == 'ucd' and r['ref'] is not None      # a row of every arm
             and r.get('rises') is not None and r.get('odi3u_s') is not None)
    other[k]['ref'] = other[k]['ref'] + 7.0
    checks.append(('one changed reference gives other coefficients', states(other) == ['other coefficients'] * len(arms)))
    fewer = [r for i, r in enumerate(rows) if i != k]
    checks.append(('one recording less gives other recordings', states(fewer) == ['other recordings'] * len(arms)))
    two = {a: F.fit(a, [r for r in fit_rows if r['set'] != R.QUESTION_SET])[0] for a in arms}
    checks.append(('a frozen file of two sets is repeated on two sets', states(rows, two) == ['equal'] * len(arms)))
    checks.append(('a file of two sets is not equal to the fit on three',
                   all(abs(a - b) > TOL for arm in arms for a, b in [(two[arm]['coef'][0], objects[arm]['coef'][0])])))
    bad = dict(objects[arms[0]])
    bad['coef'] = [c + 0.5 for c in bad['coef']]
    try:
        compare(rows, {arms[0]: bad}, arms[:1])
        refused = False
    except F.ObjectError:
        refused = True
    checks.append(('a frozen file that does not match its hash is refused', refused))
    no_s = [dict(r, odi3u_s=None) for r in rows]
    s_arm = [a for a in arms if a in R.S_NAMES]
    checks.append(('rows with no sleep-time term give no equal sleep-time arm',
                   bool(s_arm) and all(r[1] != 'equal' for r in compare(no_s, objects, s_arm))))
    with tempfile.TemporaryDirectory() as t:
        F.save_object(objects[arms[0]], os.path.join(t, arms[0] + '.json'))
        got = load_objects(t)
        checks.append(('the reader of the folder finds the file of an arm and no other', list(got) == [arms[0]]))
        checks.append(('the report of equal arms ends with status 0, of an unequal arm with 1',
                       _quiet(compare(rows, got, list(got))) == 0 and _quiet(compare(other, got, list(got))) == 1))
    for name, ok in checks:
        print('%s  %s' % ('ok  ' if ok else 'FAIL', name))
    bad_n = sum(1 for _, ok in checks if not ok)
    print('checks %d, failed %d' % (len(checks), bad_n))
    return 0 if bad_n == 0 else 1


def _quiet(res):
    return 0 if res and all(r[1] == 'equal' for r in res) else 1


def load_objects(folder):
    out = {}
    for arm in F.ARMS:
        p = os.path.join(folder, arm + '.json')
        if os.path.isfile(p):
            out[arm] = F.load_object(p)
    return out


def main(argv):
    if argv[1:] == ['selftest']:
        return selftest()
    if len(argv) in (4, 5) and argv[1] == 'repeat':
        root, folder = argv[2], argv[3]
        for t, name in REPEAT_TABLES:
            if not os.path.isfile(os.path.join(root, t, name)):
                print('stop: no reference table in %s' % t)
                return 2
        try:
            objects = load_objects(folder)
        except (F.ObjectError, ValueError) as e:
            print('stop: a frozen file is refused (%s)' % e)
            return 2
        if not objects:
            print('stop: no frozen formula file in that folder')
            return 2
        sleep = {}
        if len(argv) == 5:
            sleep, head = R.load_sleep(argv[4])
            ok, why = R.stager_gate(head)
            if not ok:
                print('stop: %s' % why)
                return 2
        else:
            left_s = sorted(a for a in objects if a in R.S_NAMES)
            objects = {a: o for a, o in objects.items() if a not in R.S_NAMES}
            print('No sleep-hours file: not compared: %s.' % (', '.join(left_s) or 'none'))
        R.TABLES = REPEAT_TABLES                       # the test-only set is not read
        rows, left = R.load_rows(root, sleep)
        by_set = {}
        for r in rows:
            by_set[r['set']] = by_set.get(r['set'], 0) + 1
        print('Rows read: %d (%s). Left out before the fit: %s.' % (
            len(rows), _counts(by_set), ', '.join('%s %d' % kv for kv in sorted(left.items())) or 'none'))
        print('Equal means: the same count of recordings in each set, and no coefficient differs by more than %g.' % TOL)
        print()
        return report(compare(rows, objects, sorted(objects)))
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
