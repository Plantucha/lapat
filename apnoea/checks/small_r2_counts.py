# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# small_r2_counts.py -- pooled counts for note 10 on PSG-IPA: the staged time of each scoring against the length of the
# signal series of its recording. Reads the signal files and the scoring texts; prints pooled counts only (no record
# name, no figure of one recording); writes nothing.
# Usage: python3 -I -B small_r2_counts.py <loader dir>      Environment: APNOEA_IPA (the folder of the breathing subset)
import os, re, sys, collections, statistics
sys.path.insert(0, sys.argv[1])
import ahiref, oxiread, ipa

SRC = os.environ['APNOEA_IPA']
sigs = {}
for f in os.listdir(SRC + '/PSG'):
    m = re.match(r'^(SN[0-9]+)_Respiration\.edf$', f)
    if m:
        sigs[m.group(1)] = os.path.join(SRC, 'PSG', f)
diff = []; stopped = 0; per = collections.defaultdict(set); n_ev_cut = 0
for kind in ('manual', 'semiauto'):
    for f in sorted(os.listdir('%s/Annotations/%s' % (SRC, kind))):
        m = re.match(r'^(SN[0-9]+)_Respiration_%s_scorer([0-9]+)\.txt$' % kind, f)
        if not m or m.group(1) not in sigs:
            continue
        try:
            w = ipa.scoring(open('%s/Annotations/%s/%s' % (SRC, kind, f), errors='replace').read())
        except ahiref.Stop:
            stopped += 1
            continue
        staged = ipa.EPOCH * len(w['cls'])
        per[m.group(1)].add(staged)
        if m.group(1) not in getattr(ipa, '_len', {}):
            ipa._len = dict(getattr(ipa, '_len', {}))
            ipa._len[m.group(1)] = len(ipa.signal(sigs[m.group(1)]))
        diff.append(ipa._len[m.group(1)] - staged)
print('recordings with a signal file: %d; scorings read: %d; scorings that stop: %d' % (len(sigs), len(diff), stopped))
print('staged time shorter than the signal series: %d; the same: %d; longer: %d' % (sum(1 for d in diff if d > 0), sum(1 for d in diff if d == 0), sum(1 for d in diff if d < 0)))
if diff:
    print('signal series less staged time, seconds: lowest %d, median %s, highest %d' % (min(diff), statistics.median(diff), max(diff)))
print('recordings whose scorings do not all have one staged time: %d of %d' % (sum(1 for v in per.values() if len(v) > 1), len(per)))
print('staged times per recording, lowest count %d, highest count %d' % (min(len(v) for v in per.values()), max(len(v) for v in per.values())))
