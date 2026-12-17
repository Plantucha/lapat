# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# reftable.py -- the one writer of the reference table of the apnoea-severity study (rules section 4.6, amendments A1, A2).
# Reads the events (ahiref) and the 1 Hz oximetry (oxiread) of UCD and PSG-Audio; writes one row per recording and the 1 Hz
# series under a hashed id. Prints pooled counts only: no record id, no per-recording figure.
# Usage: python3 -I -B -u reftable.py <loader dir> <out dir> [limit per corpus]
import os, sys, time, glob, hmac, hashlib, collections
sys.path.insert(0, sys.argv[1])
import numpy as np
import ahiref, oxiread

OUT = sys.argv[2]
LIMIT = int(sys.argv[3]) if len(sys.argv) > 3 else None
ROOT = os.environ['APNOEA_ROOT']
U = os.environ['APNOEA_UCD']
UE = ROOT + '/ucddb-events'
A = os.environ['APNOEA_PSGA']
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


def one(corpus, rid, sig_fn, ref_fn):
    row = dict.fromkeys(COLS, '')
    row['corpus'] = corpus; row['hid'] = hid(corpus, rid)
    try:
        s = sig_fn()
        r = ref_fn(s['valid'])
    except (ahiref.Stop, oxiread.Stop) as e:
        row['drop'] = 'stop: ' + str(e).split(':')[0][:60]
        return row
    except Exception as e:
        row['drop'] = 'error: ' + type(e).__name__
        return row
    ph = 0.0 if s['pulse'] is None else float(np.isfinite(s['pulse']).sum()) / 3600.0
    row.update(n_all=r['n_all'], n_sleep=r['n_sleep'], n_valid=r['n_valid'], sleep_h='%.4f' % r['sleep_h'], scored_h='%.4f' % r['scored_h'],
               rec_h='%.4f' % r['rec_h'], valid_h='%.4f' % r['valid_h'], pulse_h='%.4f' % ph, files=s['files'], gaps=s['gaps'], diff_s='%.1f' % s['diff'])
    if r['valid_h'] < FLOOR:
        row['drop'] = 'under 2 h of valid oximetry'
        return row
    if r['sleep_h'] >= FLOOR:
        row['ref_primary'] = '%.3f' % (r['n_sleep'] / r['sleep_h'])
    if r['rec_h'] >= FLOOR:
        row['ref_secondary'] = '%.3f' % (r['n_valid'] / r['valid_h'])
    if row['ref_primary'] == '' and row['ref_secondary'] == '':
        row['drop'] = 'under 2 h of recording'
        return row
    np.savez_compressed('%s/sig/%s-%s.npz' % (OUT, corpus, row['hid']), spo2=s['spo2'].astype(np.float32),
                        pulse=(np.zeros(0, np.float32) if s['pulse'] is None else s['pulse'].astype(np.float32)))
    return row


rows = []; idmap = []; t0 = time.time()
recs = sorted(glob.glob(U + '/ucddb*.rec'))[:LIMIT]
for p in recs:
    rid = os.path.basename(p)[:-4]
    st = '%s/%s_stage.txt' % (U, rid); ev = '%s/%s_respevt.txt' % (UE, rid)
    if not (os.path.exists(st) and os.path.exists(ev)):
        row = dict.fromkeys(COLS, ''); row.update(corpus='ucd', hid=hid('ucd', rid), drop='no stage or event file')
    else:
        row = one('ucd', rid, lambda: oxiread.ucd(p), lambda v: ahiref.ucd(p, st, ev, valid=v))
    rows.append(row); idmap.append(('ucd', rid, row['hid']))
print('ucd done', len(recs), 'in %.0f s' % (time.time() - t0), flush=True)
t1 = time.time()
rmls = sorted(glob.glob(A + '/APNEA_RML/*.rml'))[:LIMIT]
for i, p in enumerate(rmls):
    rid = os.path.basename(p)[:-4]
    d = '%s/APNEA_EDF/%s' % (A, rid)
    if not os.path.isdir(d):
        row = dict.fromkeys(COLS, ''); row.update(corpus='psga', hid=hid('psga', rid), drop='no signal folder')
    else:
        edfs = sorted(os.path.join(d, f) for f in os.listdir(d) if f.lower().endswith('.edf'))
        row = one('psga', rid, lambda: oxiread.psga(edfs, p), lambda v: ahiref.psga(p, valid=v))
    rows.append(row); idmap.append(('psga', rid, row['hid']))
    if (i + 1) % 20 == 0:
        print('psga', i + 1, 'of', len(rmls), 'in %.0f s' % (time.time() - t1), flush=True)
print('psga done', len(rmls), 'in %.0f s' % (time.time() - t1), flush=True)

tmp = OUT + '/reftable.tsv.tmp'
with open(tmp, 'w') as f:
    f.write('\t'.join(COLS) + '\n')
    for r in rows:
        f.write('\t'.join(str(r[c]) for c in COLS) + '\n')
os.replace(tmp, OUT + '/reftable.tsv')
fd = os.open(OUT + '/idmap.tsv', os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
os.write(fd, ''.join('%s\t%s\t%s\n' % t for t in idmap).encode()); os.close(fd)
if len(set(r['hid'] for r in rows)) != len(rows):
    print('HASHED IDS COLLIDE')
for c in ('ucd', 'psga'):
    rc = [r for r in rows if r['corpus'] == c]
    print(c, 'entered', len(rc), 'used', sum(1 for r in rc if not r['drop']), 'primary present', sum(1 for r in rc if r['ref_primary']),
          'secondary present', sum(1 for r in rc if r['ref_secondary']), 'drops', sorted(collections.Counter(r['drop'] for r in rc if r['drop']).items()))
print('TABLE WRITTEN', len(rows))
