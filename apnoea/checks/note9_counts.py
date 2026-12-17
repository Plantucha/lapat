# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# note9_counts.py -- small extra counts for note 9 (answers to the second loader review). Read-only. Pooled counts only:
# no record name, no figure of one recording. Reads no reference figure for a score.
# Usage: python3 -I -B -u note9_counts.py <repaired loader dir>
import os, sys, glob, hmac, hashlib, zipfile, collections
sys.path.insert(0, sys.argv[1])
import numpy as np
import ahiref, oxiread

ROOT = os.environ['APNOEA_ROOT']
A = os.environ['APNOEA_PSGA']
KEY = open(ROOT + '/.idkey', 'rb').read()
hid = lambda corpus, rid: hmac.new(KEY, (corpus + ':' + rid).encode(), hashlib.sha256).hexdigest()[:12]
FLOOR = 2.0


def table(path):
    rows = []
    with open(path) as f:
        cols = f.readline().rstrip('\n').split('\t')
        for ln in f:
            rows.append(dict(zip(cols, ln.rstrip('\n').split('\t'))))
    return rows


# 1. Cleaned PSG-Audio scoring files: does the repaired reference reader stop (stage change or counted event outside the
#    session, on either side)?
files = sorted(glob.glob(A + '/APNEA_RML_clean/*.rml'))
c = collections.Counter()
for p in files:
    try:
        ahiref.psga(p)
        c['read with no stop'] += 1
    except ahiref.Stop as e:
        c['stop: ' + str(e).split(':')[0][:60]] += 1
    except Exception as e:
        c['error: ' + type(e).__name__] += 1
print('1. cleaned scoring files', len(files), sorted(c.items()))

# 2. The first table: PSG-Audio rows left out. The drop text again by the repaired loader (same steps as the writer).
tab = table(ROOT + '/ref/reftable.tsv')
by = {(r['corpus'], r['hid']): r for r in tab}
same = other = 0; texts = collections.Counter()
for p in sorted(glob.glob(A + '/APNEA_RML/*.rml')):
    rid = os.path.basename(p)[:-4]
    row = by.get(('psga', hid('psga', rid)))
    if row is None or not row['drop']:
        continue
    d = '%s/APNEA_EDF/%s' % (A, rid)
    if not os.path.isdir(d):
        new = 'no signal folder'
    else:
        edfs = sorted(os.path.join(d, f) for f in os.listdir(d) if f.lower().endswith('.edf'))
        try:
            s = oxiread.psga(edfs, p)
            r = ahiref.psga(p, valid=s['valid'])
            if r['valid_h'] < FLOOR:
                new = 'under 2 h of valid oximetry'
            elif r['sleep_h'] < FLOOR and r['rec_h'] < FLOOR:
                new = 'under 2 h of recording'
            else:
                new = ''
        except (ahiref.Stop, oxiread.Stop) as e:
            new = 'stop: ' + str(e).split(':')[0][:60]
        except Exception as e:
            new = 'error: ' + type(e).__name__
    if new == row['drop']:
        same += 1
    else:
        other += 1
    texts[new if new else 'NOT LEFT OUT'] += 1
print('2. PSG-Audio rows left out by the first table: same drop text from the repaired loader', same, '| another outcome', other, sorted(texts.items()))

# 3. Clock difference of scoring file and first signal file in the first table (column diff_s), PSG-Audio rows with a value.
dv = [float(r['diff_s']) for r in tab if r['corpus'] == 'psga' and r['diff_s'] != '']
print('3. PSG-Audio rows with a clock difference', len(dv), '| not 0.0 s:', sum(1 for v in dv if v != 0.0), '| largest absolute, s: %.1f' % (max(abs(v) for v in dv) if dv else 0.0))

# 4. Hashed ids: one per table row, and the same count in the id map.
for name in ('ref', 'ref-isl', 'ref-isl-r2'):
    t = table('%s/%s/reftable.tsv' % (ROOT, name))
    ids = [(r['corpus'], r['hid']) for r in t]
    m = [ln.rstrip('\n').split('\t') for ln in open('%s/%s/idmap.tsv' % (ROOT, name))]
    print('4.', name, 'rows', len(ids), '| different hashed ids', len(set(ids)), '| id map lines', len(m), '| different names in the id map', len(set((x[0], x[1]) for x in m)),
          '| different hashed ids in the id map', len(set((x[0], x[2]) for x in m)))

# 5. Record names in the written files: every file of the folder and of its sig folder, id map excepted. For a series file
#    the stored bytes and the unpacked bytes of each member are searched, and the member names.
for name in ('ref', 'ref-isl-r2'):
    root = '%s/%s' % (ROOT, name)
    names = sorted(set(ln.split('\t')[1].encode() for ln in open(root + '/idmap.tsv')), key=len)
    nfile = nhit = nser = badkeys = baddtype = 0
    for dp, dn, fn in os.walk(root):
        for f in fn:
            path = os.path.join(dp, f)
            if path == root + '/idmap.tsv':
                continue
            nfile += 1
            blobs = [open(path, 'rb').read(), f.encode()]
            if f.endswith('.npz'):
                nser += 1
                with zipfile.ZipFile(path) as z:
                    mem = z.namelist()
                    if sorted(mem) != ['pulse.npy', 'spo2.npy']:
                        badkeys += 1
                    for mname in mem:
                        blobs.append(mname.encode()); blobs.append(z.read(mname))
                a = np.load(path)
                if any(a[k].dtype.kind != 'f' for k in a.files):
                    baddtype += 1
            if any(n in b for n in names for b in blobs):
                nhit += 1
    print('5.', name, 'names in the id map', len(names), '| shortest name, characters', len(names[0]), '| files searched', nfile, '| of these series files', nser,
          '| files that hold a record name', nhit, '| series files with other members', badkeys, '| series files with a member that is not a float array', baddtype)
print('END')
