#!/usr/bin/env python3
# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""fs_kat.py -- known-answer test of fit.py and score.py on hand-made figures. Every expected value was worked out
by hand or follows from the construction. Reads no recording and no reference.
Usage: python3 -I -B fs_kat.py <fit.py> <score.py>   (exit 0 = all checks pass)"""
import copy
import importlib.util
import math
import os
import random
import sys
import tempfile


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


F = load(sys.argv[1], 'fit_under_test')
S = load(sys.argv[2], 'score_under_test')
checks = 0
fails = []


def ck(name, got, want, tol=None):
    global checks
    checks += 1
    if tol is not None and got is not None and want is not None and not isinstance(got, str):
        ok = abs(got - want) <= tol
    else:
        ok = got == want
    if not ok:
        fails.append('%s: got %r, want %r' % (name, got, want))


def raises(name, exc, fn):
    global checks
    checks += 1
    try:
        fn()
    except exc:
        return
    except Exception as e:                      # another error is a failed check, not a crash
        fails.append('%s: raised %r, want %s' % (name, e, exc.__name__))
        return
    fails.append('%s: no error, want %s' % (name, exc.__name__))


def report():
    print('checks %d, failed %d (independent solver: %s)' % (checks, len(fails), globals().get('solver', 'not reached')))
    for f in fails[:40]:
        print('  FAIL ' + f)


def val(fn):
    """The value of a call of the code under test. An error is a value too (the word raised and its kind): the check
    that asked then fails with its name and the file goes on."""
    try:
        return fn()
    except Exception as e:                      # noqa: BLE001
        return 'raised %s' % type(e).__name__


def need(name, fn):
    """A value that later checks need. An error is a failed check with this name; the file then ends with its report."""
    global checks
    checks += 1
    try:
        return fn()
    except Exception as e:                      # noqa: BLE001
        fails.append('%s: raised %r, and the checks after it need its value' % (name, e))
        report()
        sys.exit(1)


def stopped(kind, err, tb):
    """An error that stops this file: the checks that failed before it are printed first, then the error. Status 1."""
    report()
    print('  STOPPED on an error of the kind %s: the checks after it did not run' % kind.__name__)
    sys.__excepthook__(kind, err, tb)


sys.excepthook = stopped


E1 = math.e - 1

# ---------------- fit ----------------
# FA. The list of arms.
ck('FA.arms', {k: tuple(v) for k, v in F.ARMS.items()}, {
    'A2a': ('odi3u_rate',), 'A2b': ('odi3u_rate', 'burden_u', 'delta', 't90'), 'A2a-g': ('odi3_rate',),
    'A2b-g': ('odi3_rate', 'burden', 'delta', 't90'), 'A2c': ('odi3u_rate', 'burden_u', 'delta', 't90', 'rises')})
row = {'a0': 1.0, 'odi3u_rate': 2.0, 'odi4u_rate': 3.0, 'odi3_rate': 4.0, 'odi4_rate': 5.0}
for arm, w in (('A0', 1.0), ('A1-3', 2.0), ('A1-4', 3.0), ('A1-3g', 4.0), ('A1-4g', 5.0)):
    ck('FA.fixed.' + arm, F.fixed_estimate(arm, row), w)
ck('FA.fixed.none', F.fixed_estimate('A0', {'a0': None}), None)
ck('FA.fixed.count', len(F.FIXED), 5)

# FB. Weights: one recording of set A at (x 0, y 0); set B has two at (x 0, y 3) and two at (x 1, y 5), in log units.
# With equal total weight per set the line goes through (0, (1*0 + 0.5*3) / 1.5 = 1) and (1, 5): intercept 1, slope 4.
rows = [{'id': 'a1', 'set': 'A', 'ref': 0.0, 'odi3u_rate': 0.0},
        {'id': 'b1', 'set': 'B', 'ref': math.expm1(3), 'odi3u_rate': 0.0},
        {'id': 'b2', 'set': 'B', 'ref': math.expm1(3), 'odi3u_rate': 0.0},
        {'id': 'b3', 'set': 'B', 'ref': math.expm1(5), 'odi3u_rate': E1},
        {'id': 'b4', 'set': 'B', 'ref': math.expm1(5), 'odi3u_rate': E1}]
obj, left = need('FB.fit', lambda: F.fit('A2a', rows))
c = need('FB.object', lambda: F.check_object(obj))
ck('FB.intercept', c[0], 1.0, 1e-9)
ck('FB.slope', c[1], 4.0, 1e-9)
ck('FB.seen', obj['seen_sets'], ['A', 'B'])
ck('FB.n', obj['n_by_set'], {'A': 1, 'B': 4})
ck('FB.left', left, {})
ck('FB.predict0', F.predict(obj, 'C', {'odi3u_rate': 0.0}), E1, 1e-9)
ck('FB.predict1', F.predict(obj, 'C', {'odi3u_rate': E1}), math.expm1(5), 1e-6)
ck('FB.predict.missing', F.predict(obj, 'C', {'odi3u_rate': None}), None)
ck('FB.predict.nan', F.predict(obj, 'C', {'odi3u_rate': float('nan')}), None)
raises('FB.seen.refused', F.SeenSetError, lambda: F.predict(obj, 'A', {'odi3u_rate': 0.0}))
raises('FB.seen.refused2', F.SeenSetError, lambda: F.predict(obj, 'B', {'odi3u_rate': 0.0}))

# FC. The estimate is never under zero.
low = F.make_object('A2a', ('odi3u_rate',), [-1.0, 0.0], {'A'}, {'A': 2})
ck('FC.floor', F.predict(low, 'C', {'odi3u_rate': 3.0}), 0.0)
one = F.make_object('A2a', ('odi3u_rate',), [0.0, 1.0], {'A'}, {'A': 2})
ck('FC.identity', F.predict(one, 'C', {'odi3u_rate': 7.0}), 7.0, 1e-9)

# FD. A damaged object is refused.
bad = copy.deepcopy(obj)
bad['coef_hex'][1] = (2.0).hex()
raises('FD.coef', F.ObjectError, lambda: F.predict(bad, 'C', {'odi3u_rate': 0.0}))
bad = copy.deepcopy(obj)
bad['seen_sets'] = ['B']
raises('FD.seen', F.ObjectError, lambda: F.predict(bad, 'A', {'odi3u_rate': 0.0}))
bad = copy.deepcopy(obj)
del bad['hash']
raises('FD.nohash', F.ObjectError, lambda: F.check_object(bad))
bad = copy.deepcopy(obj)
bad['coef'][1] = 2.0                               # a changed plain copy of the coefficients is refused
raises('FD.plaincopy', F.ObjectError, lambda: F.predict(bad, 'C', {'odi3u_rate': 0.0}))
bad = copy.deepcopy(obj)
del bad['coef']
raises('FD.noplain', F.ObjectError, lambda: F.check_object(bad))
# objects made again with a right hash, but not possible for their arm
raises('FD.count', F.ObjectError, lambda: F.check_object(F.make_object('A2a', ('odi3u_rate',), [1.0, 2.0, 3.0], {'A'}, {'A': 2})))
raises('FD.terms', F.ObjectError, lambda: F.check_object(F.make_object('A2a', ('odi3_rate',), [1.0, 2.0], {'A'}, {'A': 2})))
raises('FD.arm', F.ObjectError, lambda: F.check_object(F.make_object('ZZ', ('odi3u_rate',), [1.0, 2.0], {'A'}, {'A': 2})))
# the row's own set is checked too
raises('FD.rowset', F.SeenSetError, lambda: F.predict(obj, 'C', {'set': 'A', 'odi3u_rate': 0.0}))
ck('FD.rowset.other', F.predict(obj, 'C', {'set': 'C', 'odi3u_rate': 0.0}), E1, 1e-9)

# FE. Rows that cannot enter; fits that are not possible.
rows2 = rows + [{'id': 'x1', 'set': 'B', 'ref': None, 'odi3u_rate': 1.0},
                {'id': 'x2', 'set': 'B', 'ref': 4.0, 'odi3u_rate': None}]
obj2, left2 = need('FE.fit', lambda: F.fit('A2a', rows2))
ck('FE.left', left2, {'no reference': 1, 'no term odi3u_rate': 1})
ck('FE.same', obj2['hash'], obj['hash'])
raises('FE.singular', F.ObjectError, lambda: F.fit('A2a', [dict(r, odi3u_rate=2.0) for r in rows]))
raises('FE.few', F.ObjectError, lambda: F.fit('A2a', rows[:1]))
raises('FE.negref', ValueError, lambda: F.fit('A2a', rows + [{'id': 'n', 'set': 'B', 'ref': -1.0, 'odi3u_rate': 1.0}]))
raises('FE.negterm', ValueError, lambda: F.fit('A2a', rows + [{'id': 'n', 'set': 'B', 'ref': 1.0, 'odi3u_rate': -0.5}]))

# FF. Four terms, an exact relation: the coefficients come back, and each held-out estimate is the reference.
rng = random.Random(7)
TRUE = (0.3, 0.5, 0.2, -0.1, 0.05)
rows4 = []
for k in range(60):
    r = {'id': 'r%02d' % k, 'set': ('U', 'P', 'I')[k % 3], 'odi3u_rate': rng.uniform(0, 60),
         'burden_u': rng.uniform(0, 200), 'delta': rng.uniform(0, 2), 't90': rng.uniform(0, 40)}
    z = TRUE[0] + sum(c * math.log1p(r[t]) for c, t in zip(TRUE[1:], F.ARMS['A2b']))
    r['ref'] = math.expm1(z)
    rows4.append(r)
obj4, _ = F.fit('A2b', rows4)
for k, (g, w) in enumerate(zip(F.check_object(obj4), TRUE)):
    ck('FF.coef%d' % k, g, w, 1e-7)
est, objs = need('FF.leave-one-set-out', lambda: F.leave_one_set_out('A2b', rows4))
ck('FF.count', len(est), 60)
ck('FF.maxerr', max(abs(est[r['id']] - r['ref']) for r in rows4), 0.0, 1e-5)
ck('FF.seen.U', objs['U']['seen_sets'], ['I', 'P'])
ck('FF.seen.P', objs['P']['seen_sets'], ['I', 'U'])
est2, objs2 = F.leave_one_set_out('A2b', rows4, never_fit_on=('P',))
ck('FF.drop.U', objs2['U']['seen_sets'], ['I'])
ck('FF.drop.I', objs2['I']['seen_sets'], ['U'])
ck('FF.drop.P', objs2['P']['seen_sets'], ['I', 'U'])
ck('FF.drop.count', len(est2), 60)

# FG. A noisy fit against an independent solver, where one is installed.
try:
    import numpy as np
    rngn = random.Random(11)
    rowsn = [dict(r, ref=r['ref'] * math.exp(rngn.gauss(0, 0.3))) for r in rows4]
    objn, _ = F.fit('A2b', rowsn)
    nset = {s: sum(1 for r in rowsn if r['set'] == s) for s in 'UPI'}
    sw = np.array([math.sqrt(1.0 / nset[r['set']]) for r in rowsn])
    X = np.array([[1.0] + [math.log1p(r[t]) for t in F.ARMS['A2b']] for r in rowsn])
    y = np.array([math.log1p(r['ref']) for r in rowsn])
    beta = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
    ck('FG.solver', max(abs(a - b) for a, b in zip(F.check_object(objn), beta)), 0.0, 1e-8)
    solver = 'ran'
except ImportError:
    solver = 'not installed, check left out'

# FH. File of an object.
tmp = tempfile.mkdtemp()
p = os.path.join(tmp, 'obj.json')
F.save_object(obj, p)
ck('FH.load', F.load_object(p), obj)
raises('FH.no-overwrite', FileExistsError, lambda: F.save_object(obj, p))
os.remove(p)
os.rmdir(tmp)

# ---------------- score ----------------
# SA. Bands.
for x, w in ((0, 0), (4.99, 0), (5, 1), (14.99, 1), (15, 2), (27, 2), (29.99, 2), (30, 3), (120, 3)):
    ck('SA.band.%s' % x, S.band(x), w)

# SB. Rank correlation.
ck('SB.up', S.spearman([(1, 10), (2, 20), (3, 30), (4, 40)]), 1.0, 1e-12)
ck('SB.down', S.spearman([(1, 40), (2, 30), (3, 20), (4, 10)]), -1.0, 1e-12)
ck('SB.ties', S.spearman([(1, 1), (2, 2), (2, 3), (3, 4)]), 4.5 / math.sqrt(22.5), 1e-12)
ck('SB.two', S.spearman([(1, 1), (2, 2)]), None)
ck('SB.flat', S.spearman([(1, 1), (1, 2), (1, 3)]), None)

# SC. Bias, limits, median absolute error.
pr = [(1, 2), (2, 2), (6, 2)]
ck('SC.bias', S.bias(pr), 1.0, 1e-12)
loa = S.limits_of_agreement(pr)
ck('SC.loa.low', loa[0], 1 - 1.96 * math.sqrt(7), 1e-12)
ck('SC.loa.high', loa[1], 1 + 1.96 * math.sqrt(7), 1e-12)
ck('SC.loa.one', S.limits_of_agreement(pr[:1]), None)
ck('SC.mae.odd', S.median_abs_error(pr), 1.0, 1e-12)
ck('SC.mae.even', S.median_abs_error([(2, 2), (3, 2), (0, 2), (12, 2)]), 1.5, 1e-12)
ck('SC.mae.none', S.median_abs_error([]), None)
ck('SC.bias.none', S.bias([]), None)

# SD. Kappa of the bands, linear weights. Reference bands 0 0 1 1 2 2 3 3, estimate bands 0 1 1 1 2 3 3 3:
# observed disagreement (1/3 + 1/3) / 8 = 1/12; by chance 5/12; kappa 0.8.
ref = [1, 2, 7, 8, 20, 21, 40, 41]
estv = [1, 6, 7, 8, 20, 31, 40, 41]
ck('SD.kappa', S.weighted_kappa(list(zip(estv, ref))), 0.8, 1e-12)
ck('SD.perfect', S.weighted_kappa(list(zip(ref, ref))), 1.0, 1e-12)
ck('SD.oneband', S.weighted_kappa([(1, 2), (2, 3)]), None)
ck('SD.far', S.weighted_kappa([(1, 40), (40, 1)]), -1.0, 1e-12)
ck('SD.empty', S.weighted_kappa([]), None)

# SE. Sensitivity and specificity at 15.
pr = [(16, 10), (14, 20), (31, 30), (2, 5)]
ck('SE.sens', S.sensitivity(pr), 0.5, 1e-12)
ck('SE.spec', S.specificity(pr), 0.5, 1e-12)
ck('SE.sens.edge', S.sensitivity([(15, 15)]), 1.0, 1e-12)
ck('SE.spec.edge', S.specificity([(14.99, 14.99)]), 1.0, 1e-12)
ck('SE.spec.edge2', S.specificity([(15, 14.99)]), 0.0, 1e-12)
ck('SE.spec.ref15', S.specificity([(2, 5), (20, 15)]), 1.0, 1e-12)   # a reference of 15 is a positive
ck('SE.sens.none',S.sensitivity([(1, 2)]), None)
ck('SE.spec.none', S.specificity([(20, 20)]), None)
m = S.measures(pr)
ck('SE.measures.n', m['n'], 4)
ck('SE.measures.keys', set(m), {'bias', 'kappa', 'loa_high', 'loa_low', 'median_abs_error', 'n', 'sensitivity',
                                'specificity', 'spearman'})
ck('SE.measures.sens', m['sensitivity'], 0.5, 1e-12)
ck('SE.measures.bias', m['bias'], (6 - 6 + 1 - 3) / 4, 1e-12)

# SF. Percentile.
ck('SF.p2.5', S.percentile([5, 1, 4, 2, 3], 2.5), 1.1, 1e-12)
ck('SF.p97.5', S.percentile([5, 1, 4, 2, 3], 97.5), 4.9, 1e-12)
ck('SF.p50', S.percentile([5, 1, 4, 2, 3], 50), 3.0, 1e-12)
ck('SF.p100', val(lambda: S.percentile([5, 1, 4, 2, 3], 100)), 5.0, 1e-12)
ck('SF.empty', S.percentile([], 50), None)

# SG. Bootstrap.
b = S.bootstrap({'A': [(0, 0)], 'B': [(10, 0)]}, S.bias)            # one recording per set: every resample is the same
ck('SG.within.low', b['low'], 5.0, 1e-12)
ck('SG.within.high', b['high'], 5.0, 1e-12)
ck('SG.within.point', b['point'], 5.0, 1e-12)
ck('SG.n_boot', b['n_boot'], 2000)
calls = []
b = S.bootstrap({'A': [(1, 1)] * 3, 'B': [(2, 2)] * 5}, lambda it: (calls.append(len(it)), float(len(it)))[1], n_boot=50)
ck('SG.calls', len(calls), 51)
ck('SG.size', sorted(set(calls)), [8])
alt = {'A': [((1 if k % 2 else -1), 0) for k in range(100)], 'B': [((1 if k % 2 else -1), 0) for k in range(100)]}
b1 = S.bootstrap(alt, S.bias)
b2 = S.bootstrap(alt, S.bias)
b3 = S.bootstrap(alt, S.bias, seed=5)
b4 = S.bootstrap(alt, S.bias, level=97.5)
ck('SG.same-seed', (b1['low'], b1['high']), (b2['low'], b2['high']))
ck('SG.other-seed', (b1['low'], b1['high']) != (b3['low'], b3['high']), True)
# 200 differences of +1 and -1: the standard error of the mean is 1 / sqrt(200) = 0.0707; 95 % limits near 0.139,
# 97.5 % limits near 2.24 x 0.0707 = 0.158.
ck('SG.width.low', b1['low'], -0.1386, 0.013)
ck('SG.width.high', b1['high'], 0.1386, 0.013)
ck('SG.level.low', b4['low'], -0.1585, 0.013)
ck('SG.level.high', b4['high'], 0.1585, 0.013)
ck('SG.novalue', S.bootstrap({'A': [(1, 1), (2, 5)]}, S.spearman, n_boot=20),
   {'point': None, 'low': None, 'high': None, 'n_boot': 20, 'no_value': 20})

# SH. Paired difference on the same recordings: arm a is 1 further from the reference than arm b, each recording.
rngp = random.Random(3)
items = []
for k in range(40):
    r = rngp.uniform(0, 60)
    e = rngp.uniform(0, 20)
    items.append((r + e + 1, r + e, r))
d = S.bootstrap({'A': items[:15], 'B': items[15:]}, S.paired_difference(S.median_abs_error), n_boot=300)
ck('SH.point', d['point'], 1.0, 1e-9)
ck('SH.low', d['low'], 1.0, 1e-9)
ck('SH.high', d['high'], 1.0, 1e-9)
sw = S.bootstrap({'A': [(a, b_, r) for b_, a, r in items]}, S.paired_difference(S.median_abs_error), n_boot=50)
ck('SH.sign', sw['point'], -1.0, 1e-9)
ck('SH.none', S.paired_difference(S.spearman)([(1, 2, 3)]), None)
# one arm has a value and the other has none (arm b is flat): no difference
ck('SH.one-arm', S.paired_difference(S.spearman)([(1, 5, 1), (2, 5, 2), (3, 5, 3)]), None)
ck('SH.one-arm.rev', S.paired_difference(S.spearman)([(5, 1, 1), (5, 2, 2), (5, 3, 3)]), None)

# SJ. Rule 8.5: bias in the band of 30 and over, and what follows from the two primary tests.
ck('SJ.level.fit', S.LEVEL_FIT, 95.0)
ck('SJ.level.primary', S.LEVEL_PRIMARY, 97.5)
ck('SJ.top', S.top_band_bias([(35, 30), (10, 29.9), (50, 40)]), 7.5, 1e-12)      # the band is the reference's
ck('SJ.top.none', S.top_band_bias([(35, 29.9)]), None)
ck('SJ.smaller', S.bias_not_larger([(28, 33, 30), (42, 43, 40)]), True)
ck('SJ.larger', S.bias_not_larger([(33, 28, 30), (43, 42, 40)]), False)
ck('SJ.same-size', S.bias_not_larger([(27, 33, 30)]), True)                     # -3 against +3: not larger
ck('SJ.sign', S.bias_not_larger([(20, 33, 30)]), False)                         # -10 against +3: larger in size
ck('SJ.novalue', S.bias_not_larger([(20, 33, 10)]), None)
ck('SJ.below-band-ignored', S.bias_not_larger([(28, 33, 30), (99, 0, 29.9)]), True)
for unpaired in ([(20, None, 30)], [(None, 33, 30)], [(20, 33, None)], [(20, float('nan'), 30)], [(20, 30)]):
    try:
        S.bias_not_larger(unpaired)
        ck('SJ.unpaired.%r' % (unpaired,), 'accepted', 'refused')
    except ValueError:
        ck('SJ.unpaired.%r' % (unpaired,), 'refused', 'refused')
    except Exception as e:                      # another error is a failed check, not a stop of this file
        ck('SJ.unpaired.%r' % (unpaired,), 'raised %s' % type(e).__name__, 'refused')
ck('SJ.answer.yes', S.answer(0.01), 'yes')
ck('SJ.answer.zero', S.answer(0.0), 'no')
ck('SJ.answer.no', S.answer(-0.2), 'no')
ck('SJ.answer.novalue', S.answer(None), 'no value')
ck('SJ.readout.both', S.read_out(0.1, 0.2, True), {'q1': 'yes', 'q2': 'yes', 'bias_condition': True, 'recommended': 'A2b'})
ck('SJ.readout.bias', S.read_out(0.1, 0.2, False), {'q1': 'yes', 'q2': 'yes', 'bias_condition': False, 'recommended': 'A2a'})
ck('SJ.readout.novalue', S.read_out(None, None, None), {'q1': 'no value', 'q2': 'no value', 'bias_condition': False, 'recommended': 'dip count'})
ck('SJ.readout.q2only', S.read_out(-0.1, 0.2, True), {'q1': 'no', 'q2': 'yes', 'bias_condition': True, 'recommended': 'A2a'})
for q1, q2, ok, w in ((0.1, None, True, 'A2b'), (0.1, 0.2, True, 'A2b'), (0.1, 0.2, False, 'A2a'), (0.1, 0.2, None, 'A2a'),
                      (0.1, -0.1, False, 'dip count'), (0.0, 0.3, True, 'A2a'), (-0.2, 0.0, True, 'dip count'),
                      (None, None, None, 'dip count'), (0.1, None, False, 'dip count')):
    ck('SJ.recommend.%s.%s.%s' % (q1, q2, ok), S.recommend(q1, q2, ok), w)

# SK. Bootstrap by subject: all recordings of a person are drawn together.
one = S.bootstrap(alt, S.bias)
by_one = S.bootstrap_subjects({k: [[it] for it in v] for k, v in alt.items()}, S.bias)
ck('SK.single', by_one, one)                                   # one recording per subject: the same resamples
two = {'A': [[(k, 0), (k, 0)] for k in range(1, 8)], 'B': [[(100 + k, 0)] * 3 for k in range(5)]}
seen = []


def whole(items):
    count = {}
    for e, _r in items:
        count[e] = count.get(e, 0) + 1
    seen.append(len(items))
    return 1.0 if all((c % 2 == 0) if e < 100 else (c % 3 == 0) for e, c in count.items()) else 0.0


w = S.bootstrap_subjects(two, whole, n_boot=200)
ck('SK.together.low', w['low'], 1.0)
ck('SK.together.point', w['point'], 1.0)
ck('SK.size', sorted(set(seen)), [29])                         # 7 subjects of 2 and 5 subjects of 3, every resample
cl = {'A': [[(1, 0)] * 10, [(-1, 0)] * 10] * 10}               # 20 subjects of 10 equal recordings
wide = S.bootstrap_subjects(cl, S.bias)
ck('SK.width.low', wide['low'], -0.438, 0.07)                  # the unit is 20 subjects (1.96 / sqrt(20)), not 200 recordings
ck('SK.width.high', wide['high'], 0.438, 0.07)
ck('SK.level', S.bootstrap_subjects(cl, S.bias, level=50.0)['high'] < wide['high'], True)
cont = {'A': [[((k * 0.6180339887) % 1.0, 0)] for k in range(60)]}
c1 = S.bootstrap_subjects(cont, S.bias)
c2 = S.bootstrap_subjects(cont, S.bias, seed=5)
ck('SK.seed', (c1['low'], c1['high']) != (c2['low'], c2['high']), True)

# SI. Rule 6.3.
ck('SI.drop', S.keep_or_drop([{'low': 0.1}, {'low': 0.2}]), 'drop')
ck('SI.keep.one', S.keep_or_drop([{'low': 0.1}, {'low': -0.1}]), 'keep')
ck('SI.keep.zero', S.keep_or_drop([{'low': 0.0}, {'low': 1.0}]), 'keep')
ck('SI.keep.none', S.keep_or_drop([{'low': None}, {'low': 1.0}]), 'keep')
ck('SI.keep.empty', S.keep_or_drop([]), 'keep')

report()
sys.exit(1 if fails else 0)
