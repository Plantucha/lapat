# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# reftable_ipa.py -- the one writer of the PSG-IPA table of the apnoea-severity study (note 4, amendment A5): one row per
# scoring of the breathing subset, the 1 Hz oximetry series of each recording under a hashed id, and the measures of the
# spread between scorers (rule 7). Prints pooled figures only: no record id, no figure of one recording.
# Usage: python3 -I -B -u reftable_ipa.py <loader dir> <out dir> [limit of recordings]
# Environment: APNOEA_ROOT (folder of the id key), APNOEA_IPA (the folder of the breathing subset).
import os, re, sys, hmac, math, hashlib, collections, statistics
sys.path.insert(0, sys.argv[1])
import numpy as np
import ahiref, oxiread, ipa

OUT = sys.argv[2]
LIMIT = int(sys.argv[3]) if len(sys.argv) > 3 else None
ROOT = os.environ['APNOEA_ROOT']
SRC = os.environ['APNOEA_IPA']
FLOOR = 2.0
KINDS = ('manual', 'semiauto')
COLS = ['corpus', 'hid', 'kind', 'scorer', 'n_all', 'n_sleep', 'n_valid', 'sleep_h', 'scored_h', 'rec_h', 'valid_h', 'pulse_h', 'files', 'gaps',
        'diff_s', 'ref_primary', 'ref_secondary', 'drop']
BANDS = (5.0, 15.0, 30.0)

kp = ROOT + '/.idkey'
if not os.path.exists(kp):
    fd = os.open(kp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    os.write(fd, os.urandom(32)); os.close(fd)
KEY = open(kp, 'rb').read()
hid = lambda corpus, rid: hmac.new(KEY, (corpus + ':' + rid).encode(), hashlib.sha256).hexdigest()[:12]
band = lambda v: sum(1 for b in BANDS if v >= b)

sigs = {}
for f in os.listdir(SRC + '/PSG'):
    m = re.match(r'^(SN[0-9]+)_Respiration\.edf$', f)
    if m:
        sigs[m.group(1)] = os.path.join(SRC, 'PSG', f)
texts = collections.defaultdict(list)
for kind in KINDS:
    for f in os.listdir('%s/Annotations/%s' % (SRC, kind)):
        m = re.match(r'^(SN[0-9]+)_Respiration_%s_scorer([0-9]+)\.txt$' % kind, f)
        if m:
            texts[m.group(1)].append((kind, int(m.group(2)), '%s/Annotations/%s/%s' % (SRC, kind, f)))
rids = sorted(set(sigs) | set(texts), key=lambda k: (int(k[2:]), k))[:LIMIT]
os.makedirs(OUT + '/sig', exist_ok=True)

rows = []
for rid in rids:
    h = hid('ipa', rid)
    x = None; why = ''
    if rid not in sigs:
        why = 'no signal file'
    else:
        try:
            x = ipa.signal(sigs[rid])
        except (ahiref.Stop, oxiread.Stop) as e:
            why = 'stop: ' + str(e).split(':')[0][:60]
        except Exception as e:
            why = 'error: ' + type(e).__name__
    if x is not None:
        np.savez_compressed('%s/sig/ipa-%s.npz' % (OUT, h), spo2=x.astype(np.float32), pulse=np.zeros(0, np.float32))
    for kind, scorer, path in sorted(texts.get(rid, [])):
        row = dict.fromkeys(COLS, '')
        row.update(corpus='ipa', hid=h, kind=kind, scorer=scorer)
        rows.append(row)
        if x is None:
            row['drop'] = why
            continue
        try:
            r, s = ipa.index(ipa.scoring(open(path, errors='replace').read()), x)
        except (ahiref.Stop, oxiread.Stop) as e:
            row['drop'] = 'stop: ' + str(e).split(':')[0][:60]
            continue
        except Exception as e:
            row['drop'] = 'error: ' + type(e).__name__
            continue
        row.update(n_all=r['n_all'], n_sleep=r['n_sleep'], n_valid=r['n_valid'], sleep_h='%.4f' % r['sleep_h'], scored_h='%.4f' % r['scored_h'],
                   rec_h='%.4f' % r['rec_h'], valid_h='%.4f' % r['valid_h'], pulse_h='0.0000', files=1, gaps=0, diff_s='0.0')
        if r['valid_h'] < FLOOR:
            row['drop'] = 'under 2 h of valid oximetry'
            continue
        if r['sleep_h'] >= FLOOR:
            row['ref_primary'] = '%.3f' % (r['n_sleep'] / r['sleep_h'])
            row['_p'] = r['n_sleep'] / r['sleep_h']
        if r['rec_h'] >= FLOOR:
            row['ref_secondary'] = '%.3f' % (r['n_valid'] / r['valid_h'])
            row['_s'] = r['n_valid'] / r['valid_h']
        if row['ref_primary'] == '' and row['ref_secondary'] == '':
            row['drop'] = 'under 2 h of recording'

tmp = OUT + '/reftable.tsv.tmp'
with open(tmp, 'w') as f:
    f.write('\t'.join(COLS) + '\n')
    for r in rows:
        f.write('\t'.join(str(r[c]) for c in COLS) + '\n')
os.replace(tmp, OUT + '/reftable.tsv')
fd = os.open(OUT + '/idmap.tsv', os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
os.write(fd, ''.join('ipa\t%s\t%s\n' % (rid, hid('ipa', rid)) for rid in rids).encode()); os.close(fd)

# Rule 7: the spread between the scorers of one recording, then over the recordings. A recording needs 2 scorings or more.
M = []
for kind in KINDS:
    for ref, key in (('primary', '_p'), ('secondary', '_s')):
        per = collections.defaultdict(list)
        for r in rows:
            if r['kind'] == kind and not r['drop'] and key in r:
                per[r['hid']].append(r[key])
        per = [v for v in per.values() if len(v) >= 2]
        tag = (kind, ref)
        M.append(tag + ('recordings', len(per)))
        if not per:
            continue
        rng = [max(v) - min(v) for v in per]
        rel = [(max(v) - min(v)) / statistics.median(v) for v in per if statistics.median(v) > 0]
        sd = [statistics.stdev(v) for v in per]
        pairs = same = 0
        for v in per:
            b = [band(q) for q in v]
            for i in range(len(b)):
                for j in range(i + 1, len(b)):
                    pairs += 1; same += b[i] == b[j]
        M += [tag + ('scorings per recording, lowest', min(len(v) for v in per)), tag + ('scorings per recording, highest', max(len(v) for v in per)),
              tag + ('range, median', '%.3f' % statistics.median(rng)), tag + ('range, highest', '%.3f' % max(rng)),
              tag + ('range as a share of the median index, recordings', len(rel))]
        if rel:
            M += [tag + ('range as a share of the median index, median', '%.3f' % statistics.median(rel)),
                  tag + ('range as a share of the median index, highest', '%.3f' % max(rel))]
        M += [tag + ('standard deviation, root mean square', '%.3f' % math.sqrt(sum(q * q for q in sd) / len(sd))),
              tag + ('recordings with more than one band', sum(1 for v in per if len(set(band(q) for q in v)) > 1)),
              tag + ('scorer pairs', pairs), tag + ('scorer pairs with the same band', same),
              tag + ('share of scorer pairs with the same band', '%.4f' % (same / pairs))]
with open(OUT + '/measures.tsv', 'w') as f:
    f.write('kind\treference\tmeasure\tvalue\n')
    for m in M:
        f.write('\t'.join(str(c) for c in m) + '\n')
        print('  '.join(str(c) for c in m))
for kind in KINDS:
    rk = [r for r in rows if r['kind'] == kind]
    print('ipa', kind, 'scorings entered', len(rk), 'used', sum(1 for r in rk if not r['drop']), 'primary present', sum(1 for r in rk if r['ref_primary']),
          'secondary present', sum(1 for r in rk if r['ref_secondary']), 'drops', sorted(collections.Counter(r['drop'] for r in rk if r['drop']).items()))
print('ipa recordings', len(rids), 'with a series', len(os.listdir(OUT + '/sig')))
print('TABLE WRITTEN', len(rows))
