# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# sarm_kat.py -- known-answer test of sarm.py (S terms) and of its use with fit.py. Made-up figures only.
# Usage: python3 -I -B sarm_kat.py <sarm.py> <fit.py>
import sys, math, random, importlib.util


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


S = load(sys.argv[1], 'sarm_under_test')
F = load(sys.argv[2], 'fit_for_sarm')
n_ok = 0
bad = []


def ck(name, cond):
    global n_ok
    if cond:
        n_ok += 1
    else:
        bad.append(name)


def report():
    print('sarm_kat: %d checks pass, %d fail' % (n_ok, len(bad)))
    for b in bad:
        print('  FAILED:', b)


def val(fn):
    """The value of a call of the code under test. An error is a value too (the word raised and its kind): the check
    that asked then fails with its name and the file goes on."""
    try:
        return fn()
    except Exception as e:                      # noqa: BLE001
        return 'raised %s' % type(e).__name__


def stopped(kind, err, tb):
    """An error that stops this file: the checks that failed before it are printed first, then the error. Status 1."""
    report()
    print('  STOPPED on an error of the kind %s: the checks after it did not run' % kind.__name__)
    sys.__excepthook__(kind, err, tb)


sys.excepthook = stopped


def close(a, b, tol=1e-9):
    return a is not None and b is not None and abs(a - b) <= tol


NONE = {'odi3u_s': None, 'burden_u_s': None}
t = S.s_terms(30, 10.0, 28800, 6.0)
ck('hand case rate', t['odi3u_s'] == 5.0)
ck('hand case burden', close(t['burden_u_s'], 10.0 * 8 / 6))
ck('measured hours scale', close(S.s_terms(4, 6.0, 3600, 2.0)['burden_u_s'], 3.0))
ck('sleep 1.99 has none', S.s_terms(30, 10.0, 28800, 1.99) == NONE)
ck('sleep 2.0 has one', S.s_terms(30, 10.0, 28800, 2.0)['odi3u_s'] == 15.0)
ck('sleep None', val(lambda: S.s_terms(30, 10.0, 28800, None)) == NONE)
ck('sleep nan', val(lambda: S.s_terms(30, 10.0, 28800, float('nan'))) == NONE)
ck('sleep inf', val(lambda: S.s_terms(30, 10.0, 28800, float('inf'))) == NONE)
ck('59 measured s', S.s_terms(3, 1.0, 59, 5.0) == NONE)
ck('60 measured s', S.s_terms(3, 1.0, 60, 5.0)['odi3u_s'] == 0.6)
ck('no count', val(lambda: S.s_terms(None, 1.0, 28800, 5.0)) == NONE)
ck('no measured', val(lambda: S.s_terms(3, 1.0, None, 5.0)) == NONE)
t = S.s_terms(8, None, 28800, 4.0)
ck('burden absent keeps rate', t['odi3u_s'] == 2.0 and t['burden_u_s'] is None)
ck('tie goes up 0.25', S.s_terms(1, 0.0, 28800, 4.0)['odi3u_s'] == 0.3)
ck('tie goes up 1.75', S.s_terms(7, 0.0, 28800, 4.0)['odi3u_s'] == 1.8)
ck('one decimal', S.s_terms(10, 0.0, 28800, 3.0)['odi3u_s'] == 3.3)
ck('zero events', S.s_terms(0, 0.0, 28800, 6.0) == {'odi3u_s': 0.0, 'burden_u_s': 0.0})
ck('keys', set(S.s_terms(1, 1.0, 28800, 6.0)) == {'odi3u_s', 'burden_u_s'})
ck('min sleep constant', S.MIN_SLEEP_H == 2.0)
ck('marked ucd', S.marked('ucd') is True)
ck('marked isl', S.marked('isl') is True)
ck('not marked psga', S.marked('psga') is False)
ck('not marked apsaa', S.marked('apsaa') is False)

# --- one line of the sleep-hours file
LINE = {'name': 'x.json', 'est_sleep_h': 5.5, 'scored_epochs': 700, 'epochs': 720, 'valid': 0.9, 'pulse_given': True}
ck('line: hours', S.sleep_hours(LINE) == 5.5)
ck('line: refused by the wrapper', S.sleep_hours(dict(LINE, refused='wrapper: under one hour of series')) is None)
ck('line: refused with hours left in', S.sleep_hours(dict(LINE, refused='')) is None)
ck('line: no hours', S.sleep_hours(dict(LINE, est_sleep_h=None)) is None)
ck('line: 119 epochs', S.sleep_hours(dict(LINE, epochs=119)) is None)
ck('line: 120 epochs', S.sleep_hours(dict(LINE, epochs=120)) == 5.5)
ck('line: valid 0.499', S.sleep_hours(dict(LINE, valid=0.499)) is None)
ck('line: valid 0.5', S.sleep_hours(dict(LINE, valid=0.5)) == 5.5)
ck('line: no epochs field', val(lambda: S.sleep_hours({k: v for k, v in LINE.items() if k != 'epochs'})) is None)
ck('line: no valid field', val(lambda: S.sleep_hours({k: v for k, v in LINE.items() if k != 'valid'})) is None)
ck('line: nan hours', S.sleep_hours(dict(LINE, est_sleep_h=float('nan'))) is None)
ck('line: text hours', S.sleep_hours(dict(LINE, est_sleep_h='5.5')) is None)
ck('line: true is no number', S.sleep_hours(dict(LINE, est_sleep_h=True)) is None)
ck('line: short sleep stays a number here', S.sleep_hours(dict(LINE, est_sleep_h=1.0)) == 1.0)
ck('line: constants', S.MIN_EPOCHS == 120 and S.MIN_VALID == 0.5)

# --- with fit.py
ck('fit has no S arm before', 'A2b-S' not in F.ARMS and 'A1-3S' not in F.FIXED)
S.register(F)
S.register(F)
ck('arm terms', F.ARMS.get('A2b-S') == ('odi3u_s', 'burden_u_s', 'delta', 't90'))
ck('fixed term', F.FIXED.get('A1-3S') == 'odi3u_s')
ck('other arms kept', F.ARMS['A2b'] == ('odi3u_rate', 'burden_u', 'delta', 't90') and F.FIXED['A1-3'] == 'odi3u_rate')
ck('fixed estimate reads the S term', F.fixed_estimate('A1-3S', {'odi3u_s': 7.0, 'odi3u_rate': 5.0}) == 7.0)
ck('fixed estimate none', F.fixed_estimate('A1-3S', {'odi3u_s': None, 'odi3u_rate': 5.0}) is None)
r = random.Random(5)
rows = []
for st in ('a', 'b', 'c'):
    for i in range(14):
        x = [r.uniform(0, 60), r.uniform(0, 200), r.uniform(0.1, 2), r.uniform(0, 30)]
        z = 0.4 + 0.7 * math.log1p(x[0]) + 0.1 * math.log1p(x[1]) + 0.3 * math.log1p(x[2]) - 0.05 * math.log1p(x[3])
        rows.append({'id': '%s%d' % (st, i), 'set': st, 'ref': math.expm1(z), 'odi3u_s': x[0], 'burden_u_s': x[1],
                     'delta': x[2], 't90': x[3], 'odi3u_rate': 999.0, 'burden_u': 999.0})
rows.append({'id': 'x1', 'set': 'a', 'ref': 9.0, 'odi3u_s': None, 'burden_u_s': None, 'delta': 1.0, 't90': 1.0})
obj, left = F.fit('A2b-S', rows)
ck('row without S term is left out', sum(left.values()) == 1 and any('odi3u_s' in k for k in left))
ck('object names the arm', obj['arm'] == 'A2b-S' and tuple(obj['terms']) == ('odi3u_s', 'burden_u_s', 'delta', 't90'))
noset = lambda q: {k: v for k, v in q.items() if k != 'set'}          # as the blind read gives a row: no set of the fit side
worst = max(abs(F.predict(obj, 'new', noset(q)) - q['ref']) for q in rows[:-1])
ck('exact relation recovered', worst < 1e-6)
ck('no estimate without the term', F.predict(obj, 'new', noset(rows[-1])) is None)
try:
    F.predict(obj, 'new', rows[0])
    ck('a row of a set the object has seen is refused', False)
except F.SeenSetError:
    ck('a row of a set the object has seen is refused', True)
est, objs = F.leave_one_set_out('A2b-S', rows)
ck('leave one set out runs', len(objs) == 3 and est['x1'] is None and close(est['a0'], rows[0]['ref'], 1e-6))


class Fake:
    ARMS = {'A2b-S': ('other',)}
    FIXED = {}


try:
    S.register(Fake)
    ck('taken arm name refused', False)
except ValueError:
    ck('taken arm name refused', True)


class Fake2:
    ARMS = {}
    FIXED = {'A1-3S': 'other'}


try:
    S.register(Fake2)
    ck('taken fixed name refused', False)
except ValueError:
    ck('taken fixed name refused', True)

report()
sys.exit(1 if bad else 0)
