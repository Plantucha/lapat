# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# sarm_sum.py -- pooled counts of the sleep-hours run. No record name; reads no reference and no stage label.
# Usage: python3 -I -B sarm_sum.py <sleep.jsonl>
import sys, json, statistics

recs = [json.loads(l) for l in open(sys.argv[1])]
hdr = recs[0]
recs = recs[1:]
print('pinned release files:', len(hdr['hashes']), 'records:', len(recs))
groups = {}
for r in recs:
    groups.setdefault(r['name'].split('__')[0], []).append(r)
groups['ALL'] = recs
why = {}
for g in sorted(groups):
    rs = groups[g]
    ok = [r for r in rs if r.get('est_sleep_h') is not None]
    ref = [r for r in rs if r.get('est_sleep_h') is None]
    under2 = sum(1 for r in ok if r['est_sleep_h'] < 2.0)
    nop = sum(1 for r in ok if not r['pulse_given'])
    share = [r['est_sleep_h'] * 120 / r['scored_epochs'] for r in ok if r['scored_epochs']]
    allsleep = sum(1 for v in share if v >= 0.999)
    line = '%s n=%d estimate=%d refused=%d under_2h=%d no_pulse=%d all_epochs_asleep=%d' % (g, len(rs), len(ok), len(ref), under2, nop, allsleep)
    if share:
        q = statistics.quantiles(share, n=4) if len(share) >= 4 else [min(share), statistics.median(share), max(share)]
        line += ' asleep_share_of_scored: q1=%.2f median=%.2f q3=%.2f min=%.2f max=%.2f' % (q[0], q[1], q[2], min(share), max(share))
    print(line)
    if g == 'ALL':
        for r in ref:
            t = r.get('refused', '?')
            key = 'under one hour' if 'under one hour' in t else 'under 50 % measured' if 'under 50' in t else t[:80]
            why[key] = why.get(key, 0) + 1
print('refusals by reason:', why)
