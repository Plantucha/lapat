# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# isl_kat.py -- known-answer test of the iSLEEPS loader (isl.py) and of its table writer (reftable_isl.py).
# Every input is synthetic and is written here by an own workbook writer and an own signal-file writer; every expected
# figure is worked by hand in the comments. Usage: python3 -I -B isl_kat.py <loader dir>
import os, sys, shutil, zipfile, tempfile, subprocess
sys.path.insert(0, sys.argv[1])
import numpy as np
import isl, ahiref, oxiread

M = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
N = [0]; BAD = []


def ck(cond, name):
    N[0] += 1
    if not cond:
        BAD.append(name)
        print('FAIL', name)


def stops(fn, text, name):
    try:
        fn()
    except (ahiref.Stop, oxiread.Stop) as e:
        ck(text in str(e), name + ' (text: ' + str(e)[:40] + ')')
        return
    except Exception as e:
        ck(False, name + ' (other error ' + type(e).__name__ + ')')
        return
    ck(False, name + ' (no stop)')


def sheet(rows, sst, inline):
    out = ['<?xml version="1.0" encoding="UTF-8"?><worksheet xmlns="%s"><sheetData>' % M]
    for ri, r in enumerate(rows, 1):
        cs = []
        for ci, v in enumerate(r):
            if v is None:
                continue
            ref = 'ABCDEFGH'[ci] + str(ri)
            if isinstance(v, str):
                if inline:
                    cs.append('<c r="%s" t="inlineStr"><is><t>%s</t></is></c>' % (ref, v))
                else:
                    sst.setdefault(v, len(sst))
                    cs.append('<c r="%s" t="s"><v>%d</v></c>' % (ref, sst[v]))
            else:
                cs.append('<c r="%s"><v>%s</v></c>' % (ref, repr(float(v))))
        out.append('<row r="%d">%s</row>' % (ri, ''.join(cs)))
    out.append('</sheetData></worksheet>')
    return ''.join(out)


def book(path, prof, flow, inline=False, names=('Sleep profile', 'Flow Events')):
    sst = {}
    sheets = [('Other', [['x', 1.0]]), (names[1], flow), (names[0], prof)]
    with zipfile.ZipFile(path, 'w') as z:
        wb = ['<?xml version="1.0" encoding="UTF-8"?><workbook xmlns="%s" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>' % M]
        rl = ['<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
        for i, (nm, rows) in enumerate(sheets):
            wb.append('<sheet name="%s" sheetId="%d" r:id="rId%d"/>' % (nm, i + 1, 9 - i))
            rl.append('<Relationship Id="rId%d" Type="t" Target="worksheets/part%d.xml"/>' % (9 - i, i))
            z.writestr('xl/worksheets/part%d.xml' % i, sheet(rows, sst, inline))
        z.writestr('xl/workbook.xml', ''.join(wb) + '</sheets></workbook>')
        z.writestr('xl/_rels/workbook.xml.rels', ''.join(rl) + '</Relationships>')
        if not inline:
            z.writestr('xl/sharedStrings.xml', '<?xml version="1.0" encoding="UTF-8"?><sst xmlns="%s">%s</sst>' % (M, ''.join('<si><t>%s</t></si>' % s for s in sst)))


def prof(t0, stages, rate=30.0, step=30.0):
    R = [['Signal ID', 'SchlafProfil\\profil'], ['Start Time', t0], ['Unit'], ['Signal Type', 'Discret'],
         ['Events list', 'N3,N2,N1,REM,Wake,Artefact'], ['Rate [s]', rate], ['Time', 'Value']]
    return R + [[t0 + i * step / 86400.0, s] for i, s in enumerate(stages)]


def flow(t0, events, stage_col=True):
    """events: (seconds from t0, name, own stage cell); None in the list is a row with no cell."""
    R = [['Signal ID', 'FlowD\\flow'], ['Start Time', t0], ['Unit', 's'], ['Signal Type', 'Impuls'],
         ['Time start', 'Time end', 'Value', 'Event name'] + (['Sleep stage'] if stage_col else [])]
    for e in events:
        if e is None:
            R.append([])
        else:
            a = t0 + e[0] / 86400.0
            R.append([a, a + 10.0 / 86400.0, 10.0, e[1]] + ([e[2]] if stage_col and e[2] is not None else []))
    return R


def edf(path, date, clock, nsec, phase=0, bad=(), unit=('%', 'bpm')):
    """Three channels: one of 8 per second, then Pulse and SPO2 of 4 per second. Second k of the file holds the oximetry
    value 90 + ((k + phase) % 7) (three samples of it and one a unit higher) and the pulse value 60 + (k % 11)."""
    sig = [('EEG C3', 'uV', 8, -100, 100, -2048, 2047), ('Pulse', unit[1], 4, 0, 255, 0, 255), ('SPO2', unit[0], 4, 0, 255, 0, 255)]
    f = lambda k, w: b''.join(str(s[k]).encode().ljust(w) for s in sig)
    blank = lambda w: b''.join(b''.ljust(w) for s in sig)
    h = (b'0'.ljust(8) + b'X'.ljust(80) + b'Y'.ljust(80) + date.encode() + clock.encode() + str(256 * 4).encode().ljust(8) + b''.ljust(44)
         + str(nsec).encode().ljust(8) + b'1'.ljust(8) + b'3'.ljust(4))
    h += f(0, 16) + blank(80) + f(1, 8) + f(3, 8) + f(4, 8) + f(5, 8) + f(6, 8) + blank(80) + f(2, 8) + blank(32)
    a = np.zeros((nsec, 16), '<i2')
    k = np.arange(nsec)
    a[:, :8] = (k % 100)[:, None]
    a[:, 8:12] = (60 + (k % 11))[:, None]
    v = 90 + ((k + phase) % 7)
    for b in bad:
        v[b] = 30
    a[:, 12:16] = v[:, None]
    a[:, 14] += 1
    with open(path, 'wb') as g:
        g.write(h); g.write(a.tobytes())


def day(d, h, m, s):
    return d + (h * 3600 + m * 60 + s) / 86400.0


T = tempfile.mkdtemp(prefix='islkat-')
try:
    # ---- case 1: the full path, shared strings ------------------------------------------------------------------------
    # Profile: 300 epochs from 22:00:20. Epochs 0-19 Wake, 20-259 N2, 260-279 REM, 280-289 A, 290-299 Wake.
    # Sleep = 260 epochs = 7800 s. Scored = 290 epochs = 8700 s. Profile length 9000 s.
    st = ['Wake'] * 20 + ['N2'] * 240 + ['REM'] * 20 + ['A'] * 10 + ['Wake'] * 10
    t0 = day(45000, 22, 0, 20)
    ev = [(100.0, 'Hypopnea', 'Wake'),              # epoch 3, Wake
          (600.0, 'Obstructive Apnea', 'N2'),       # the first second of epoch 20: N2, sleep
          (599.5, 'Central Apnea', 'Wake'),         # epoch 19, Wake
          (1000.25, 'Mixed Apnea', 'N2'),           # epoch 33, sleep; its second has bad oximetry
          (5000.0, 'RERA', 'N2'),                   # not counted
          None,                                     # row with no cell
          (3000.0, 'Body event', 'N2'),             # not counted
          (7800.0, 'Hypopnea', 'N2'),               # epoch 260 is REM: sleep; own cell differs
          (8400.0, 'Obstructive Hypopnea', 'A'),    # epoch 280, unscored
          (8700.0, 'Central Hypopnea', 'Wake'),     # epoch 290, Wake
          (8990.0, 'Hypopnea', 'Wake')]             # epoch 299, Wake; after the end of the signal
    x1 = T + '/a.xlsx'; e1 = T + '/a.edf'
    book(x1, prof(t0, st), flow(t0, ev))
    # Signal: another date, starts 22:00:00 = 20 s before the profile, 8900 s long. Profile second k = file second k + 20,
    # so profile seconds 0..8879 have signal and 8880..8999 have none. File seconds 1020..1029 (profile 1000..1009) are bad.
    edf(e1, '03.02.19', '22.00.00', 8900, bad=range(1020, 1030))
    w = isl.workbook(x1)
    ck(len(w['ev']) == 8, 'case 1 counted events')
    ck((w['cell_n'], w['cell_diff']) == (8, 1), 'case 1 own stage cells')
    ck(w['cls'][19:21] == ['W', 'S'] and w['cls'][280] == 'U', 'case 1 classes')
    s = isl.signal(e1, w['t0'], 9000)
    ck(abs(s['diff'] - 20.0) < 1e-3, 'case 1 shift')
    k = np.arange(9000)
    exp = (90 + ((k + 20) % 7)).astype(float); exp[1000:1010] = np.nan; exp[8880:] = np.nan
    ck(np.array_equal(np.isnan(s['spo2']), np.isnan(exp)) and np.array_equal(s['spo2'][~np.isnan(exp)], exp[~np.isnan(exp)]), 'case 1 oximetry series')
    ep = (60 + ((k + 20) % 11)).astype(float); ep[8880:] = np.nan
    ck(np.array_equal(s['pulse'][:8880], ep[:8880]) and np.isnan(s['pulse'][8880:]).all(), 'case 1 pulse series')
    r = isl.index(w, s['valid'])
    ck(r['n_all'] == 8 and r['n_sleep'] == 3, 'case 1 counts')        # sleep: 600.0, 1000.25, 7800.0
    ck(r['n_valid'] == 6, 'case 1 valid count')                       # all but 1000.25 (bad) and 8990.0 (no signal)
    ck(abs(r['sleep_h'] - 7800 / 3600.0) < 1e-9 and abs(r['scored_h'] - 8700 / 3600.0) < 1e-9 and abs(r['rec_h'] - 2.5) < 1e-9, 'case 1 hours')
    ck(abs(r['valid_h'] - 8870 / 3600.0) < 1e-9, 'case 1 valid hours')  # 8880 - 10 bad seconds
    ck(isl.key(w)[0][0] == 'Central Apnea' and len(isl.key(w)) == 8, 'case 1 key')

    # ---- case 2: inline strings, no own stage column, the profile starts before the signal ------------------------------
    x2 = T + '/b.xlsx'; e2 = T + '/b.edf'
    book(x2, prof(t0, st), flow(t0, ev, stage_col=False), inline=True)
    edf(e2, '01.01.20', '22.00.45', 9000)                              # 25 s after the profile: shift -25
    w2 = isl.workbook(x2)
    ck((w2['cell_n'], w2['cell_diff']) == (0, 0) and len(w2['ev']) == 8, 'case 2 no stage column')
    ck(isl.key(w2) == isl.key(w), 'case 2 same key from the other cell form')
    s2 = isl.signal(e2, w2['t0'], 9000)
    ck(abs(s2['diff'] + 25.0) < 1e-3 and np.isnan(s2['spo2'][:25]).all() and s2['spo2'][25] == 90.0 and s2['spo2'][8999] == 90 + (8974 % 7), 'case 2 series')
    r2 = isl.index(w2, s2['valid'])
    ck(r2['n_valid'] == 8 and abs(r2['valid_h'] - 8975 / 3600.0) < 1e-9, 'case 2 valid')

    # ---- case 3: midnight between the two clocks -------------------------------------------------------------------------
    t3 = day(45010, 23, 59, 50)
    x3 = T + '/c.xlsx'; e3 = T + '/c.edf'
    book(x3, prof(t3, ['N2'] * 10), flow(t3, [(15.0, 'Hypopnea', 'N2')]))
    edf(e3, '05.05.21', '00.00.05', 400)                               # the profile starts 15 s before the signal
    w3 = isl.workbook(x3)
    s3 = isl.signal(e3, w3['t0'], 300)
    ck(abs(s3['diff'] + 15.0) < 1e-3 and np.isnan(s3['spo2'][:15]).all() and s3['spo2'][15] == 90.0, 'case 3 midnight')
    ck(isl.key(w3) == (('Hypopnea', 5.0),), 'case 3 key time of day')
    # ---- stops of the signal side ------------------------------------------------------------------------------------------
    edf(T + '/d.edf', '05.05.21', '00.10.05', 400)                     # 615 s after the profile
    stops(lambda: isl.signal(T + '/d.edf', w3['t0'], 300), 'clock of profile and signal differ', 'clock over 600 s')
    edf(T + '/d2.edf', '05.05.21', '00.09.45', 400)                    # 595 s: allowed
    ck(abs(isl.signal(T + '/d2.edf', w3['t0'], 300)['diff'] + 595.0) < 1e-3, 'clock under 600 s')
    edf(T + '/e.edf', '05.05.21', '00.00.05', 400, unit=('uV', 'bpm'))
    stops(lambda: isl.signal(T + '/e.edf', w3['t0'], 300), 'another unit', 'oximetry in another unit')
    edf(T + '/e2.edf', '05.05.21', '00.00.05', 400, unit=('%', 'uV'))
    stops(lambda: isl.signal(T + '/e2.edf', w3['t0'], 300), 'another unit', 'pulse in another unit')

    # ---- stops and names of the workbook side -----------------------------------------------------------------------------
    def wb(stages, events, **kw):
        p = T + '/t.xlsx'
        book(p, prof(t0, stages, **{k: v for k, v in kw.items() if k in ('rate', 'step')}), flow(t0, events),
             names=kw.get('names', ('Sleep profile', 'Flow Events')))
        return isl.workbook(p)
    base = ['N2'] * 10
    stops(lambda: wb(base, [(10.0, 'Apnea', 'N2')]), 'event name not in the rules table', 'unknown event name')
    stops(lambda: wb(base + ['S2'], [(10.0, 'Hypopnea', 'N2')]), 'stage name not in the rules table', 'unknown stage name')
    stops(lambda: wb(base, [(10.0, 'Hypopnea', 'N2')], rate=60.0), 'profile epoch is not 30 s', 'epoch of 60 s')
    stops(lambda: wb(base, [(10.0, 'Hypopnea', 'N2')], step=60.0), 'profile step is not 30 s', 'step of 60 s')
    stops(lambda: wb(base, [(300.0, 'Hypopnea', 'N2')]), 'event outside the profile', 'event at the end of the profile')
    stops(lambda: wb(base, [(-0.5, 'Hypopnea', 'N2')]), 'event outside the profile', 'event before the profile')
    stops(lambda: wb(base, [(10.0, 'Hypopnea', 'N2')], names=('Sleep profile', 'Flow')), 'no event sheet', 'no event sheet')
    stops(lambda: wb(base, [(10.0, 'Hypopnea', 'N2')], names=('Profile', 'Flow Events')), 'no profile sheet', 'no profile sheet')
    ck(len(wb(base, [(299.9, 'Hypopnea', 'N2'), (0.0, 'Hypopnea', 'N2')])['ev']) == 2, 'first and last second of the profile')
    w4 = wb(['N1', 'N2', 'N3', 'N4', 'REM', 'Wake', 'A', 'Artefact', 'Movement'], [(95.0, 'Hypopnea', 'N4')])
    ck(w4['cls'] == ['S', 'S', 'S', 'S', 'S', 'W', 'U', 'U', 'U'], 'stage table')
    r4 = isl.index(w4)
    ck(r4['n_sleep'] == 1 and abs(r4['sleep_h'] - 150 / 3600.0) < 1e-9 and abs(r4['scored_h'] - 180 / 3600.0) < 1e-9 and r4['n_valid'] is None, 'N4 is sleep; no series')
    try:
        wb(base, [])
        ck(False, 'empty event sheet (no drop)')
    except isl.Empty:
        ck(True, 'empty event sheet')
    try:
        wb(base, [None, None])
        ck(False, 'event sheet of rows with no cell (no drop)')
    except isl.Empty:
        ck(True, 'event sheet of rows with no cell')
    ck(isl.index(wb(base, [(10.0, 'RERA', 'N2')]))['n_all'] == 0, 'a sheet with uncounted rows only is a zero')
    # ---- fingerprint ------------------------------------------------------------------------------------------------------
    shutil.copy(e3, T + '/f.edf')
    edf(T + '/g.edf', '05.05.21', '00.00.06', 400)
    edf(T + '/g2.edf', '05.05.21', '00.00.05', 400, phase=1)
    edf(T + '/g3.edf', '05.05.21', '00.00.05', 401)
    fp = isl.fingerprint
    ck(fp(e3) == fp(T + '/f.edf') and len({fp(e3), fp(T + '/g.edf'), fp(T + '/g2.edf'), fp(T + '/g3.edf')}) == 4, 'fingerprint')

    # ---- the table writer on two synthetic releases ------------------------------------------------------------------------
    # A standard recording: 250 epochs of N2 from 23:00:10 (7500 s), signal from 23:00:00 for 7600 s.
    # Two counted sleep events: index 2 / (7500 / 3600) = 0.960 by both definitions.
    R2 = T + '/rel2/sub'; R1 = T + '/rel1'; KR = T + '/root'; OUT = T + '/out'
    for d in (R2, R1, KR):
        os.makedirs(d)
    tp = day(45100, 23, 0, 10)
    EA = [(600.0, 'Hypopnea', 'N2'), (1200.0, 'Obstructive Apnea', 'N2')]
    EB = [(600.0, 'Hypopnea', 'N2'), (1230.0, 'Obstructive Apnea', 'N2')]

    def rec(d, n, events, phase, epochs=250, sig=True, unit=('%', 'bpm'), copy=None, clock='23.00.00', t0=None):
        q = tp if t0 is None else t0
        book('%s/SN%d.xlsx' % (d, n), prof(q, ['N2'] * epochs), flow(q, events))
        if copy:
            shutil.copy(copy, '%s/SN%d.edf' % (d, n))
        elif sig:
            edf('%s/SN%d.edf' % (d, n), '07.07.22', clock, 7600, phase=phase, unit=unit)
    rec(R2, 1, EA, 0)                                      # used
    rec(R2, 2, EA, 0, copy=R2 + '/SN1.edf')                # same signal, same scoring: SN1 is kept
    rec(R2, 3, EA, 1)                                      # same signal as SN4, other scoring: both dropped
    rec(R2, 4, EB, 1, copy=R2 + '/SN3.edf')
    rec(R2, 5, EA, 2, sig=False)                           # no signal file
    rec(R2, 6, [], 3)                                      # event list empty
    rec(R2, 7, EA, 4, unit=('uV', 'uV'))                   # stop: another unit
    rec(R2, 8, EA, 5, epochs=100)                          # 3000 s of profile: under 2 h of valid oximetry
    rec(R2, 9, [], 6)                                      # empty list on the signal of SN10: SN10 stays
    rec(R2, 10, EA, 6, copy=R2 + '/SN9.edf')               # used
    # Review task 834: a recording whose SIGNAL stops is not a scoring. The profile of SN11 and SN13 starts 1200 s later
    # than the signal clock allows (limit 600 s), and their events ED are at the same times of day as the events EC.
    tq = tp + 1200.0 / 86400.0
    EC = [(1800.0, 'Hypopnea', 'N2'), (2400.0, 'Obstructive Apnea', 'N2')]
    ED = [(600.0, 'Hypopnea', 'N2'), (1200.0, 'Obstructive Apnea', 'N2')]
    rec(R2, 12, EC, 0, clock='23.00.02')                   # used: SN11 on its signal is not a scoring
    rec(R2, 11, ED, 0, t0=tq, copy=R2 + '/SN12.edf')       # stop: clock; lower number, same signal, same event key as SN12
    rec(R2, 13, ED, 0, t0=tq, clock='23.00.03')            # stop: clock; its signal is also in the first release
    for junk in ('~$SN1.xlsx', 'subject_description.xlsx', 'SN1.xlsx.ok', 'SN1.edf.ok', 'SN77.txt'):
        open(R2 + '/' + junk, 'wb').write(b'not a workbook')
    rec(R1, 1, EB, 0, copy=R2 + '/SN1.edf')                # in the second release; its event list differs
    rec(R1, 2, EA, 1, copy=R2 + '/SN3.edf')                # in the second release; same list as SN3 there
    rec(R1, 3, EA, 0, clock='23.00.01')                    # only in the first release (another start stamp): used
    rec(R1, 4, EA, 2)                                      # only in the first release (SN5 there has no signal file): used
    rec(R1, 5, EA, 6, copy=R2 + '/SN9.edf')                # in the second release; same list as SN10 there
    rec(R1, 6, EC, 0, copy=R2 + '/SN12.edf')               # in the second release (SN12 there is a valid scoring)
    rec(R1, 7, EA, 0, copy=R2 + '/SN13.edf')               # the second release has no valid scoring on this signal: used
    env = dict(os.environ, APNOEA_ROOT=KR, APNOEA_ISL1=R1, APNOEA_ISL2=T + '/rel2')
    p = subprocess.run([sys.executable, '-I', '-B', os.path.join(sys.argv[1], 'reftable_isl.py'), sys.argv[1], OUT], env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
    ck(p.returncode == 0 and 'TABLE WRITTEN 20' in p.stdout, 'writer ran')
    if p.returncode != 0:
        print(p.stdout[-800:])
    else:
        ids = {(a, b): c for a, b, c in (l.split('\t') for l in open(OUT + '/idmap.tsv').read().splitlines())}
        L = [l.split('\t') for l in open(OUT + '/reftable.tsv').read().split('\n') if l]
        tab = {(r[0], r[1]): dict(zip(L[0], r)) for r in L[1:]}
        row = lambda c, n: tab[(c, ids[(c, 'SN%d' % n)])]
        want = {('isl2', 1): '', ('isl2', 2): 'same signal and scoring as a kept recording', ('isl2', 3): 'one signal, two scorings',
                ('isl2', 4): 'one signal, two scorings', ('isl2', 5): 'no signal file', ('isl2', 6): 'event list empty',
                ('isl2', 7): 'stop: channel with another unit', ('isl2', 8): 'under 2 h of valid oximetry', ('isl2', 9): 'event list empty',
                ('isl2', 10): '', ('isl1', 1): 'in the second release', ('isl1', 2): 'in the second release', ('isl1', 3): '', ('isl1', 4): '', ('isl1', 5): 'in the second release',
                ('isl2', 11): 'stop: clock of profile and signal differ', ('isl2', 12): '', ('isl2', 13): 'stop: clock of profile and signal differ',
                ('isl1', 6): 'in the second release', ('isl1', 7): ''}
        for (c, n), d in sorted(want.items()):
            ck(row(c, n)['drop'] == d, 'writer drop of %s number %d (got: %s)' % (c, n, row(c, n)['drop']))
        a = row('isl2', 1)
        ck(a['ref_primary'] == '0.960' and a['ref_secondary'] == '0.960' and a['n_all'] == '2' and a['sleep_h'] == '2.0833' and a['diff_s'] == '10.0', 'writer row figures')
        ck(all(row(c, n)['ref_primary'] == '' for (c, n), d in want.items() if d) and row('isl1', 3)['ref_primary'] == '0.960', 'no index in a dropped row')
        sigs = sorted(os.listdir(OUT + '/sig'))
        ck(sigs == sorted('%s-%s.npz' % (c, ids[(c, 'SN%d' % n)]) for (c, n), d in want.items() if not d), 'series files of the used rows only')
        z = np.load(OUT + '/sig/isl2-%s.npz' % ids[('isl2', 'SN1')])
        ck(len(z['spo2']) == 7500 and z['spo2'][0] == 90 + (10 % 7) and len(z['pulse']) == 7500, 'saved series')
        g = sorted(l.split('\t')[0] for l in open(OUT + '/guard-isl1.tsv').read().splitlines())
        ck(g == sorted(ids[('isl1', 'SN%d' % n)] for n in range(1, 8)), 'guard file holds every first-release recording with an index, by hashed id')
        leak = [f for f in os.listdir(OUT) if f != 'idmap.tsv' and os.path.isfile(OUT + '/' + f) and b'SN' in open(OUT + '/' + f, 'rb').read()]
        ck(leak == [] and not any('SN' in f for f in os.listdir(OUT) + os.listdir(OUT + '/sig')), 'no record name in a written file but the id map (found in: %s)' % leak)
        ck(sum(1 for l in open(OUT + '/idmap.tsv') if '\tSN' in l) == 20, 'the id map holds the 20 names')
        ck('isl2 signal files with no fingerprint 0' in p.stdout and 'isl1 signal files with no fingerprint 0' in p.stdout, 'count of signal files with no fingerprint is printed')
        ck('fingerprint in the second release 5 | event lists compared 4 differ 1' in p.stdout, 'pooled comparison of the releases')
        ck("('isl2 same scoring', 1), ('isl2 two scorings', 1)" in p.stdout, 'pooled count of signals held twice')
        ck('SN' not in p.stdout, 'no record name in the output')
finally:
    shutil.rmtree(T, ignore_errors=True)
if BAD:
    print('isl_kat: %d of %d checks FAILED' % (len(BAD), N[0]))
    sys.exit(1)
print('isl_kat: all %d checks passed' % N[0])
