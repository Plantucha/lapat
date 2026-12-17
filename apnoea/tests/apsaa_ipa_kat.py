# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# apsaa_ipa_kat.py -- known-answer test of apsaa.py, ipa.py, reftable_apsaa.py and reftable_ipa.py on synthetic files only.
# The files are built here by writers that share no code with the readers. Every expected figure comes from the planted
# counts by plain arithmetic. Usage: python3 -I -B apsaa_ipa_kat.py <loader dir>
import os, sys, math, shutil, struct, zipfile, tempfile, subprocess
sys.path.insert(0, sys.argv[1])
import numpy as np
import apsaa, ipa, ahiref, oxiread

N = [0]; BAD = []


def ck(cond, name):
    N[0] += 1
    if not cond:
        BAD.append(name)
        print('FAIL', name)


def stops(fn, part):
    try:
        fn()
    except ahiref.Stop as e:
        return part in str(e)
    except Exception:
        return False
    return False


# ---------------------------------------------------------------------------------------------------------------- APSAA
def sig(n_sec, default, special=None, tail=()):
    """Text of a 3 per second file: `default` is the triple of a second, `special` maps a second to another triple."""
    special = special or {}
    out = ['Signal']
    for k in range(n_sec):
        out += [str(v) for v in special.get(k, default)]
    out += [str(v) for v in tail]
    return '\n'.join(out) + '\n'


def hms(s):
    return '%02d:%02d:%02d' % (s // 3600, s // 60 % 60, s % 60)


def ann(rows, header='Event_Name,Start_Time,Duration'):
    return header + '\n' + ''.join('%s,%s,%s\n' % (a, hms(b) if isinstance(b, int) else b, c) for a, b, c in rows)


H3 = 10800
sp1 = {k: (0, 0, 0) for k in range(1000, 1600)}
sp1.update({2000: (95, 0, 95), 2001: (0, 0, 95), 2002: (101, 101, 99), 2003: (50, 50, 49), 2004: (49, 49, 50), 2005: (0, 97, 97)})
pu1 = {k: (0, 0, 0) for k in range(100)}
pu1.update({500: (251, 251, 20), 501: (20, 20, 19)})
ev1 = [('Snore', 18, 28.6), ('Obstructive Apnea', 600, 15), ('Desaturation', 620, 30), ('Central Apnea', 1200, 12), ('No Effort', 1200, 12),
       ('Mixed Apnea', 2001, 9.5), ('Hypopnea', 2000, 22), ('Hypopnea', 7200, 8), ('Hypopnea', 10799, 10)]
good_s = sig(H3, (95, 95, 96)); good_p = sig(H3, (60, 61, 60))
two = [('Hypopnea', 100, 20), ('Obstructive Apnea', 5000, 20)]
A = {  # folder -> (annotation text or None, oximetry text or None, pulse text or None)
    'A01': (ann(ev1), sig(H3, (95, 95, 96), sp1, tail=(80, 80)), sig(H3, (60, 61, 60), pu1)),
    'A02': (ann([('Snore', 50, 3), ('Desaturation', 900, 31.5)]), good_s, good_p),
    'B01': (ann([]), good_s, good_p),
    'B02': (ann([('Obstructive Hypopnea', 100, 20)]), good_s, good_p),
    'B03': (ann(two), sig(5400, (95, 95, 96)), sig(5400, (60, 61, 60))),
    'C01': (ann([('Hypopnea', H3, 20)]), good_s, good_p),
    'C02': (ann(two, header='Event,Start,Duration'), good_s, good_p),
    'C03': ('Event_Name,Start_Time,Duration\nHypopnea,00:10:00,20,x\n', good_s, good_p),
    'C04': (ann(two), good_s.replace('\n95\n', '\nabc\n', 1), good_p),
    'D01': (ann(two), good_s, None),
    'D02': (ann([('Hypopnea', '00:61:00', 20)]), good_s, good_p),
    'D03': (ann([('Hypopnea', '0:10:00', 20)]), good_s, good_p),
    'D04': (ann(two), sig(H3, (95, 95, 96), {k: (0, 0, 0) for k in range(3000, 3000 + 4320)}), good_p),
    'D05': (ann(two + [('Snore', 11400, 5)]), good_s, good_p),
    'D06': (ann(two + [('Snore', 30, 'abc')]), good_s, good_p),
    'D07': (ann(two), good_s, good_p.replace('\n60\n', '\nnan\n', 1)),
}
EXP_A = {'A01': ('', 6, 4, 10197, 10699), 'A02': ('', 0, 0, H3, H3), 'D05': ('', 2, 2, H3, H3),
         'B01': 'event list empty', 'B02': 'stop: event name not in the rules', 'B03': 'under 2 h of valid oximetry',
         'C01': 'stop: event outside the recording', 'C02': 'stop: annotation header not as expected',
         'C03': 'stop: annotation row without three cells', 'C04': 'stop: signal file with a line that is not a number',
         'D01': 'a file of the recording is absent', 'D02': 'stop: annotation row not as expected', 'D03': 'stop: annotation row not as expected',
         'D04': 'under 2 h of valid oximetry', 'D06': 'stop: annotation row not as expected',
         'D07': 'stop: signal file with a line that is not a number'}
RATES = 'Abdomen_EG,Flow_EG,Pulse_EG,Snore_EG,SpO2_EG,Thermistor_EG,Thorax_EG\n50,50,3,10,3,10,50\n'


def archive(path, rates):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('SET/README.txt', 'synthetic\n')
        if rates is not None:
            z.writestr('SET/Polygraph_Sampling_Rates.csv', rates)
        for k, (a, s, p) in A.items():
            z.writestr('SET/%s/%s.wav' % (k, k), b'RIFF')
            z.writestr('SET/%s/%s_Flow_EG.csv' % (k, k), 'Signal\n1\n')
            if a is not None:
                z.writestr('SET/%s/%s_Annotations.csv' % (k, k), a)
            if s is not None:
                z.writestr('SET/%s/%s_SpO2_EG.csv' % (k, k), s)
            if p is not None:
                z.writestr('SET/%s/%s_Pulse_EG.csv' % (k, k), p)


def table(path):
    ln = open(path).read().splitlines()
    cols = ln[0].split('\t')
    return [dict(zip(cols, x.split('\t'))) for x in ln[1:]]


def run(script, out, env):
    p = subprocess.run([sys.executable, '-I', '-B', os.path.join(sys.argv[1], script), sys.argv[1], out], env=dict(os.environ, **env),
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
    return p.returncode, p.stdout


# -------------------------------------------------------------------------------------------------------------- PSG-IPA
def edf(path, n_sec, sao2, unit='%'):
    """Two channels, records of 1 s: `Resp chest` of 32 per second and `SaO2` of 4 per second (digital = 10 x value).
    sao2(k) is the value of second k; its 4 samples are three of the value and one a unit higher."""
    sg = [('Resp chest', '', 32, -100, 100, -2048, 2047), ('SaO2', unit, 4, 0, 100, 0, 1000)]
    f = lambda v, w: str(v).ljust(w).encode('ascii')
    h = f('0', 8) + f('X', 80) + f('Startdate', 80) + f('01.01.01', 8) + f('22.00.00', 8) + f(256 * (len(sg) + 1), 8) + f('', 44) + f(n_sec, 8) + f(1, 8) + f(len(sg), 4)
    for i, w in ((0, 16), (None, 80), (1, 8), (3, 8), (4, 8), (5, 8), (6, 8), (None, 80), (2, 8), (None, 32)):
        for s in sg:
            h += f('' if i is None else s[i], w)
    with open(path, 'wb') as o:
        o.write(h)
        for k in range(n_sec):
            v = int(sao2(k)) * 10
            o.write(struct.pack('<32h', *([k % 50] * 32)) + struct.pack('<4h', v, v, v, v + 10 if v else 0))


NAMES = ('Hypopnea', 'Obstructive apnea', 'Central apnea', 'Mixed apnea', 'Central hypopnea')
SLEEP = ('Sleep stage N1', 'Sleep stage N2', 'Sleep stage N3', 'Sleep stage R')


def scoring_text(stages, events, extra=(), header='Date, Time, Recording onset, Duration, Annotation, Linked channel', stage_len=30, first=0, skip=None):
    """stages: one name per epoch. events: onsets of breathing events (their names go round the five counted names).
    extra: (onset, name) rows put in as they are."""
    rows = []
    for i, s in enumerate(stages):
        if skip is not None and i == skip:
            continue
        rows.append((first + 30.0 * i, '%g' % stage_len, s, ''))
    for i, t in enumerate(events):
        rows.append((float(t), '12.5', NAMES[i % 5], 'Resp nasal'))
    for t, nm in extra:
        rows.append((float(t), '3', nm, 'EEG C4-M1'))
    rows.sort(key=lambda r: r[0])
    return header + '\n' + ''.join('01.01.01, 22.00.00, %g, %s, %s, %s\n' % r for r in rows)


def night(n_ep, a, b):
    return ['Sleep stage W'] * a + [SLEEP[i % 4] for i in range(b - a)] + ['Sleep stage W'] * (n_ep - b)


OTHER = [(1900, 'RERA'), (1950.5, 'EEG arousal'), (2000, 'Limb movement'), (62.61, 'Lights off'), (10000, 'Lights on')]
S1 = night(360, 60, 300); S2 = night(300, 30, 270); S5 = night(360, 60, 240)
IPA = {  # (recording, kind, scorer) -> text
    ('SN1', 'manual', 1): scoring_text(S1, [1800 + 60 * i for i in range(10)] + [1799.99, 9000.0], OTHER),
    ('SN1', 'manual', 2): scoring_text(S1, [1800.75 + 120 * i for i in range(40)], OTHER),
    ('SN1', 'manual', 3): scoring_text(S1, [1800 + 100 * i for i in range(62)]),
    ('SN1', 'semiauto', 1): scoring_text(S1, [1800 + 60 * i for i in range(12)]),
    ('SN1', 'semiauto', 2): scoring_text(S1, [1830 + 60 * i for i in range(9)]),
    ('SN2', 'semiauto', 1): scoring_text(S2, [900 + 100 * i for i in range(9)]),
    ('SN2', 'semiauto', 2): scoring_text(S2, [900 + 100 * i for i in range(10)]),
    ('SN2', 'semiauto', 3): scoring_text(S2, [900 + 100 * i for i in range(30)]),
    ('SN2', 'semiauto', 4): scoring_text(S2, [900 + 100 * i for i in range(60)]),
    ('SN2', 'manual', 1): scoring_text(S2, [900 + 60 * i for i in range(16)]),
    ('SN2', 'manual', 2): scoring_text(S2, [900 + 60 * i for i in range(17)]),
    ('SN2', 'manual', 3): scoring_text(S2, [900 + 60 * i for i in range(18)] + [8500]),
    ('SN2', 'manual', 4): scoring_text(S2, [900], [(1000, 'Apnea')]),
    ('SN2', 'manual', 5): scoring_text(S2, [900], stage_len=20),
    ('SN2', 'manual', 6): scoring_text(S2, [900, 9000]),
    ('SN2', 'manual', 7): scoring_text(S2, [900]).replace(', Hypopnea, Resp nasal', ', Hypopnea'),
    ('SN2', 'manual', 8): scoring_text(S2[:-1] + ['Sleep stage N4'], [900]),
    ('SN2', 'manual', 9): scoring_text(S2, [900], header='Date, Time, Onset, Duration, Annotation, Linked channel'),
    ('SN2', 'manual', 10): scoring_text(S2, [900], first=30),
    ('SN2', 'manual', 11): scoring_text(S2, [900], skip=100),
    ('SN2', 'manual', 12): scoring_text(S2, [900]).replace(', 900, 12.5,', ', x, 12.5,'),
    ('SN3', 'manual', 1): scoring_text(S1, [1800]),
    ('SN3', 'manual', 2): scoring_text(S1, [1800, 1900]),
    ('SN4', 'manual', 1): scoring_text(S1, [1800]),
    ('SN5', 'manual', 1): scoring_text(S5, []),
    ('SN5', 'manual', 2): scoring_text(S5, [2000, 3000, 10000]),
}
STOP_I = {4: 'stop: event name not in the rules', 5: 'stop: stage row not on the 30 s grid', 6: 'stop: event outside the staged time',
          7: 'stop: annotation row without six cells', 8: 'stop: stage name not in the rules', 9: 'stop: annotation header not as expected',
          10: 'stop: stage row not on the 30 s grid', 11: 'stop: stage row not on the 30 s grid', 12: 'stop: annotation row not as expected'}


def spread(per):
    """Own arithmetic of rule 7 for a list of lists of indices."""
    band = lambda v: 0 if v < 5 else 1 if v < 15 else 2 if v < 30 else 3
    med = lambda v: sorted(v)[len(v) // 2] if len(v) % 2 else (sorted(v)[len(v) // 2 - 1] + sorted(v)[len(v) // 2]) / 2.0
    rng = [max(v) - min(v) for v in per]
    rel = [(max(v) - min(v)) / med(v) for v in per if med(v) > 0]
    var = []
    for v in per:
        m = sum(v) / len(v)
        var.append(sum((q - m) ** 2 for q in v) / (len(v) - 1))
    pairs = same = 0
    for v in per:
        for i in range(len(v)):
            for j in range(i + 1, len(v)):
                pairs += 1; same += band(v[i]) == band(v[j])
    out = {'recordings': str(len(per)), 'range, median': '%.3f' % med(rng), 'range, highest': '%.3f' % max(rng),
           'range as a share of the median index, recordings': str(len(rel)),
           'standard deviation, root mean square': '%.3f' % math.sqrt(sum(var) / len(var)),
           'recordings with more than one band': str(sum(1 for v in per if len(set(band(q) for q in v)) > 1)),
           'scorer pairs': str(pairs), 'scorer pairs with the same band': str(same), 'share of scorer pairs with the same band': '%.4f' % (same / pairs),
           'scorings per recording, lowest': str(min(len(v) for v in per)), 'scorings per recording, highest': str(max(len(v) for v in per))}
    if rel:
        out['range as a share of the median index, median'] = '%.3f' % med(rel)
        out['range as a share of the median index, highest'] = '%.3f' % max(rel)
    return out


T = tempfile.mkdtemp(prefix='apsaa-ipa-kat-')
try:
    # ---- APSAA: the functions -------------------------------------------------------------------------------------------
    ck(apsaa.rates(RATES) is True, 'rate table read')
    ck(stops(lambda: apsaa.rates(RATES.replace('50,50,3,10,3', '50,50,3,10,4')), 'spo2'), 'oximetry rate 4 stops')
    ck(stops(lambda: apsaa.rates(RATES.replace('50,50,3,10,3', '50,50,1,10,3')), 'pulse'), 'pulse rate 1 stops')
    ck(stops(lambda: apsaa.rates(RATES.replace('Pulse_EG', 'Pulse')), 'pulse'), 'pulse name absent stops')
    ck(stops(lambda: apsaa.rates(RATES + '1,1,3,1,3,1,1\n'), 'rate table'), 'rate table of three lines stops')
    x = apsaa.series(A['A01'][1], 'spo2')
    ck(len(x) == H3, 'values after the last whole second are dropped')
    ck(x[999] == 95 and np.isnan(x[1000]) and np.isnan(x[1599]) and x[1600] == 95, 'dropout seconds are missing')
    ck(x[2000] == 95 and np.isnan(x[2001]) and x[2005] == 97, 'the median is taken before the range rule')
    ck(np.isnan(x[2002]) and x[2003] == 50 and np.isnan(x[2004]), 'range 50 to 100, ends in')
    y = apsaa.series(A['A01'][2], 'pulse')
    ck(np.isnan(y[0]) and np.isnan(y[99]) and y[100] == 60 and np.isnan(y[500]) and y[501] == 20, 'pulse range 20 to 250')
    ck(stops(lambda: apsaa.series('Value\n95\n95\n95\n', 'spo2'), 'first line'), 'signal file without its first line stops')
    e = apsaa.events(A['A01'][0])
    ck([q[0] for q in e] == [600.0, 1200.0, 2001.0, 2000.0, 7200.0, 10799.0], 'counted events and their offsets')
    ck([q[1] for q in e][:3] == ['Obstructive Apnea', 'Central Apnea', 'Mixed Apnea'], 'event names kept')
    try:
        apsaa.events(A['B01'][0]); ck(False, 'empty list raises Empty')
    except apsaa.Empty:
        ck(True, 'empty list raises Empty')
    ck(apsaa.events(A['A02'][0]) == [], 'rows with no counted name: an empty list, not Empty')
    r, s = apsaa.load(*A['A01'])
    ck((r['n_all'], r['n_valid'], r['n_sleep'], r['n_short']) == (6, 4, 0, 2), 'A01 counts')
    ck(abs(r['valid_h'] - 10197 / 3600.0) < 1e-9 and r['sleep_h'] == 0 and abs(r['rec_h'] - 3.0) < 1e-9, 'A01 hours')
    ck(stops(lambda: apsaa.load(*A['C01']), 'outside'), 'event at the end of the series stops')
    ck(apsaa.load(*A['D05'])[0]['n_all'] == 2, 'a row that is not counted may lie after the end')

    # ---- APSAA: the writer ----------------------------------------------------------------------------------------------
    KR = T + '/root'; os.makedirs(KR)
    Z = T + '/apsaa.zip'; archive(Z, RATES)
    OA = T + '/out-apsaa'; os.makedirs(OA)
    rc, out = run('reftable_apsaa.py', OA, {'APNOEA_ROOT': KR, 'APNOEA_APSAA': Z})
    ck(rc == 0 and 'TABLE WRITTEN 16' in out, 'apsaa writer ran')
    if rc != 0:
        print(out[-800:])
    ck(not any(k in out for k in A), 'apsaa writer prints no recording name')
    ck('entered 16 used 3 secondary present 3' in out, 'apsaa pooled line')
    ck('counted events of the used recordings 8 shorter than 10 s 2' in out, 'apsaa short-event line')
    tb = table(OA + '/reftable.tsv'); raw = open(OA + '/reftable.tsv').read()
    ck(not any(k in raw for k in A), 'apsaa table holds no recording name')
    im = dict((x.split('\t')[1], x.split('\t')[2]) for x in open(OA + '/idmap.tsv').read().splitlines())
    ck(oct(os.stat(OA + '/idmap.tsv').st_mode & 0o777) == '0o600' and oct(os.stat(KR + '/.idkey').st_mode & 0o777) == '0o600', 'apsaa id map and key are private')
    ck(len(tb) == 16 and len(set(x['hid'] for x in tb)) == 16 and set(im) == set(A), 'apsaa one row per recording')
    by = {x['hid']: x for x in tb}
    for k, exp in sorted(EXP_A.items()):
        row = by[im[k]]
        if isinstance(exp, str):
            ck(row['drop'] == exp and row['ref_secondary'] == '' and row['ref_primary'] == '', 'apsaa drop ' + k)
            ck(not os.path.exists('%s/sig/apsaa-%s.npz' % (OA, im[k])), 'apsaa no series of a dropped recording ' + k)
        else:
            _, na, nv, vs, ps = exp
            ck(row['drop'] == '' and row['ref_primary'] == '' and row['n_sleep'] == '' and row['sleep_h'] == '', 'apsaa no primary ' + k)
            ck((row['n_all'], row['n_valid']) == (str(na), str(nv)), 'apsaa counts ' + k)
            ck(row['ref_secondary'] == '%.3f' % (nv / (vs / 3600.0)), 'apsaa secondary index ' + k)
            ck(row['valid_h'] == '%.4f' % (vs / 3600.0) and row['pulse_h'] == '%.4f' % (ps / 3600.0) and row['rec_h'] == '3.0000', 'apsaa hours ' + k)
            z = np.load('%s/sig/apsaa-%s.npz' % (OA, im[k]))
            ck(len(z['spo2']) == H3 and len(z['pulse']) == H3 and int(np.isfinite(z['spo2']).sum()) == vs, 'apsaa series ' + k)
    ck(by[im['A01']]['ref_secondary'] == '1.412', 'apsaa A01 index as a number')
    Z2 = T + '/apsaa-rate.zip'; archive(Z2, RATES.replace('50,50,3,10,3', '50,50,3,10,4'))
    OB = T + '/out-apsaa-2'; os.makedirs(OB)
    rc, out = run('reftable_apsaa.py', OB, {'APNOEA_ROOT': KR, 'APNOEA_APSAA': Z2})
    ck(rc != 0 and not os.path.exists(OB + '/reftable.tsv'), 'apsaa another rate in the table: no table')
    Z3 = T + '/apsaa-norate.zip'; archive(Z3, None)
    rc, out = run('reftable_apsaa.py', OB, {'APNOEA_ROOT': KR, 'APNOEA_APSAA': Z3})
    ck(rc != 0 and not os.path.exists(OB + '/reftable.tsv'), 'apsaa no rate table: no table')

    # ---- PSG-IPA: the functions -----------------------------------------------------------------------------------------
    w = ipa.scoring(IPA[('SN1', 'manual', 1)])
    ck(len(w['cls']) == 360 and w['cls'][59] == 'W' and w['cls'][60] == 'S' and w['cls'][299] == 'S' and w['cls'][300] == 'W', 'ipa stage classes')
    ck(len(w['ev']) == 12 and 1799.99 in w['ev'], 'ipa counted events; the other names are skipped')
    ck(list(ipa.fit(np.arange(5.0), 3)) == [0.0, 1.0, 2.0], 'ipa series cut')
    q = ipa.fit(np.arange(3.0), 5)
    ck(list(q[:3]) == [0.0, 1.0, 2.0] and np.isnan(q[3]) and np.isnan(q[4]), 'ipa series filled with missing values')
    for sc, why in sorted(STOP_I.items()):
        ck(stops(lambda: ipa.scoring(IPA[('SN2', 'manual', sc)]), why[6:]), 'ipa scoring stops: ' + why[6:] + ' (%d)' % sc)
    ck(stops(lambda: ipa.scoring('Date, Time, Recording onset, Duration, Annotation, Linked channel\n01.01.01, 22.00.00, 5, 12, Hypopnea, x\n'), 'no stage row'), 'ipa no stage row stops')
    ck(ipa.scoring(IPA[('SN5', 'manual', 1)])['ev'] == [], 'ipa a scoring with no event is a valid zero')

    # ---- PSG-IPA: the writer --------------------------------------------------------------------------------------------
    SRC = T + '/Resp_events'
    for d in ('PSG', 'Annotations/manual', 'Annotations/semiauto', 'Annotations/auto'):
        os.makedirs(SRC + '/' + d)
    edf(SRC + '/PSG/SN1_Respiration.edf', 10800, lambda k: 0 if 3000 <= k < 3600 else 94)
    edf(SRC + '/PSG/SN2_Respiration.edf', 8000, lambda k: 93)
    edf(SRC + '/PSG/SN3_Respiration.edf', 10800, lambda k: 94, unit='V')
    edf(SRC + '/PSG/SN5_Respiration.edf', 10800, lambda k: 96)
    for (rid, kind, sc), text in IPA.items():
        open('%s/Annotations/%s/%s_Respiration_%s_scorer%d.txt' % (SRC, kind, rid, kind, sc), 'w').write(text)
    open(SRC + '/Annotations/auto/SN1_Respiration_auto.txt', 'w').write(scoring_text(S1, [1800], [(1000, 'Apnea')]))
    open(SRC + '/Annotations/manual/notes.txt', 'w').write('not a scoring\n')
    OI = T + '/out-ipa'; os.makedirs(OI)
    rc, out = run('reftable_ipa.py', OI, {'APNOEA_ROOT': KR, 'APNOEA_IPA': SRC})
    ck(rc == 0 and 'TABLE WRITTEN 26' in out, 'ipa writer ran')
    if rc != 0:
        print(out[-800:])
    ck('SN' not in out, 'ipa writer prints no recording name')
    tb = table(OI + '/reftable.tsv')
    ck('SN' not in open(OI + '/reftable.tsv').read() and 'SN' not in open(OI + '/measures.tsv').read(), 'ipa table and measures hold no recording name')
    im = dict((x.split('\t')[1], x.split('\t')[2]) for x in open(OI + '/idmap.tsv').read().splitlines())
    ck(oct(os.stat(OI + '/idmap.tsv').st_mode & 0o777) == '0o600' and set(im) == {'SN1', 'SN2', 'SN3', 'SN4', 'SN5'}, 'ipa id map')
    ck(len(tb) == 26 and all(x['corpus'] == 'ipa' and x['pulse_h'] in ('', '0.0000') for x in tb), 'ipa one row per scoring, no pulse')
    g = {(k, x['kind'], int(x['scorer'])): x for k in im for x in tb if x['hid'] == im[k]}
    ck(len(g) == 26 and set(g) == set(IPA), 'ipa rows are the scorings of the two human kinds')
    V1 = 10200 / 3600.0; V2 = 8000 / 3600.0
    exp = {('SN1', 'manual', 1): (12, 10, 12, 2.0, V1), ('SN1', 'manual', 2): (40, 40, 35, 2.0, V1), ('SN1', 'manual', 3): (62, 62, 56, 2.0, V1),
           ('SN1', 'semiauto', 1): (12, 12, 12, 2.0, V1), ('SN1', 'semiauto', 2): (9, 9, 9, 2.0, V1),
           ('SN2', 'semiauto', 1): (9, 9, 9, 2.0, V2), ('SN2', 'semiauto', 2): (10, 10, 10, 2.0, V2), ('SN2', 'semiauto', 3): (30, 30, 30, 2.0, V2),
           ('SN2', 'semiauto', 4): (60, 60, 60, 2.0, V2),
           ('SN2', 'manual', 1): (16, 16, 16, 2.0, V2), ('SN2', 'manual', 2): (17, 17, 17, 2.0, V2), ('SN2', 'manual', 3): (19, 18, 18, 2.0, V2),
           ('SN5', 'manual', 1): (0, 0, 0, 1.5, 3.0), ('SN5', 'manual', 2): (3, 2, 3, 1.5, 3.0)}
    P = {}; Sx = {}
    for k, (na, ns, nv, sh, vh) in sorted(exp.items()):
        row = g[k]
        ck(row['drop'] == '' and (row['n_all'], row['n_sleep'], row['n_valid']) == (str(na), str(ns), str(nv)), 'ipa counts %s %s %d' % k)
        ck(row['sleep_h'] == '%.4f' % sh and row['valid_h'] == '%.4f' % vh, 'ipa hours %s %s %d' % k)
        ck(row['ref_primary'] == ('%.3f' % (ns / sh) if sh >= 2 else ''), 'ipa primary index %s %s %d' % k)
        ck(row['ref_secondary'] == '%.3f' % (nv / vh), 'ipa secondary index %s %s %d' % k)
        if sh >= 2:
            P.setdefault(k[1], {}).setdefault(k[0], []).append(ns / sh)
        Sx.setdefault(k[1], {}).setdefault(k[0], []).append(nv / vh)
    ck(g[('SN1', 'manual', 1)]['ref_primary'] == '5.000' and g[('SN1', 'manual', 3)]['ref_primary'] == '31.000', 'ipa two indices as numbers')
    for sc, why in sorted(STOP_I.items()):
        row = g[('SN2', 'manual', sc)]
        ck(row['drop'] == why and row['ref_primary'] == '' and row['ref_secondary'] == '', 'ipa drop of scoring %d' % sc)
    ck(all(g[('SN3', 'manual', s)]['drop'] == 'stop: channel with another unit' for s in (1, 2)), 'ipa another unit drops every scoring of the recording')
    ck(g[('SN4', 'manual', 1)]['drop'] == 'no signal file', 'ipa no signal file')
    ck(sorted(os.listdir(OI + '/sig')) == sorted('ipa-%s.npz' % im[k] for k in ('SN1', 'SN2', 'SN5')), 'ipa one series per readable recording')
    z = np.load('%s/sig/ipa-%s.npz' % (OI, im['SN1']))
    ck(len(z['spo2']) == 10800 and int(np.isfinite(z['spo2']).sum()) == 10200 and z['spo2'][0] == 94 and len(z['pulse']) == 0, 'ipa series of the signal file')
    ms = {}
    for x in open(OI + '/measures.tsv').read().splitlines()[1:]:
        a, b, c, d = x.split('\t')
        ms.setdefault((a, b), {})[c] = d
    for kind, ref, src in (('manual', 'primary', P), ('manual', 'secondary', Sx), ('semiauto', 'primary', P), ('semiauto', 'secondary', Sx)):
        want = spread(list(src[kind].values()))
        ck(ms.get((kind, ref)) == want, 'ipa measures %s %s' % (kind, ref))
        if ms.get((kind, ref)) != want:
            print('  got ', sorted((ms.get((kind, ref)) or {}).items())); print('  want', sorted(want.items()))
    m = ms[('manual', 'primary')]
    ck(m['recordings'] == '2' and m['range, median'] == '13.500' and m['range, highest'] == '26.000' and m['recordings with more than one band'] == '1'
       and m['scorer pairs'] == '6' and m['share of scorer pairs with the same band'] == '0.5000', 'ipa manual primary measures as numbers')
    ck(m['standard deviation, root mean square'] == '%.3f' % math.sqrt((511.0 / 3 + 0.25) / 2), 'ipa root mean square of the standard deviations')
    ck(ms[('manual', 'secondary')]['recordings'] == '3' and ms[('semiauto', 'primary')]['range, highest'] == '25.500', 'ipa kinds and references kept apart')
    m = ms[('semiauto', 'primary')]
    ck(m['recordings with more than one band'] == '2' and m['scorer pairs'] == '7' and m['scorer pairs with the same band'] == '0',
       'ipa bands: an index of 5, 15 or 30 is in the higher band')
finally:
    shutil.rmtree(T, ignore_errors=True)
if BAD:
    print('apsaa_ipa_kat: %d of %d checks FAILED' % (len(BAD), N[0]))
    sys.exit(1)
print('apsaa_ipa_kat: all %d checks passed' % N[0])
