# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# psga_clean_kat.py -- known-answer test of psga_clean.py on synthetic files only.
# Usage: python3 -I -B psga_clean_kat.py <loader dir>   (the folder with ahiref.py and psga_clean.py)
import os, sys, hmac, hashlib, subprocess, tempfile, shutil
L = os.path.abspath(sys.argv[1])
sys.path.insert(0, L)
import numpy as np
import ahiref

T = tempfile.mkdtemp(prefix='psgaclean-kat-')
ROOT, A, FIRST, OUT = T + '/root', T + '/psga', T + '/first', T + '/out'
os.makedirs(ROOT); os.makedirs(A + '/APNEA_RML_clean'); os.makedirs(A + '/first_rml'); os.makedirs(FIRST + '/sig')
KEY = b'k' * 32
open(ROOT + '/.idkey', 'wb').write(KEY)
hid = lambda rid: hmac.new(KEY, ('psga:' + rid).encode(), hashlib.sha256).hexdigest()[:12]
checks = 0


def ok(c, what):
    global checks
    checks += 1
    if not c:
        print('FAIL:', what); shutil.rmtree(T); sys.exit(1)


def rml(dur, stages, events):
    st = ''.join('<Stage Type="%s" Start="%d"/>' % (ty, s) for s, ty in stages)
    ev = ''.join('<Event Family="Respiratory" Type="%s" Start="%s" Duration="12"/>' % (ty, s) for s, ty in events)
    ev += '<Event Family="Neuro" Type="Arousal" Start="5" Duration="4"/><Event Family="Respiratory" Type="RERA" Start="7" Duration="11"/>'
    return ('<PatientStudy><Acquisition><Sessions><Session><Duration>%d</Duration></Session></Sessions></Acquisition>'
            '<ScoringData><StagingData><UserStaging><NeuroAdultAASMStaging>%s</NeuroAdultAASMStaging></UserStaging></StagingData>'
            '<Events>%s</Events></ScoringData></PatientStudy>' % (dur, st, ev))


FC = ['corpus', 'hid', 'n_all', 'n_sleep', 'n_valid', 'sleep_h', 'scored_h', 'rec_h', 'valid_h', 'pulse_h', 'files', 'gaps', 'diff_s',
      'ref_primary', 'ref_secondary', 'drop']
frows = []
SL = [(0, 'NonREM2')]
ev = lambda n, step=100, off=50, ty='Hypopnea': [(off + step * i, ty) for i in range(n)]


def rec(rid, first_ev, clean_ev, dur=14400, st_first=SL, st_clean=None, valid_sec=None, clean_dur=None, in_first=True,
        first_drop='', series=True, broken=False):
    """Writes the first file, the first-table row made with the loader itself, the stored series and the cleaned file."""
    valid = np.ones(dur, bool)
    if valid_sec is not None:
        valid[valid_sec:] = False
    fp = '%s/first_rml/%s.rml' % (A, rid)
    open(fp, 'w').write(rml(dur, st_first, first_ev))
    if in_first:
        r = ahiref.psga(fp, valid=valid)
        row = dict.fromkeys(FC, ''); row.update(corpus='psga', hid=hid(rid), n_all=r['n_all'], n_sleep=r['n_sleep'], n_valid=r['n_valid'],
                                                sleep_h='%.4f' % r['sleep_h'], scored_h='%.4f' % r['scored_h'], rec_h='%.4f' % r['rec_h'],
                                                valid_h='%.4f' % r['valid_h'], drop=first_drop)
        if not first_drop:
            row['ref_primary'] = '%.3f' % (r['n_sleep'] / r['sleep_h']) if r['sleep_h'] >= 2 else ''
            row['ref_secondary'] = '%.3f' % (r['n_valid'] / r['valid_h'])
        frows.append(row)
        if series and not first_drop:
            np.savez_compressed('%s/sig/psga-%s.npz' % (FIRST, hid(rid)), spo2=np.where(valid, 95.0, np.nan).astype(np.float32),
                                pulse=np.zeros(0, np.float32))
    text = '<PatientStudy><Acquisition>' if broken else rml(clean_dur or dur, st_clean or st_first, clean_ev)
    open('%s/APNEA_RML_clean/%s.rml' % (A, rid), 'w').write(text)


rec('r01', ev(40), ev(40))                                   # 10.0 -> 10.0
rec('r02', ev(80), ev(56))                                   # 20.0 -> 14.0: band 2 -> 1
rec('r03', ev(20), ev(19))                                   # 5.0 -> 4.75: band 1 -> 0
rec('r04', ev(130), ev(120))                                 # 32.5 -> 30.0: band 3 stays
rec('r05', ev(40), [], broken=True)                          # cleaned file is not readable
rec('r06', ev(40), ev(40), first_drop='under 2 h of valid oximetry')
rec('r07', ev(40), ev(40), in_first=False)
rec('r08', ev(40), ev(40), clean_dur=14000)                  # another session length
HALF = [(0, 'NonREM2'), (7200, 'Wake')]
rec('r09', ev(30, 200) + ev(10, 400, 7250), ev(24, 200) + ev(10, 400, 7250), st_first=HALF, valid_sec=10800)
#   the last wake event starts at 10850 s, after the end of the valid oximetry
#   first: primary 30 / 2 h = 15.0 (band 2), secondary 39 / 3 h = 13.0 (band 1)
#   clean: primary 24 / 2 h = 12.0 (band 1), secondary 33 / 3 h = 11.0 (band 1)
rec('r10', ev(40), ev(40), st_clean=[(0, 'NonREM2'), (5400, 'Wake')])   # clean has 1.5 h of sleep: no primary pair
rec('r11', ev(40), ev(40), series=False)
rec('r12', [], [])                                           # zero events in both
rec('r13', ev(40, ty='ObstructiveApnea'), ev(40, ty='ObstructiveApnea'), valid_sec=7000)   # 1.94 h valid: dropped in the first table
frows[-1]['drop'] = 'under 2 h of valid oximetry'; frows[-1]['ref_primary'] = ''; frows[-1]['ref_secondary'] = ''
rec('r14', ev(40), ev(40))                                   # its stored series is then replaced by another one
v14 = np.full(14400, 95.0, np.float32); v14[:100] = np.nan
np.savez_compressed('%s/sig/psga-%s.npz' % (FIRST, hid('r14')), spo2=v14, pulse=np.zeros(0, np.float32))
rec('r15', ev(40), ev(40, ty='Weird'))                       # the loader stops on an event type that is not in the rules
with open(FIRST + '/reftable.tsv', 'w') as f:
    f.write('\t'.join(FC) + '\n')
    for r in frows:
        f.write('\t'.join(str(r[c]) for c in FC) + '\n')
    f.write('\t'.join(['ucd', hid('r01')] + [''] * 13 + ['x']) + '\n')      # a row of another corpus with the same id is not used

env = dict(os.environ, APNOEA_ROOT=ROOT, APNOEA_PSGA=A)
p = subprocess.run([sys.executable, '-I', '-B', L + '/psga_clean.py', L, FIRST, OUT], env=env, capture_output=True, text=True)
ok(p.returncode == 0, 'run rc ' + p.stderr[-300:])
ok('TABLE WRITTEN 15' in p.stdout, 'end line')
ok('r0' not in p.stdout and 'r1' not in p.stdout, 'no record name in the output')
ln = open(OUT + '/cleantable.tsv').read().splitlines()
c = ln[0].split('\t')
tab = {d['hid']: d for d in (dict(zip(c, x.split('\t'))) for x in ln[1:])}
ok(len(tab) == 15, 'row count')
D = {'r05': 'error: ParseError', 'r06': 'dropped in the first table', 'r07': 'not in the first table', 'r08': 'different time axis',
     'r11': 'no stored series', 'r13': 'dropped in the first table', 'r14': 'stored series does not fit the first table',
     'r15': 'stop: event type not in the rules table'}
for i in range(1, 16):
    rid = 'r%02d' % i
    ok(tab[hid(rid)]['drop'] == D.get(rid, ''), 'drop of ' + rid + ': ' + tab[hid(rid)]['drop'])
E = {'r01': ('10.000', '10.000', '10.000', '10.000'), 'r02': ('20.000', '20.000', '14.000', '14.000'),
     'r03': ('5.000', '5.000', '4.750', '4.750'), 'r04': ('32.500', '32.500', '30.000', '30.000'),
     'r09': ('15.000', '13.000', '12.000', '11.000'), 'r10': ('10.000', '10.000', '', '10.000'), 'r12': ('0.000', '0.000', '0.000', '0.000')}
for rid, e in E.items():
    t = tab[hid(rid)]
    ok((t['first_primary'], t['first_secondary'], t['clean_primary'], t['clean_secondary']) == e, 'indices of ' + rid)
ok(tab[hid('r09')]['n_all'] == '34' and tab[hid('r09')]['n_sleep'] == '24' and tab[hid('r09')]['n_valid'] == '33', 'counts of r09')
ok(tab[hid('r10')]['sleep_h'] == '1.5000', 'sleep of r10')
ok(tab[hid('r08')]['clean_primary'] == '' and tab[hid('r08')]['clean_secondary'] == '', 'no index for a dropped row')
m = {}
for x in open(OUT + '/measures.tsv').read().splitlines()[1:]:
    a, b, v = x.split('\t')
    m[(a, b)] = v
X = {('all', 'entered'): '15', ('all', 'used'): '7', ('all', 'drop: dropped in the first table'): '2',
     ('all', 'drop: stored series does not fit the first table'): '1', ('all', 'drop: stop: event type not in the rules table'): '1',
     ('all', 'drop: error: ParseError'): '1', ('all', 'drop: not in the first table'): '1', ('all', 'drop: different time axis'): '1',
     ('all', 'drop: no stored series'): '1', ('all', 'events_first'): '350', ('all', 'events_clean'): '309',
     ('all', 'events_lost_percent'): '11.71', ('all', 'recordings_with_fewer_events'): '4', ('all', 'recordings_with_more_events'): '0',
     ('all', 'sleep_time_differs'): '1',
     ('primary', 'pairs'): '6', ('primary', 'differ'): '4', ('primary', 'band_changes'): '3', ('primary', 'band_lower'): '3',
     ('primary', 'band_higher'): '0', ('primary', 'median_abs_diff'): '1.375', ('primary', 'max_abs_diff'): '6.000',
     ('primary', 'median_ratio'): '0.9231', ('primary', 'bands_first'): '1/2/2/1', ('primary', 'bands_clean'): '2/3/0/1',
     ('primary', 'median_first'): '12.500', ('primary', 'median_clean'): '11.000',
     ('secondary', 'pairs'): '7', ('secondary', 'differ'): '4', ('secondary', 'band_changes'): '2', ('secondary', 'band_lower'): '2',
     ('secondary', 'band_higher'): '0', ('secondary', 'median_abs_diff'): '0.250', ('secondary', 'max_abs_diff'): '6.000',
     ('secondary', 'median_ratio'): '0.9365', ('secondary', 'bands_first'): '1/4/1/1', ('secondary', 'bands_clean'): '2/4/0/1',
     ('secondary', 'median_first'): '10.000', ('secondary', 'median_clean'): '10.000'}
for k, v in X.items():
    ok(m.get(k) == v, 'measure %s %s: got %s, want %s' % (k[0], k[1], m.get(k), v))
ok(len(m) == len(X), 'no other measure: %d against %d' % (len(m), len(X)))

# a second run where a cleaned file has MORE events and a higher band, with a limit
shutil.rmtree(OUT)
open('%s/APNEA_RML_clean/r01.rml' % A, 'w').write(rml(14400, SL, ev(61)))     # 10.0 -> 15.25: band 1 -> 2
p = subprocess.run([sys.executable, '-I', '-B', L + '/psga_clean.py', L, FIRST, OUT, '2'], env=env, capture_output=True, text=True)
ok(p.returncode == 0 and 'TABLE WRITTEN 2' in p.stdout, 'limited run')
m = {}
for x in open(OUT + '/measures.tsv').read().splitlines()[1:]:
    a, b, v = x.split('\t')
    m[(a, b)] = v
ok(m[('primary', 'pairs')] == '2' and m[('primary', 'band_changes')] == '2', 'limited run: pairs and band changes')
ok(m[('primary', 'band_higher')] == '1' and m[('primary', 'band_lower')] == '1', 'limited run: one higher, one lower')
ok(m[('all', 'recordings_with_more_events')] == '1', 'limited run: a recording with more events')
ok(m[('primary', 'max_abs_diff')] == '6.000' and m[('primary', 'median_abs_diff')] == '5.625', 'limited run: differences')
shutil.rmtree(T)
print('psga_clean known-answer test: %d checks passed' % checks)
