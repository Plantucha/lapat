# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# oxiread_kat.py -- known-answer test of oxiread.py. The writer below builds synthetic signal files with the struct module and
# shares no code with the reader; every expected value is typed here by hand. No byte of a real file.
# Usage: python3 -I -B oxiread_kat.py <dir of oxiread.py>
import os, sys, math, shutil, struct, tempfile
sys.path.insert(0, sys.argv[1])
import oxiread

T = tempfile.mkdtemp(prefix='okat-', dir=sys.argv[1])
fails = []
NAN = None


def same(got, want, tol=0.02):
    if got is None or len(got) != len(want):
        return False
    for g, w in zip(got, want):
        g = float(g)
        if w is None:
            if not math.isnan(g):
                return False
        elif math.isnan(g) or abs(g - w) > tol:
            return False
    return True


def check(name, ok, note=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(note)[:300]))
    if not ok:
        fails.append(name)


def stops(name, fn, word):
    try:
        fn()
        print('FAIL ' + name + ' (no stop)'); fails.append(name)
    except oxiread.Stop as e:
        check(name + ' -> ' + str(e)[:50], word in str(e), str(e))


def w_edf(tag, date, time, dur, chans, nrec, decl=None):
    """chans: (label, unit, pmin, pmax, dmin, dmax, samples per record, flat list of digital samples)."""
    ns = len(chans)
    f8 = lambda v: str(v).ljust(8)[:8]
    b = '0'.ljust(8) + 'X'.ljust(80) + 'Y'.ljust(80) + date + time + f8(256 * (ns + 1)) + ' ' * 44 + f8(nrec if decl is None else decl) + f8(dur) + str(ns).ljust(4)
    for w, col in ((16, 0), (80, None), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (80, None), (8, 6), (32, None)):
        for c in chans:
            b += ('' if col is None else str(c[col])).ljust(w)[:w]
    raw = b.encode('ascii')
    for r in range(nrec):
        for c in chans:
            n = c[6]
            raw += struct.pack('<%dh' % n, *c[7][r * n:(r + 1) * n])
    p = os.path.join(T, tag)
    open(p, 'wb').write(raw)
    return p


# ---- 8 samples per second form (scale 0..97 on -2048..2047: a declaration, not a cap) ----
D97 = lambda p: int(round(p / 97.0 * 4095 - 2048))
D80 = lambda p: int(round(p / 80.0 * 4095 - 2048))
S = [[95] * 8,                              # 0: plain
     [0, 90, 90, 0, 90, 90, 0, 90],         # 1: three dropouts of eight, median holds
     [0, 95, 0, 0, 95, 0, 95, 0],           # 2: five dropouts, median is the dropout: missing
     [92, 94, 92, 94, 94, 92, 94, 92],      # 3: even count, middle of the two
     [104] * 8,                             # 4: above the declared maximum and above range: missing
     [49.5] * 8,                            # 5: under range: missing
     [50.5] * 8,                            # 6: just inside
     [99.8] * 8,                            # 7: just inside
     [100.4] * 8,                           # 8: just outside: missing
     [88, 89, 90, 91, 92, 93, 94, 95]]      # 9: ramp
WANT_S = [95, 90, NAN, 93, NAN, NAN, 50.5, 99.8, NAN, 91.5]
P = [[60] * 8, [19.5] * 8, [20.5] * 8, [249] * 8, [251] * 8, [70, 72, 70, 72, 70, 72, 70, 72], [60] * 8, [61] * 8, [62] * 8, [63] * 8]
WANT_P = [60, NAN, 20.5, 249, NAN, 71, 60, 61, 62, 63]
decoy = [1234] * (64 * 10)
flat = lambda rows, d: [d(v) for r in rows for v in r]
C8 = [('ECG', 'mV', -5, 5, -2048, 2047, 64, decoy), ('SpO2', '%', 0, 97, -2048, 2047, 8, flat(S, D97)),
      ('Flow', '', -1, 1, -2048, 2047, 8, [7] * 80), ('Pulse', '1/min', 0, 80, -2048, 2047, 8, flat(P, D80))]
p = w_edf('a.rec', '01.01.03', '23.10.00', 1, C8, 10)
r = oxiread.ucd(p)
check('8 Hz oximetry: median per second, range, dropouts, over the declared scale', same(r['spo2'], WANT_S), list(r['spo2']))
check('8 Hz pulse: range 20 to 250, median', same(r['pulse'], WANT_P, 0.03), list(r['pulse']))
check('valid mask counts the finite seconds', int(sum(1 for v in r['valid'] if v)) == 6 and r['sec'] == 10, (r['sec'],))
p = w_edf('b.rec', '01.01.03', '23.10.00', 1, C8, 7, decl=10)
check('file shorter than declared: only the seconds present', same(oxiread.ucd(p)['spo2'], WANT_S[:7]))
p = w_edf('c.rec', '01.01.03', '23.10.00', 1, C8, 10, decl=-1)
check('record count not declared: taken from the file size', same(oxiread.ucd(p)['spo2'], WANT_S))
p = w_edf('d.rec', '01.01.03', '23.10.00', 1, C8[:3], 10)
r = oxiread.ucd(p)
check('no pulse channel: pulse absent, oximetry read', r['pulse'] is None and same(r['spo2'], WANT_S))
p1 = w_edf('e.rec', '01.01.03', '23.10.00', 1, [C8[0], C8[2]], 10)
stops('no oximetry channel stops', lambda: oxiread.ucd(p1), 'no oximetry')
bad = list(C8[1]); bad[1] = 'V'
p2 = w_edf('f.rec', '01.01.03', '23.10.00', 1, [C8[0], tuple(bad)], 10)
stops('oximetry name with another unit stops', lambda: oxiread.ucd(p2), 'another unit')
p3 = w_edf('g.rec', '01.01.03', '23.10.00', 2, [('SpO2', '%', 0, 97, -2048, 2047, 3, [D97(95)] * 30)], 10)
stops('rate that is not whole per second stops', lambda: oxiread.ucd(p3), 'another rate')
p4 = w_edf('h.rec', '01.01.03', '23.10.00', 1, [C8[1], C8[1]], 10)
stops('oximetry name twice stops', lambda: oxiread.ucd(p4), 'twice')
p5 = os.path.join(T, 'i.rec'); open(p5, 'wb').write(b'0' + b' ' * 100)
stops('cut header stops', lambda: oxiread.ucd(p5), 'header')


# ---- 1 sample per second form in several files (scale 0..102.3 on 0..1023; pulse 0..255 on 0..255) ----
def part(tag, time, sp, pu, date='03.02.01'):
    ch = [('Mic', 'V', -1, 1, -32768, 32767, 50, [321] * (50 * len(sp))),
          ('SpO2', '%', 0, 102.3, 0, 1023, 1, [int(round(v * 10)) for v in sp]),
          ('PulseRate', '', 0, 255, 0, 255, 1, list(pu))]
    return w_edf(tag, date, time, 1, ch, len(sp))


def w_rml(tag, start, durn):
    p = os.path.join(T, tag)
    open(p, 'w').write('<?xml version="1.0"?><PatientStudy xmlns="http://example.invalid/r"><Acquisition><Sessions><Session>'
                       '<RecordingStart>%s</RecordingStart><Duration>%s</Duration></Session></Sessions></Acquisition></PatientStudy>' % (start, durn))
    return p


A = part('p3.edf', '22.00.00', [90 + 0.1 * (i % 50) for i in range(100)], [60 + i % 40 for i in range(100)])   # names not in time order
B = part('p1.edf', '22.01.50', [80.0] * 49 + [45.0], [10] + [100] * 49)          # starts 110 s after the base: gap 100..109
C = part('p2.edf', '22.02.40', [97.0] * 60, [255] + [55] * 59)                  # starts at 160 s, joins the end of B
r = oxiread.psga([C, A, B], w_rml('s1.rml', '2001-02-03T22:00:05', 200))
sp = r['spo2']; pu = r['pulse']
want = [90 + 0.1 * ((k + 5) % 50) for k in range(95)] + [NAN] * 10 + [80.0] * 49 + [NAN] + [97.0] * 45
check('parts joined by start time on the scoring axis (shift 5 s, gap, range)', same(sp, want, 0.001), (len(sp), list(sp[90:110])))
check('spot values typed by hand', len(sp) == 200 and abs(sp[0] - 90.5) < 1e-6 and abs(sp[94] - 94.9) < 1e-6 and math.isnan(sp[95])
      and math.isnan(sp[104]) and sp[105] == 80.0 and math.isnan(sp[154]) and sp[155] == 97.0 and sp[199] == 97.0, list(sp[:3]))
check('pulse on the same axis', pu[0] == 65 and math.isnan(pu[105]) and pu[106] == 100 and math.isnan(pu[155]) and pu[156] == 55, list(pu[100:108]))
check('gap count, file count, valid seconds', r['gaps'] == 1 and r['files'] == 3 and int(r['valid'].sum()) == 189, (r['gaps'], r['files'], int(r['valid'].sum())))
r = oxiread.psga([A], w_rml('s2.rml', '2001-02-03T21:59:53.000', 120))
sp = r['spo2']
check('scoring starts 7 s before the signal: missing until it starts, then missing after it ends',
      len(sp) == 120 and all(math.isnan(v) for v in sp[:7]) and sp[7] == 90.0 and abs(sp[106] - 94.9) < 1e-6 and all(math.isnan(v) for v in sp[107:]), list(sp[:9]))
N = w_edf('p5.edf', '03.02.01', '22.01.40', 1, [('SpO2', '%', 0, 102.3, 0, 1023, 1, [930] * 20)], 20)
r = oxiread.psga([A, N], w_rml('s7.rml', '2001-02-03T22:00:00', 120))
check('one part without a pulse channel: pulse absent for the recording, oximetry joined', r['pulse'] is None and r['spo2'][100] == 93.0 and r['gaps'] == 0)
O = part('p4.edf', '22.01.30', [70.0] * 30, [70] * 30)
s1 = w_rml('s3.rml', '2001-02-03T22:00:00', 200)
stops('overlapping parts stop', lambda: oxiread.psga([A, O], s1), 'overlap')
s4 = w_rml('s4.rml', '2001-02-03T22:10:01', 200)
stops('scoring clock 601 s from the signal stops', lambda: oxiread.psga([A], s4), 'clock')
s5 = w_rml('s5.rml', '2001-02-03T22:10:00', 200)
check('scoring clock 600 s from the signal is taken (all missing here)', bool(all(math.isnan(v) for v in oxiread.psga([A], s5)['spo2'])))
s6 = w_rml('s6.rml', 'yesterday', 200)
stops('scoring start not readable stops', lambda: oxiread.psga([A], s6), 'not readable')
shutil.rmtree(T)
print('KAT %s: %d failed' % ('GREEN' if not fails else 'RED', len(fails)))
sys.exit(1 if fails else 0)
