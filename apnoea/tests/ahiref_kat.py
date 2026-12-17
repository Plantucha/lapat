# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# ahiref_kat.py -- known-answer test of ahiref.py. The writers below build synthetic files from hand-set plans and
# share no code with the reader; every expected figure is typed here by hand, not computed by the reader's logic.
# No byte of a real file. Usage: python3 -I -B ahiref_kat.py <dir of ahiref.py>
import os, sys, shutil, tempfile
sys.path.insert(0, sys.argv[1])
import ahiref

T = tempfile.mkdtemp(prefix='kat-', dir=sys.argv[1])
fails = []


def check(name, got, want):
    ok = True
    for k, v in want.items():
        g = got.get(k)
        if (g is None) != (v is None) or (v is not None and abs(g - v) > 1e-9):
            ok = False
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  got %r want %r' % (got, want)))
    if not ok:
        fails.append(name)


def stops(name, fn, word):
    try:
        fn()
        print('FAIL ' + name + ' (no stop)'); fails.append(name)
    except ahiref.Stop as e:
        ok = word in str(e)
        print(('PASS ' if ok else 'FAIL ') + name + ' -> ' + str(e)[:60])
        if not ok:
            fails.append(name)


def clock(start, off):
    s = (start + off) % 86400
    return '%02d:%02d:%02d' % (s // 3600, s // 60 % 60, s % 60)


def w_ucd(tag, start, plan, rows, nrec=None, extra=''):
    codes = []
    for code, n in plan:
        codes += [code] * n
    nrec = len(codes) * 30 if nrec is None else nrec
    h = bytearray(b' ' * 256)
    h[168:176] = b'01.01.03'
    h[176:184] = ('%02d.%02d.%02d' % (start // 3600, start // 60 % 60, start % 60)).encode()
    h[236:244] = str(nrec).ljust(8).encode()
    h[244:252] = b'1       '
    rec = os.path.join(T, tag + '.rec'); st = os.path.join(T, tag + '_stage.txt'); ev = os.path.join(T, tag + '_respevt.txt')
    open(rec, 'wb').write(bytes(h))
    open(st, 'w', newline='').write(''.join(c + '\r\n' for c in codes))
    L = ['Respiratory Event List', '', 'Respiratory Event           Desaturation   Snore Arousal     B/T',
         'Time       Type   PB/CS  Duration  Low    %Drop                 Rate  Change', '']
    for i, (off, ty) in enumerate(rows):
        t = clock(start, off)
        if ty == 'PB':
            L.append('%s  PB EVENT  PB      14                       -     -' % t)
        elif i % 3 == 0:
            L.append('%s  %-9s         17                       -     +' % (t, ty))
        elif i % 3 == 1:
            L.append('%s  %-9s         14       87.8    4.8     -     +' % (t, ty))
        else:
            L.append('%s  %-9s         18       88.5    6.1     -     -      56.6   -7.4' % (t, ty))
    open(ev, 'w', newline='').write('\r\n'.join(L) + '\r\n' + extra + '\x1a')
    return rec, st, ev


# ---- UCD form, case 1: start 23:10:00, 720 epochs = 6 h ----
P1 = [('0', 60), ('3', 240), ('6', 10), ('7', 10), ('8', 10), ('1', 120), ('5', 60), ('2', 30), ('4', 60), ('0', 120)]
R1 = [(100, 'HYP-O'), (1799, 'HYP-C'), (1800, 'APNEA-O'), (3000, 'APNEA-C'), (5000, 'HYP-M'), (5001, 'PB'), (5050, 'POSSIBLE'),
      (8999, 'HYP-O'), (9000, 'APNEA-M'), (9300, 'APNEA-M'), (9600, 'APNEA-M'), (9900, 'APNEA-M'), (13500, 'HYP-C'),
      (15300, 'HYP-O'), (16200, 'APNEA-O'), (17999, 'HYP-O'), (18000, 'HYP-O'), (21599, 'HYP-O')]
V1 = [not (4900 <= s <= 5100 or 16000 <= s <= 16999) for s in range(21600)]
f = w_ucd('u1', 23 * 3600 + 600, P1, R1)
check('ucd planted (wake, artifact, indeterminate, code 8, midnight, PB, POSSIBLE, gap)', ahiref.ucd(*f, valid=V1),
      {'n_all': 16, 'n_sleep': 9, 'sleep_h': 4.25, 'rec_h': 6.0, 'scored_h': 5.75, 'n_valid': 14, 'valid_h': 20399 / 3600.0})
check('ucd no oximetry given: secondary absent', ahiref.ucd(*f), {'n_sleep': 9, 'n_valid': None, 'valid_h': None})
f = w_ucd('u2', 22 * 3600, [('3', 300)], [])
check('ucd zero events', ahiref.ucd(*f, valid=[True] * 9000), {'n_all': 0, 'n_sleep': 0, 'sleep_h': 2.5, 'n_valid': 0, 'valid_h': 2.5})
f = w_ucd('u3', 11 * 60 + 4, [('2', 240)], [(1089, 'HYP-C')])
check('ucd start after midnight', ahiref.ucd(*f), {'n_all': 1, 'n_sleep': 1, 'sleep_h': 2.0})
f = w_ucd('u4', 22 * 3600, [('3', 300)], [(60, 'APNEA-X')])
stops('ucd unknown event type stops', lambda: ahiref.ucd(*f), 'event type')
f5 = w_ucd('u5', 22 * 3600, [('3', 299), ('9', 1)], [(60, 'HYP-O')])
stops('ucd unknown stage code stops', lambda: ahiref.ucd(*f5), 'stage code')
f6 = w_ucd('u6', 22 * 3600, [('3', 300)], [(9000, 'HYP-O')])
stops('ucd event outside the recording stops', lambda: ahiref.ucd(*f6), 'outside')
f7 = w_ucd('u7', 22 * 3600, [('3', 300)], [(60, 'HYP-O')], nrec=12000)
stops('ucd stage count against recording length stops', lambda: ahiref.ucd(*f7), 'stage count')
f8 = w_ucd('u8', 22 * 3600, [('3', 300)], [(60, 'HYP-O')], extra='Total events 1\r\n')
stops('ucd stray row stops', lambda: ahiref.ucd(*f8), 'neither')


def w_rml(tag, durn, user, events, ns=True, machine=True, evlist=True):
    x = 'xmlns="http://example.invalid/rml"' if ns else ''
    s = ['<?xml version="1.0" encoding="utf-8"?>', '<PatientStudy %s>' % x,
         '<Acquisition><Sessions><Session><RecordingStart>2001-02-03T22:00:00</RecordingStart><Duration>%s</Duration>'
         '<LightsOff>2001-02-03T22:05:00</LightsOff><Segments/></Session></Sessions></Acquisition>' % durn,
         '<ScoringData><StagingData StagingDisplay="NeuroAdultAASM">']
    if machine:
        s.append('<MachineStaging><NeuroAdultAASMStaging><Stage Type="NonREM2" Start="0"/></NeuroAdultAASMStaging>'
                 '<PneumoStaging><Stage Type="QuietSleep" Start="0"/></PneumoStaging></MachineStaging>')
    s.append('<UserStaging><NeuroAdultAASMStaging>' + ''.join('<Stage Type="%s" Start="%s"/>' % (t, a) for a, t in user)
             + '</NeuroAdultAASMStaging></UserStaging></StagingData>')
    if evlist:
        s.append('<Events>' + ''.join('<Event Family="%s" Type="%s" Start="%s" Duration="12.5"><O2Before>95</O2Before></Event>' % (fa, ty, a)
                                      for a, fa, ty in events) + '</Events>')
    s.append('</ScoringData><EventFilters><KeepEventsInWake>false</KeepEventsInWake></EventFilters></PatientStudy>')
    p = os.path.join(T, tag + '.rml')
    open(p, 'w').write('\n'.join(s))
    return p


RS = 'Respiratory'
U1 = [(0, 'Wake'), (615.5, 'NonREM1'), (1200, 'NonREM2'), (3000, 'NotScored'), (3300, 'NonREM3'), (5000, 'REM'), (6000, 'Wake'),
      (6500, 'NonREM2'), (13000, 'Wake')]
E1 = [(13000, RS, 'ObstructiveApnea'), (12999.9, RS, 'ObstructiveApnea'), (6499.5, RS, 'Hypopnea'), (6000, RS, 'Hypopnea'),
      (5500, RS, 'MixedApnea'), (4300, 'SpO2', 'RelativeDesaturation'), (4200, 'Neuro', 'Arousal'), (4100, RS, 'PeriodicRespiration'),
      (4000, RS, 'RERA'), (3300, RS, 'ObstructiveHypopnea'), (3299.99, RS, 'ObstructiveHypopnea'), (3000, RS, 'MixedApnea'),
      (2999.9, RS, 'CentralApnea'), (615.5, RS, 'Hypopnea'), (615.4, RS, 'Hypopnea'), (100, RS, 'ObstructiveApnea')]
V2 = [not (5400 <= s <= 5600) for s in range(14400)]
p = w_rml('r1', 14400, U1, E1)
check('rml planted (wake, not scored, off-grid edges, decoy families, machine staging ignored, gap)', ahiref.psga(p, valid=V2),
      {'n_all': 12, 'n_sleep': 5, 'sleep_h': 11584.5 / 3600.0, 'rec_h': 4.0, 'scored_h': 14100 / 3600.0, 'n_valid': 11, 'valid_h': 14199 / 3600.0})
p = w_rml('r2', 9000, [(600, 'NonREM2')], [], ns=False)
check('rml zero events, staging starts late, no namespace', ahiref.psga(p), {'n_all': 0, 'n_sleep': 0, 'sleep_h': 8400 / 3600.0, 'scored_h': 8400 / 3600.0, 'n_valid': None})
p3 = w_rml('r3', 9000, [(0, 'NonREM2')], [(50, RS, 'Bradypnea')])
stops('rml unknown respiratory type stops', lambda: ahiref.psga(p3), 'event type')
p4 = w_rml('r4', 9000, [(0, 'QuietSleep')], [])
stops('rml unknown user stage stops', lambda: ahiref.psga(p4), 'stage type')
p5 = w_rml('r5', 9000, [(0, 'NonREM2')], [], evlist=False)
stops('rml without an event list stops', lambda: ahiref.psga(p5), 'no event list')
p6 = w_rml('r6', 9000, [], [])
stops('rml without user staging stops (machine staging is not taken)', lambda: ahiref.psga(p6), 'no user staging')
shutil.rmtree(T)
print('KAT %s: %d failed' % ('GREEN' if not fails else 'RED', len(fails)))
sys.exit(1 if fails else 0)
