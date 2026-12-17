# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# reftable_isl.py -- the one writer of the iSLEEPS reference table of the apnoea-severity study (note 2, rules 1 and 7 to 10).
# Reads every recording of both releases (isl), applies the duplicate rules, writes one row per recording and the 1 Hz series
# of the used recordings under a hashed id. Prints pooled counts only: no record id, no per-recording figure.
# Usage: python3 -I -B -u reftable_isl.py <loader dir> <out dir> [limit per release]
# Environment: APNOEA_ROOT (folder of the id key), APNOEA_ISL1 and APNOEA_ISL2 (folders of the first and second release).
import os, re, sys, time, hmac, hashlib, collections
sys.path.insert(0, sys.argv[1])
import numpy as np
import ahiref, oxiread, isl

OUT = sys.argv[2]
LIMIT = int(sys.argv[3]) if len(sys.argv) > 3 else None
ROOT = os.environ['APNOEA_ROOT']
REL = (('isl2', os.environ['APNOEA_ISL2']), ('isl1', os.environ['APNOEA_ISL1']))
FLOOR = 2.0
COLS = ['corpus', 'hid', 'n_all', 'n_sleep', 'n_valid', 'sleep_h', 'scored_h', 'rec_h', 'valid_h', 'pulse_h', 'files', 'gaps', 'diff_s',
        'ref_primary', 'ref_secondary', 'drop']

kp = ROOT + '/.idkey'
if not os.path.exists(kp):
    fd = os.open(kp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    os.write(fd, os.urandom(32)); os.close(fd)
KEY = open(kp, 'rb').read()
hid = lambda corpus, rid: hmac.new(KEY, (corpus + ':' + rid).encode(), hashlib.sha256).hexdigest()[:12]
os.makedirs(OUT + '/sig', exist_ok=True)


def listing(root):
    xs = {}; es = {}
    for d, _, fs in os.walk(root):
        for f in fs:
            m = re.match(r'^(SN[0-9]+)\.(xlsx|edf)$', f)
            if not m:
                continue
            tgt = xs if m.group(2) == 'xlsx' else es
            if m.group(1) in tgt:
                print('ONE NAME TWICE IN A RELEASE: stop')
                sys.exit(1)
            tgt[m.group(1)] = os.path.join(d, f)
    return xs, es


def one(corpus, rid, xlsx, edf):
    rec = {'corpus': corpus, 'rid': rid, 'num': int(rid[2:]), 'fp': None, 'key': None, 's': None, 'w': None, 'r': None, 'ok': False}
    row = dict.fromkeys(COLS, '')
    row['corpus'] = corpus; row['hid'] = hid(corpus, rid)
    rec['row'] = row
    if edf is None:
        row['drop'] = 'no signal file'
        return rec
    try:
        rec['fp'] = isl.fingerprint(edf)
        w = isl.workbook(xlsx)
        rec['w'] = w; rec['key'] = isl.key(w)
        s = isl.signal(edf, w['t0'], 30 * len(w['cls']))
        r = isl.index(w, s['valid'])
    except isl.Empty:
        row['drop'] = 'event list empty'
        return rec
    except (ahiref.Stop, oxiread.Stop) as e:
        row['drop'] = 'stop: ' + str(e).split(':')[0][:60]
        return rec
    except Exception as e:
        row['drop'] = 'error: ' + type(e).__name__
        return rec
    rec['r'] = r; rec['ok'] = True          # a scoring with a readable signal
    ph = 0.0 if s['pulse'] is None else float(np.isfinite(s['pulse']).sum()) / 3600.0
    row.update(n_all=r['n_all'], n_sleep=r['n_sleep'], n_valid=r['n_valid'], sleep_h='%.4f' % r['sleep_h'], scored_h='%.4f' % r['scored_h'],
               rec_h='%.4f' % r['rec_h'], valid_h='%.4f' % r['valid_h'], pulse_h='%.4f' % ph, files=s['files'], gaps=s['gaps'], diff_s='%.1f' % s['diff'])
    if r['valid_h'] < FLOOR:
        row['drop'] = 'under 2 h of valid oximetry'
        return rec
    if r['sleep_h'] >= FLOOR:
        row['ref_primary'] = '%.3f' % (r['n_sleep'] / r['sleep_h'])
    if r['rec_h'] >= FLOOR:
        row['ref_secondary'] = '%.3f' % (r['n_valid'] / r['valid_h'])
    if row['ref_primary'] == '' and row['ref_secondary'] == '':
        row['drop'] = 'under 2 h of recording'
        return rec
    rec['s'] = s
    return rec


recs = []; fps = {}; t0 = time.time(); nofp = collections.Counter()
for corpus, root in REL:
    xs, es = listing(root)
    fps[corpus] = set()
    for rid in es:
        try:
            fps[corpus].add(isl.fingerprint(es[rid]))
        except Exception:
            nofp[corpus] += 1
    rids = sorted(xs, key=lambda k: (int(k[2:]), k))[:LIMIT]
    for i, rid in enumerate(rids):
        recs.append(one(corpus, rid, xs[rid], es.get(rid)))
        if (i + 1) % 10 == 0:
            print(corpus, i + 1, 'of', len(rids), 'in %.0f s' % (time.time() - t0), flush=True)
    print(corpus, 'read', len(rids), 'workbooks,', len(es), 'signal files, in %.0f s' % (time.time() - t0), flush=True)
    print(corpus, 'signal files with no fingerprint', nofp[corpus], flush=True)

# Rule 8, inside a release. A recording whose workbook stopped or has an empty event list is not a scoring.
twice = collections.Counter()
for corpus, _ in REL:
    groups = collections.defaultdict(list)
    for x in recs:
        if x['corpus'] == corpus and x['fp'] is not None and x['ok']:
            groups[x['fp']].append(x)
    for g in groups.values():
        if len(g) < 2:
            continue
        if all(x['key'] == g[0]['key'] for x in g):
            twice[corpus + ' same scoring'] += 1
            keep = min(g, key=lambda x: (x['num'], x['rid']))
            for x in g:
                if x is not keep and not x['row']['drop']:
                    x['row']['drop'] = 'same signal and scoring as a kept recording'
        else:
            twice[corpus + ' two scorings'] += 1
            for x in g:
                if not x['row']['drop']:
                    x['row']['drop'] = 'one signal, two scorings'

# Rule 8, between the releases: the second release is the base.
both = 0; cmp_n = 0; cmp_diff = 0
base = collections.defaultdict(list)
for x in recs:
    if x['corpus'] == 'isl2' and x['fp'] is not None and x['ok']:
        base[x['fp']].append(x)
for x in recs:
    if x['corpus'] != 'isl1' or x['fp'] is None or x['fp'] not in fps['isl2']:
        continue
    both += 1
    if x['key'] is not None and base.get(x['fp']):
        cmp_n += 1
        y = min(base[x['fp']], key=lambda v: (v['num'], v['rid']))
        if y['key'] != x['key']:
            cmp_diff += 1
    if not x['row']['drop'] and base.get(x['fp']):
        x['row']['drop'] = 'in the second release'

for x in recs:
    row = x['row']
    if not row['drop']:
        s = x['s']
        np.savez_compressed('%s/sig/%s-%s.npz' % (OUT, row['corpus'], row['hid']), spo2=s['spo2'].astype(np.float32),
                            pulse=(np.zeros(0, np.float32) if s['pulse'] is None else s['pulse'].astype(np.float32)))
    elif row['drop'] in ('same signal and scoring as a kept recording', 'one signal, two scorings', 'in the second release'):
        row['ref_primary'] = ''; row['ref_secondary'] = ''

rows = [x['row'] for x in recs]
if len(set(r['hid'] for r in rows)) != len(rows):
    print('HASHED IDS COLLIDE: stop')
    sys.exit(1)
tmp = OUT + '/reftable.tsv.tmp'
with open(tmp, 'w') as f:
    f.write('\t'.join(COLS) + '\n')
    for r in rows:
        f.write('\t'.join(str(r[c]) for c in COLS) + '\n')
os.replace(tmp, OUT + '/reftable.tsv')
fd = os.open(OUT + '/idmap.tsv', os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
os.write(fd, ''.join('%s\t%s\t%s\n' % (x['corpus'], x['rid'], x['row']['hid']) for x in recs).encode()); os.close(fd)
# For guard 9: the index by time of every first-release recording that gives one, before the duplicate rules.
fd = os.open(OUT + '/guard-isl1.tsv', os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
os.write(fd, ''.join('%s\t%d\t%.6f\n' % (x['row']['hid'], x['r']['n_sleep'], x['r']['sleep_h']) for x in recs
                     if x['corpus'] == 'isl1' and x['r'] is not None and x['r']['sleep_h'] > 0).encode()); os.close(fd)
if len(set(r['hid'] for r in rows)) != len(rows):
    print('HASHED IDS COLLIDE')
for c, _ in REL:
    rc = [x for x in recs if x['corpus'] == c]
    print(c, 'entered', len(rc), 'used', sum(1 for x in rc if not x['row']['drop']), 'primary present', sum(1 for x in rc if x['row']['ref_primary']),
          'secondary present', sum(1 for x in rc if x['row']['ref_secondary']), 'drops', sorted(collections.Counter(x['row']['drop'] for x in rc if x['row']['drop']).items()))
    rw = [x for x in rc if x['w'] is not None]
    print(c, 'own stage cell against the profile, all workbooks read: events with a cell', sum(x['w']['cell_n'] for x in rw), 'differ', sum(x['w']['cell_diff'] for x in rw),
          '| used recordings: with a cell', sum(x['w']['cell_n'] for x in rw if not x['row']['drop']), 'differ', sum(x['w']['cell_diff'] for x in rw if not x['row']['drop']))
print('one signal twice inside a release', sorted(twice.items()))
print('first-release recordings with a fingerprint in the second release', both, '| event lists compared', cmp_n, 'differ', cmp_diff)
print('TABLE WRITTEN', len(rows))
