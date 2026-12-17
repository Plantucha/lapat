# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# psga_clean.py -- the sensitivity read of the PSG-Audio reference on the makers' cleaned annotation files (note 6, A6).
# For each cleaned file it runs the loader of the first table (ahiref.psga) with the valid-oximetry seconds of the series
# stored by the first table run, and pairs the two indices of the recording. Prints pooled counts only: no record id.
# Usage: python3 -I -B -u psga_clean.py <loader dir> <folder of the first table> <out dir> [limit]
# Environment: APNOEA_ROOT (folder with the id key), APNOEA_PSGA (folder that holds APNEA_RML_clean).
import os, sys, glob, hmac, hashlib, statistics, collections
sys.path.insert(0, sys.argv[1])
import numpy as np
import ahiref

FIRST, OUT = sys.argv[2], sys.argv[3]
LIMIT = int(sys.argv[4]) if len(sys.argv) > 4 else None
ROOT = os.environ['APNOEA_ROOT']
A = os.environ['APNOEA_PSGA']
FLOOR = 2.0      # hours, as in the first table
AXIS = 1.0       # seconds: largest difference of the session length between the two files of a recording
SAME = 0.0005    # events per hour: two indices are the same below this (the tables hold 3 decimals)
COLS = ['hid', 'n_all', 'n_sleep', 'n_valid', 'sleep_h', 'scored_h', 'rec_h', 'valid_h', 'first_n_all', 'first_sleep_h',
        'first_primary', 'first_secondary', 'clean_primary', 'clean_secondary', 'drop']

KEY = open(ROOT + '/.idkey', 'rb').read()
hid = lambda rid: hmac.new(KEY, ('psga:' + rid).encode(), hashlib.sha256).hexdigest()[:12]
band = lambda v: 0 if v < 5 else 1 if v < 15 else 2 if v < 30 else 3
os.makedirs(OUT, exist_ok=True)

ln = open(FIRST + '/reftable.tsv').read().splitlines()
head = ln[0].split('\t')
first = {}
for x in ln[1:]:
    d = dict(zip(head, x.split('\t')))
    if d['corpus'] == 'psga':
        first[d['hid']] = d


def one(path):
    rid = os.path.basename(path)[:-4]
    row = dict.fromkeys(COLS, ''); row['hid'] = hid(rid)
    f = first.get(row['hid'])
    if f is None:
        row['drop'] = 'not in the first table'; return row
    if f['drop']:
        row['drop'] = 'dropped in the first table'; return row
    row.update(first_n_all=f['n_all'], first_sleep_h=f['sleep_h'], first_primary=f['ref_primary'], first_secondary=f['ref_secondary'])
    sp = '%s/sig/psga-%s.npz' % (FIRST, row['hid'])
    if not os.path.exists(sp):
        row['drop'] = 'no stored series'; return row
    valid = np.isfinite(np.load(sp)['spo2'])
    try:
        r = ahiref.psga(path, valid=valid)
    except ahiref.Stop as e:
        row['drop'] = 'stop: ' + str(e).split(':')[0][:60]; return row
    except Exception as e:
        row['drop'] = 'error: ' + type(e).__name__; return row
    row.update(n_all=r['n_all'], n_sleep=r['n_sleep'], n_valid=r['n_valid'], sleep_h='%.4f' % r['sleep_h'],
               scored_h='%.4f' % r['scored_h'], rec_h='%.4f' % r['rec_h'], valid_h='%.4f' % r['valid_h'])
    if abs(r['rec_h'] - float(f['rec_h'])) * 3600.0 > AXIS:
        row['drop'] = 'different time axis'; return row
    if abs(r['valid_h'] - float(f['valid_h'])) > 0.0002 or r['valid_h'] < FLOOR:
        row['drop'] = 'stored series does not fit the first table'; return row
    if r['sleep_h'] >= FLOOR:
        row['clean_primary'] = '%.3f' % (r['n_sleep'] / r['sleep_h'])
    if r['rec_h'] >= FLOOR:
        row['clean_secondary'] = '%.3f' % (r['n_valid'] / r['valid_h'])
    return row


files = sorted(glob.glob(A + '/APNEA_RML_clean/*.rml'))[:LIMIT]
rows = [one(p) for p in files]
tmp = OUT + '/cleantable.tsv.tmp'
with open(tmp, 'w') as f:
    f.write('\t'.join(COLS) + '\n')
    for r in rows:
        f.write('\t'.join(str(r[c]) for c in COLS) + '\n')
os.replace(tmp, OUT + '/cleantable.tsv')

M = []
used = [r for r in rows if not r['drop']]
M.append(('all', 'entered', len(rows)))
M.append(('all', 'used', len(used)))
for k, v in sorted(collections.Counter(r['drop'] for r in rows if r['drop']).items()):
    M.append(('all', 'drop: ' + k, v))
ef = sum(int(r['first_n_all']) for r in used); ec = sum(int(r['n_all']) for r in used)
M.append(('all', 'events_first', ef)); M.append(('all', 'events_clean', ec))
M.append(('all', 'events_lost_percent', '%.2f' % (100.0 * (ef - ec) / ef) if ef else ''))
M.append(('all', 'recordings_with_fewer_events', sum(1 for r in used if int(r['n_all']) < int(r['first_n_all']))))
M.append(('all', 'recordings_with_more_events', sum(1 for r in used if int(r['n_all']) > int(r['first_n_all']))))
M.append(('all', 'sleep_time_differs', sum(1 for r in used if abs(float(r['sleep_h']) - float(r['first_sleep_h'])) > 0.001)))
for ref in ('primary', 'secondary'):
    pr = [(float(r['first_' + ref]), float(r['clean_' + ref])) for r in used if r['first_' + ref] != '' and r['clean_' + ref] != '']
    M.append((ref, 'pairs', len(pr)))
    if not pr:
        continue
    d = [abs(a - b) for a, b in pr]
    M.append((ref, 'differ', sum(1 for q in d if q > SAME)))
    M.append((ref, 'band_changes', sum(1 for a, b in pr if band(a) != band(b))))
    M.append((ref, 'band_lower', sum(1 for a, b in pr if band(b) < band(a))))
    M.append((ref, 'band_higher', sum(1 for a, b in pr if band(b) > band(a))))
    M.append((ref, 'median_abs_diff', '%.3f' % statistics.median(d)))
    M.append((ref, 'max_abs_diff', '%.3f' % max(d)))
    ra = [b / a for a, b in pr if a > 0]
    M.append((ref, 'median_ratio', '%.4f' % statistics.median(ra) if ra else ''))
    M.append((ref, 'bands_first', '/'.join(str(sum(1 for a, b in pr if band(a) == k)) for k in range(4))))
    M.append((ref, 'bands_clean', '/'.join(str(sum(1 for a, b in pr if band(b) == k)) for k in range(4))))
    M.append((ref, 'median_first', '%.3f' % statistics.median(a for a, b in pr)))
    M.append((ref, 'median_clean', '%.3f' % statistics.median(b for a, b in pr)))
tmp = OUT + '/measures.tsv.tmp'
with open(tmp, 'w') as f:
    f.write('reference\tmeasure\tvalue\n')
    for m in M:
        f.write('%s\t%s\t%s\n' % m)
os.replace(tmp, OUT + '/measures.tsv')
if len(set(r['hid'] for r in rows)) != len(rows):
    print('HASHED IDS COLLIDE')
print('entered', len(rows), 'used', len(used), 'drops', sorted(collections.Counter(r['drop'] for r in rows if r['drop']).items()))
print('TABLE WRITTEN', len(rows))
