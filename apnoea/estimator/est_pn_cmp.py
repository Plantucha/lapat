# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# est_pn_cmp.py -- pooled comparison: whole-night routine (pn.jsonl) against the primitive composition (ref.jsonl).
# Usage: python3 -I -B est_pn_cmp.py <ref.jsonl> <pn.jsonl>. Prints pooled counts only; no record name. Reads no reference.
import sys, json, statistics


def load(p):
    d = {}
    hdr = None
    for line in open(p):
        r = json.loads(line)
        if r.get('header'):
            hdr = r
            continue
        d[r['name']] = r
    return hdr, d


def band(v):
    return 0 if v < 5 else 1 if v < 15 else 2 if v < 30 else 3


hr, ref = load(sys.argv[1])
hp, pn = load(sys.argv[2])
print('source hashes equal in both runs:', hr['hashes'] == hp['hashes'])
print('records: ref %d, night routine %d, same names: %s' % (len(ref), len(pn), set(ref) == set(pn)))
groups = {}
for name in sorted(set(ref) & set(pn)):
    groups.setdefault(name.split('__')[0], []).append(name)
groups['ALL'] = sorted(set(ref) & set(pn))
errs = {}
for g in sorted(groups):
    names = groups[g]
    c = dict(n=len(names), err=0, both_none=0, one_none=0, equal=0, le1=0, le5=0, gt5=0, band_change=0,
             trim=0, hr_cleaned=0, oor=0, ung_equal=0, odi3_equal=0, n_rows_less=0)
    diffs = []
    for nm in names:
        a, b = ref[nm], pn[nm]
        if 'err' in b:
            c['err'] += 1
            errs[b['err'][:90]] = errs.get(b['err'][:90], 0) + (1 if g == 'ALL' else 0)
            continue
        c['trim'] += 1 if (b['trim_head'] or b['trim_tail']) else 0
        c['hr_cleaned'] += 1 if b['hr_cleaned'] else 0
        c['oor'] += 1 if b['spo2_oor'] else 0
        c['n_rows_less'] += 1 if b['n_rows'] < b['n_in'] else 0
        c['ung_equal'] += 1 if a['odi4_ungated'] == b['odi4_ungated'] else 0
        c['odi3_equal'] += 1 if a['odi3_rate'] == b['odi3_rate'] else 0
        x, y = a['a0'], b['a0']
        if x is None and y is None:
            c['both_none'] += 1
            continue
        if x is None or y is None:
            c['one_none'] += 1
            continue
        d = y - x
        diffs.append(d)
        ad = abs(d)
        if ad < 1e-9:
            c['equal'] += 1
        elif ad <= 1:
            c['le1'] += 1
        elif ad <= 5:
            c['le5'] += 1
        else:
            c['gt5'] += 1
        if band(x) != band(y):
            c['band_change'] += 1
    line = ' '.join('%s=%d' % kv for kv in c.items())
    if diffs:
        line += ' median_diff=%.2f mean_diff=%.2f max_abs=%.1f' % (statistics.median(diffs), statistics.fmean(diffs), max(abs(v) for v in diffs))
    print(g, line)
print('error texts (count):')
for k, v in sorted(errs.items(), key=lambda kv: -kv[1])[:6]:
    print('  %d x %s' % (v, k))
ms = [r['ms'] for r in pn.values()]
print('time per record ms: median %d, max %d' % (statistics.median(ms), max(ms)))
