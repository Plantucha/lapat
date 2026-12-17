#!/usr/bin/env python3
# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""est_kat.py -- known-answer test of est.py on hand-made series. Every expected value was worked out by hand.
Usage: python3 -I -B est_kat.py [path of the module under test]   (exit 0 = all checks pass)"""
import importlib.util
import os
import sys

path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'est.py')
spec = importlib.util.spec_from_file_location('est_under_test', path)
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)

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


def report():
    print('checks %d, failed %d' % (checks, len(fails)))
    for f in fails[:40]:
        print('  FAIL ' + f)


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


def dip(depth, hold):
    """One per second down from 96 to 96 - depth, `hold` seconds at the bottom, one per second up."""
    down = [96 - k for k in range(1, depth)]
    return down + [96 - depth] * hold + list(reversed(down)) + [96]


def night(depth, hold, lead=400, tail=200):
    return [96] * lead + dip(depth, hold) + [96] * tail


def run(s, p=None):
    if p is None:
        p = [60] * len(s)
    return E.dips(list(s), list(p))


# A. One slow dip of 4 points, 17 s at the bottom.
s = night(4, 17)
ck('A.len', len(s), 624)
d = run(s)
ck('A.odi3_count', d['odi3_count'], 1)
ck('A.odi4_count', d['odi4_count'], 1)
ck('A.odi3_rate', d['odi3_rate'], 5.8)
ck('A.odi4_rate', d['odi4_rate'], 5.8)
ck('A.a0', d['a0'], 6.4)
e3 = d['odi3_events'][0] if d['odi3_events'] else {}
e4 = d['odi4_events'][0] if d['odi4_events'] else {}
for k, w in (('start', 402), ('end_raw', 421), ('end', 421), ('dur', 19), ('nadir', 92), ('nadir_idx', 403),
             ('baseline', 96), ('missing', 0)):
    ck('A.e3.' + k, e3.get(k), w)
for k, w in (('start', 403), ('end_raw', 420), ('dur', 17)):
    ck('A.e4.' + k, e4.get(k), w)
ck('A.burden', E.hypoxic_burden(s, d['bl'], d['odi3_events'], d['n_measured']), 74 * 60 / 624, 1e-9)

# B. Length limit of 10 measured seconds.
for hold, w3, w4 in ((10, 1, 1), (9, 1, 0), (8, 1, 0), (7, 0, 0)):
    d = run(night(4, hold))
    ck('B.hold%d.odi3' % hold, d['odi3_count'], w3)
    ck('B.hold%d.odi4' % hold, d['odi4_count'], w4)

# C. A dip of exactly 3 points is a 3 % event and not a 4 % event.
d = run(night(3, 10))
ck('C.odi3', d['odi3_count'], 1)
ck('C.odi4', d['odi4_count'], 0)
d = run(night(3, 9))
ck('C.odi3.short', d['odi3_count'], 0)
d = run(night(2, 30))
ck('C.depth2', d['odi3_count'], 0)

# D. A missing second inside an event is not a measured second.
s = night(4, 10)
s[406] = None
d = run(s)
ck('D.odi3', d['odi3_count'], 1)
ck('D.odi4', d['odi4_count'], 0)
ck('D.missing', d['odi3_events'][0]['missing'] if d['odi3_events'] else None, 1)
ck('D.dur', d['odi3_events'][0]['dur'] if d['odi3_events'] else None, 11)
ck('D.n', d['n_measured'], 616)
ck('D.burden', E.hypoxic_burden(s, d['bl'], d['odi3_events'], d['n_measured']), 42 * 60 / 616, 1e-9)

# E. Under 60 measured seconds there is no rate.
d = run([96] * 59)
ck('E.59.count', d['odi4_count'], None)
ck('E.59.rate', d['odi3_rate'], None)
ck('E.59.a0', d['a0'], None)
d = run([96] * 60)
ck('E.60.count', d['odi4_count'], 0)
ck('E.60.rate', d['odi3_rate'], 0.0)
ck('E.60.a0', d['a0'], 0.0)

# F. An event still open at the end of the recording is counted.
s = [96] * 400 + [95, 94, 93] + [92] * 12
d = run(s)
ck('F.odi4', d['odi4_count'], 1)
e4 = d['odi4_events'][0] if d['odi4_events'] else {}
ck('F.end', e4.get('end'), 414)
ck('F.end_raw', e4.get('end_raw'), 415)
ck('F.dur', e4.get('dur'), 12)

# G. Baseline.
bl = E.ceiling_baseline([96] * 10)
ck('G.first', bl[0], None)
ck('G.second', bl[1], 96)
bl = E.ceiling_baseline([None] * 10 + [96] * 5)
ck('G.start-of-night', bl[11], 96)
s = [96] * 400 + [None] * 350 + [90] * 100
bl = E.ceiling_baseline(s)
ck('G.gap.750', bl[750], None)
ck('G.gap.751', bl[751], None)
ck('G.gap.809', bl[809], None)
ck('G.gap.810', bl[810], 90)
bl = E.ceiling_baseline(([92] * 3 + [96] * 2) * 60 + [96])
ck('G.centile.low', bl[300], 96)
bl = E.ceiling_baseline([97] * 24 + [96] * 276 + [96])
ck('G.centile.high', bl[300], 96)
bl = E.ceiling_baseline([97] * 31 + [96] * 269 + [96])
ck('G.centile.tip', bl[300], 97)
bl = E.ceiling_baseline([96] + [None] * 300 + [90])
ck('G.window.301', bl[301], None)
bl = E.ceiling_baseline([96] + [None] * 299 + [90])
ck('G.window.300', bl[300], 96)

# H. A fall of 2 points per second is an artifact; the event stays in the ungated count.
s = [96] * 400 + [94] + [92] * 12 + [94, 96] + [96] * 200
d = run(s)
ck('H.odi3_ungated', d['odi3_ungated'], 1)
ck('H.odi4_ungated', d['odi4_ungated'], 1)
ck('H.odi3', d['odi3_count'], 0)
ck('H.odi4', d['odi4_count'], 0)
ck('H.rate', d['odi4_rate'], 0.0)
d = run(s, [None] * len(s))
ck('H.nopulse.odi4', d['odi4_count'], 0)
d = run(night(4, 17), [None] * 624)
ck('H.nopulse.slow', d['odi4_count'], 1)

# I. Loss of a valid pulse around the event.
s = night(4, 17)
p = [60] * 624
for i in range(411, 431):
    p[i] = 0
d = run(s, p)
ck('I.20.odi3', d['odi3_count'], 1)     # 20 of 40 seconds valid: exactly half is not a loss
ck('I.20.odi4', d['odi4_count'], 0)     # 18 of 38 seconds valid
p[410] = 0
d = run(s, p)
ck('I.21.odi3', d['odi3_count'], 0)
ck('I.21.odi4', d['odi4_count'], 0)
ck('I.21.ungated', d['odi3_ungated'], 1)

# J. Pulse step at the edge of the event.
p = [80] * 403 + [40] * 221
d = run(s, p)
ck('J.40.odi3', d['odi3_count'], 0)
ck('J.40.odi4', d['odi4_count'], 0)
p = [80] * 403 + [41] * 221
d = run(s, p)
ck('J.39.odi3', d['odi3_count'], 1)
ck('J.39.odi4', d['odi4_count'], 1)

# P. A steep fall counts from 3 s before the start of the event, not from earlier.
s = night(4, 17)
s[398] = 98                                   # fall of 2 between second 398 and 399
d = run(s)
ck('P.odi3', d['odi3_count'], 0)              # the 3 % event starts at 402: second 399 is inside its look-back
ck('P.odi4', d['odi4_count'], 1)              # the 4 % event starts at 403: second 399 is outside
ck('P.ungated', d['odi3_ungated'], 1)

# K. Preparation of the stored values.
nan = float('nan')
sp, pp = E.prepare([94.5, 94.49, 49.0, 49.5, 50.0, 100.4, 100.6, nan, None], [59.5, nan, 250.2, None, 61.4, 0, 1, 2, 3])
ck('K.spo2', sp, [95, 94, None, 50, 50, 100, None, None, None])
ck('K.pulse', pp, [60, None, 250, None, 61, 0, 1, 2, 3])

# L. Rounding of a published rate.
ck('L.0.25', E.to_fixed(0.25), 0.3)
ck('L.0.75', E.to_fixed(0.75), 0.8)
ck('L.0.35', E.to_fixed(0.35), 0.3)     # the double under 0.35
ck('L.6.38', E.to_fixed(5.8 * 1.1), 6.4)

# M. Terms.
ck('M.t90.half', E.time_under_90([96] * 100 + [89] * 100), 50.0, 1e-12)
ck('M.t90.at90', E.time_under_90([90] * 100), 0.0, 1e-12)
ck('M.t90.short', E.time_under_90([89] * 59), None)
ck('M.delta.2', val(lambda: E.delta_index([96] * 12 + [94] * 12 + [96] * 12)), 2.0, 1e-12)
ck('M.delta.gap', val(lambda: E.delta_index([96] * 12 + [94] * 5 + [None] * 7 + [96] * 12 + [95] * 12)), 1.0, 1e-12)
ck('M.delta.six', val(lambda: E.delta_index([96] * 12 + [94] * 6 + [None] * 6 + [96] * 12 + [95] * 12)), 5 / 3, 1e-12)
ck('M.delta.none', E.delta_index([96] * 12), None)
ev = [{'start': 0, 'end_raw': 3, 'baseline': 95}]
ck('M.burden.clamp', E.hypoxic_burden([92, 96, 93] + [96] * 57, [95] * 60, ev, 60), 5.0, 1e-12)
ck('M.burden.nobase', E.hypoxic_burden([92, 96, 93] + [96] * 57, [95, 95, None] + [95] * 57, ev, 60), 3.0, 1e-12)
ck('M.burden.short', E.hypoxic_burden([92] * 59, [95] * 59, ev, 59), None)

# N. Pulse-rate rises.
p = [60] * 10800


def put(t, vals):
    for k, v in enumerate(vals):
        p[t + k] = v


put(1000, [68] * 10)                              # counts
put(2000, [65] * 10)                              # too small
put(3000, [68] * 2)                               # gone after the 5 s median
put(4000, [68] * 3)                               # counts (3 s)
put(5000, [66] * 10)                              # counts (6 is enough)
put(6000, [68] * 300)                             # one rise: the reference is held
put(8000, [68] * 10 + [63] * 10 + [68] * 10)      # one rise: 63 is not under reference + 3
put(9000, [68] * 10 + [62] * 10 + [68] * 10)      # two rises
ck('N.rate', E.pulse_rises(p), 7 / 3, 1e-12)
ck('N.short', E.pulse_rises([60] * 7199), None)
ck('N.flat', E.pulse_rises([60] * 7200), 0.0, 1e-12)
ck('N.band', E.pulse_rises([60] * 7199 + [250]), None)

# O. The whole path from stored values.
t = E.terms([float(v) + 0.2 for v in night(4, 17)], [60.0] * 624)
ck('O.odi3_rate', t['odi3_rate'], 5.8)
ck('O.a0', t['a0'], 6.4)
ck('O.t90', t['t90'], 0.0, 1e-12)
ck('O.rises', t['rises'], None)
ck('O.share', t['measured_share'], 1.0, 1e-12)
ck('O.burden', t['burden'], 74 * 60 / 624, 1e-9)

# Q. Rates and burden with no artifact gate.
s = [96] * 400 + [94, 93] + [92] * 12 + [94, 96] + [96] * 200      # a fall of 2 at second 400: both events are artifacts
ck('Q.len', len(s), 616)
t = E.terms([float(v) for v in s], [60.0] * 616)
ck('Q.odi3_rate', t['odi3_rate'], 0.0)
ck('Q.odi4_rate', t['odi4_rate'], 0.0)
ck('Q.odi3u_rate', t['odi3u_rate'], 5.8)
ck('Q.odi4u_rate', t['odi4u_rate'], 5.8)
ck('Q.burden', t['burden'], 0.0, 1e-12)
ck('Q.burden_u', t['burden_u'], 51 * 60 / 616, 1e-9)                # 3 + 12 x 4 percent-seconds
ck('Q.a0', t['a0'], 0.0)
t = E.terms([float(v) for v in night(3, 10)], [60.0] * 615)        # a 3 % event that is no 4 % event, no artifact
ck('Q.slow.odi3u_rate', t['odi3u_rate'], 5.9)
ck('Q.slow.odi4u_rate', t['odi4u_rate'], 0.0)
ck('Q.slow.same', t['odi3u_rate'], t['odi3_rate'])
ck('Q.slow.burden_same', t['burden_u'], t['burden'], 1e-12)
t = E.terms([96.0] * 59, [60.0] * 59)
ck('Q.59.odi3u_rate', t['odi3u_rate'], None)
ck('Q.59.burden_u', t['burden_u'], None)

# R. A series with no pulse at all: the gate still acts by its fall rule (an all-missing pulse list, as in the app).
s = [96] * 400 + [94, 93] + [92] * 12 + [94, 96] + [96] * 200      # the steep-fall series of Q
t = E.terms([float(v) for v in s], [])
ck('R.empty.odi3_rate', t['odi3_rate'], 0.0)
ck('R.empty.odi4_rate', t['odi4_rate'], 0.0)
ck('R.empty.odi3u_rate', t['odi3u_rate'], 5.8)
ck('R.empty.a0', t['a0'], 0.0)
ck('R.empty.rises', t['rises'], None)
sp, pp = E.prepare([96.0, 95.0], [])
ck('R.empty.list', pp, [None, None])
t = E.terms([float(v) for v in night(4, 17)], [])                  # a slow dip stays with no pulse
ck('R.empty.slow', t['odi4_rate'], 5.8)
try:
    E.prepare([96.0, 95.0], [60.0])
    ck('R.length', 'no error', 'error')
except ValueError:
    ck('R.length', 'error', 'error')

# S. Delta index: seconds after the last whole block are not a block.
ck('S.delta.tail11', E.delta_index([96] * 12 + [94] * 12 + [80] * 11), 2.0, 1e-12)
ck('S.delta.tail12', E.delta_index([96] * 12 + [94] * 12 + [80] * 12), 8.0, 1e-12)

# T. Pulse-rate rises at the ends of the series.
p = [60] * 7200 + [68] * 3                                         # a rise still open at the end, 3 s long
ck('T.open-at-end', E.pulse_rises(p), 1 / (7203 / 3600), 1e-12)
p = [60] * 7200 + [68] * 2                                         # the last second's window holds 3 values: 60, 68, 68
ck('T.open-at-end.short', E.pulse_rises(p), 0.0, 1e-12)
ck('T.band-after-rounding', E.pulse_rises([60] * 7199 + [29]), None)   # 29 is missing: 7199 measured seconds
ck('T.band-edge', E.pulse_rises([60] * 7199 + [30]), 0.0, 1e-12)
p = [60] * 7300 + [None] * 3 + [68] * 2 + [None] * 3 + [60] * 10     # no window around the two high seconds holds 3 values
ck('T.two-values', E.pulse_rises(p), 0.0, 1e-12)
p = [60] * 7300
p[7250] = None
p[7251] = p[7252] = 72        # windows of 4 values (60, 60, 72, 72) at seconds 7250 to 7252: median 66, a rise of 3 s
ck('T.even-median', E.pulse_rises(p), 1 / (7299 / 3600), 1e-12)

# U. Rounding of stored values at a half (the rule of point 2.4).
sp, pp = E.prepare([89.5, 90.5, 91.49999, 29.5 + 60, 99.5, 100.5], [29.5, 30.4, 220.5, 219.5, 0.5, 1.5])
ck('U.spo2', sp, [90, 91, 91, 90, 100, None])
ck('U.pulse', pp, [30, 30, 221, 220, 1, 2])

report()
sys.exit(1 if fails else 0)
