# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# reftable_apsaa.py -- the one writer of the APSAA reference table of the apnoea-severity study (note 4, amendment A4).
# Reads the archive in place, writes one row per recording and the 1 Hz series of the used recordings under a hashed id.
# Prints pooled counts only: no record id, no per-recording figure.
# Usage: python3 -I -B -u reftable_apsaa.py <loader dir> <out dir> [limit]
# Environment: APNOEA_ROOT (folder of the id key), APNOEA_APSAA (the archive file).
import os, re, sys, hmac, hashlib, zipfile, collections
sys.path.insert(0, sys.argv[1])
import numpy as np
import ahiref, oxiread, apsaa

OUT = sys.argv[2]
LIMIT = int(sys.argv[3]) if len(sys.argv) > 3 else None
ROOT = os.environ['APNOEA_ROOT']
FLOOR = 2.0
COLS = ['corpus', 'hid', 'n_all', 'n_sleep', 'n_valid', 'sleep_h', 'scored_h', 'rec_h', 'valid_h', 'pulse_h', 'files', 'gaps', 'diff_s',
        'ref_primary', 'ref_secondary', 'drop']
PARTS = {'Annotations': 'ann', 'SpO2_EG': 'spo2', 'Pulse_EG': 'pulse'}

kp = ROOT + '/.idkey'
if not os.path.exists(kp):
    fd = os.open(kp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    os.write(fd, os.urandom(32)); os.close(fd)
KEY = open(kp, 'rb').read()
hid = lambda corpus, rid: hmac.new(KEY, (corpus + ':' + rid).encode(), hashlib.sha256).hexdigest()[:12]

zf = zipfile.ZipFile(os.environ['APNOEA_APSAA'])
recs = collections.defaultdict(dict); rate_entry = []
for i in zf.infolist():
    if i.is_dir():
        continue
    if os.path.basename(i.filename) == 'Polygraph_Sampling_Rates.csv':
        rate_entry.append(i)
        continue
    m = re.match(r'^(?:.*/)?([^/]+)/\1(?:_([A-Za-z0-9_]+)\.csv|\.wav)$', i.filename)
    if not m:
        continue
    part = PARTS.get(m.group(2) or '')
    if part is None:
        recs[m.group(1)]
        continue
    if part in recs[m.group(1)]:
        print('ONE FILE NAME TWICE IN THE ARCHIVE: stop')
        sys.exit(1)
    recs[m.group(1)][part] = i
text = lambda e: zf.read(e).decode('utf-8', 'replace')
if len(rate_entry) != 1:
    print('RATE TABLE NOT THERE ONCE: stop')
    sys.exit(1)
try:
    apsaa.rates(text(rate_entry[0]))
except ahiref.Stop as e:
    print('RATE TABLE: stop:', str(e)[:80])
    sys.exit(1)
os.makedirs(OUT + '/sig', exist_ok=True)

rows = []; ids = []; n_counted = 0; n_short = 0
for rid in sorted(recs)[:LIMIT]:
    row = dict.fromkeys(COLS, '')
    row['corpus'] = 'apsaa'; row['hid'] = hid('apsaa', rid)
    rows.append(row); ids.append(rid)
    p = recs[rid]
    if len(p) != 3:
        row['drop'] = 'a file of the recording is absent'
        continue
    try:
        r, s = apsaa.load(text(p['ann']), text(p['spo2']), text(p['pulse']))
    except apsaa.Empty:
        row['drop'] = 'event list empty'
        continue
    except (ahiref.Stop, oxiread.Stop) as e:
        row['drop'] = 'stop: ' + str(e).split(':')[0][:60]
        continue
    except Exception as e:
        row['drop'] = 'error: ' + type(e).__name__
        continue
    ph = float(np.isfinite(s['pulse']).sum()) / 3600.0
    row.update(n_all=r['n_all'], n_sleep='', n_valid=r['n_valid'], sleep_h='', scored_h='', rec_h='%.4f' % r['rec_h'],
               valid_h='%.4f' % r['valid_h'], pulse_h='%.4f' % ph, files=1, gaps=0, diff_s='0.0')
    if r['valid_h'] < FLOOR:
        row['drop'] = 'under 2 h of valid oximetry'
        continue
    row['ref_secondary'] = '%.3f' % (r['n_valid'] / r['valid_h'])
    n_counted += r['n_all']; n_short += r['n_short']
    np.savez_compressed('%s/sig/apsaa-%s.npz' % (OUT, row['hid']), spo2=s['spo2'].astype(np.float32), pulse=s['pulse'].astype(np.float32))

tmp = OUT + '/reftable.tsv.tmp'
with open(tmp, 'w') as f:
    f.write('\t'.join(COLS) + '\n')
    for r in rows:
        f.write('\t'.join(str(r[c]) for c in COLS) + '\n')
os.replace(tmp, OUT + '/reftable.tsv')
fd = os.open(OUT + '/idmap.tsv', os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
os.write(fd, ''.join('apsaa\t%s\t%s\n' % (a, r['hid']) for a, r in zip(ids, rows)).encode()); os.close(fd)
if len(set(r['hid'] for r in rows)) != len(rows):
    print('HASHED IDS COLLIDE')
print('apsaa entered', len(rows), 'used', sum(1 for r in rows if not r['drop']), 'secondary present', sum(1 for r in rows if r['ref_secondary']),
      'drops', sorted(collections.Counter(r['drop'] for r in rows if r['drop']).items()))
print('apsaa counted events of the used recordings', n_counted, 'shorter than 10 s', n_short)
print('TABLE WRITTEN', len(rows))
