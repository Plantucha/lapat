# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# ldiag.py -- check of the three MAJOR findings of the loader review (task 834) against the data. Read-only.
# Prints pooled counts only: no record id, no figure of one recording beside a name. Reads no index value for a decision.
# Usage: python3 -I -B -u ldiag.py ucd|psga|isl
import os, re, sys, glob, hmac, hashlib, collections
import xml.etree.ElementTree as ET

ROOT = os.environ['APNOEA_ROOT']
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'loader'))
U = os.environ['APNOEA_UCD']
A = os.environ['APNOEA_PSGA']
part = sys.argv[1]
S_UCD = ('1', '2', '3', '4', '5')
S_RML = ('NonREM1', 'NonREM2', 'NonREM3', 'REM')
COUNT = ('ObstructiveApnea', 'CentralApnea', 'MixedApnea', 'Hypopnea', 'ObstructiveHypopnea')


def table(folder):
    rows = {}
    with open('%s/%s/reftable.tsv' % (ROOT, folder)) as f:
        cols = f.readline().rstrip('\n').split('\t')
        for ln in f:
            r = dict(zip(cols, ln.rstrip('\n').split('\t')))
            rows[(r['corpus'], r['hid'])] = r
    return rows


KEY = open(ROOT + '/.idkey', 'rb').read()
hid = lambda corpus, rid: hmac.new(KEY, (corpus + ':' + rid).encode(), hashlib.sha256).hexdigest()[:12]

if part == 'ucd':
    tab = table('ref')
    n = 0; over = 0; under = 0; spast_n = 0; spast_sum = 0.0; spast_max = 0.0; rel_max = 0.0; over_max = 0.0; used_hit = 0; prim_hit = 0
    hist = collections.Counter()
    for p in sorted(glob.glob(U + '/ucddb*.rec')):
        rid = os.path.basename(p)[:-4]
        st = '%s/%s_stage.txt' % (U, rid)
        if not os.path.exists(st):
            continue
        h = open(p, 'rb').read(256)
        total = int(h[236:244]) * float(h[244:252])
        codes = open(st, errors='replace').read().split()
        n += 1
        d = len(codes) * 30 - total
        hist['stage time minus recording time, s: %s' % ('0' if d == 0 else ('+1..+30' if 0 < d <= 30 else ('+31..+60' if 30 < d <= 60 else ('over +60' if d > 60 else ('-1..-30' if d >= -30 else ('-31..-60' if d >= -60 else 'under -60'))))))] += 1
        if d > 0:
            over += 1; over_max = max(over_max, d)
        if d < 0:
            under += 1
        sp = 0.0; sl = 0.0
        for i, c in enumerate(codes):
            if c in S_UCD:
                sl += 30.0
                if 30.0 * (i + 1) > total:
                    sp += min(30.0, 30.0 * (i + 1) - total)
        if sp > 0:
            spast_n += 1; spast_sum += sp; spast_max = max(spast_max, sp)
            rel_max = max(rel_max, sp / sl)
            r = tab.get(('ucd', hid('ucd', rid)))
            if r is not None and not r['drop']:
                used_hit += 1
                if r['ref_primary']:
                    prim_hit += 1
    print('ucd recordings with a stage file:', n)
    for k in sorted(hist):
        print('  ', k, hist[k])
    print('stage time longer than the recording:', over, '(largest %.1f s); shorter:' % over_max, under)
    print('recordings with SLEEP time past the end of the recording:', spast_n, '; sum %.1f s; largest %.1f s; largest share of the sleep time %.5f' % (spast_sum, spast_max, rel_max))
    print('of these, used in the table:', used_hit, '; with a primary reference:', prim_hit)

elif part == 'psga':
    for folder, tname in (('APNEA_RML', 'ref'), ('APNEA_RML_clean', None)):
        files = sorted(glob.glob('%s/%s/*.rml' % (A, folder)))
        tab = table(tname) if tname else {}
        n = 0; bad = 0; late_n = 0; late_changes = 0; spast_n = 0; spast_sum = 0.0; spast_max = 0.0; rel_max = 0.0
        ev_late = 0; ev_late_rec = 0; ev_late_in_s = 0; used_hit = 0; neg = 0
        for p in files:
            rid = os.path.basename(p)[:-4]
            try:
                root = ET.parse(p).getroot()
            except Exception:
                bad += 1; continue
            st = {'durn': None, 'changes': None, 'ev': None}

            def walk(e, path):
                t = e.tag.split('}')[-1]
                pp = path + '/' + t
                if pp.endswith('/Acquisition/Sessions/Session') and st['durn'] is None:
                    for c in e:
                        if c.tag.split('}')[-1] == 'Duration':
                            st['durn'] = float(c.text)
                elif pp.endswith('/ScoringData/StagingData/UserStaging/NeuroAdultAASMStaging') and st['changes'] is None:
                    st['changes'] = [(float(s.get('Start')), s.get('Type')) for s in e if s.tag.split('}')[-1] == 'Stage']
                elif pp.endswith('/ScoringData/Events') and st['ev'] is None:
                    st['ev'] = e
                for c in e:
                    walk(c, pp)

            walk(root, '')
            durn, changes, ev = st['durn'], st['changes'], st['ev']
            if durn is None or not changes or ev is None:
                bad += 1; continue
            n += 1
            changes.sort()
            if changes[0][0] < 0:
                neg += 1
            k = sum(1 for s, _ in changes if s >= durn)
            if k:
                late_n += 1; late_changes += k
            sp = 0.0; sl = 0.0; ivs = []
            for i, (s, ty) in enumerate(changes):
                e = changes[i + 1][0] if i + 1 < len(changes) else durn
                if e > s:
                    ivs.append((s, e, ty))
                    if ty in S_RML:
                        sl += e - s
                        sp += max(0.0, e - max(s, durn))
            hit = False
            if sp > 0:
                spast_n += 1; spast_sum += sp; spast_max = max(spast_max, sp); rel_max = max(rel_max, sp / sl); hit = True
            el = 0
            for x in ev:
                if x.tag.split('}')[-1] != 'Event' or x.get('Family') != 'Respiratory' or x.get('Type') not in COUNT:
                    continue
                t = float(x.get('Start'))
                if t >= durn:
                    el += 1
                    if any(a <= t < b and ty in S_RML for a, b, ty in ivs):
                        ev_late_in_s += 1
            if el:
                ev_late += el; ev_late_rec += 1; hit = True
            if hit and tab:
                r = tab.get(('psga', hid('psga', rid)))
                if r is not None and not r['drop']:
                    used_hit += 1
        print(folder, 'files', len(files), 'read', n, 'not readable or incomplete', bad)
        print('  recordings with a stage change at or after the session end:', late_n, '(changes: %d); first change before 0: %d' % (late_changes, neg))
        print('  recordings with SLEEP time past the session end:', spast_n, '; sum %.1f s; largest %.1f s; largest share of the sleep time %.5f' % (spast_sum, spast_max, rel_max))
        print('  counted events at or after the session end:', ev_late, 'in', ev_late_rec, 'recordings; of these inside a sleep interval:', ev_late_in_s)
        if tab:
            print('  of the recordings hit by either, used in the table:', used_hit)

elif part == 'isl':
    import isl
    tab = table('ref-isl')
    REL = (('isl2', os.environ['APNOEA_ISL2']), ('isl1', os.environ['APNOEA_ISL1']))
    DUP = ('same signal and scoring as a kept recording', 'one signal, two scorings', 'in the second release')
    recs = []; fps = {}; fp_fail = collections.Counter(); notab = 0
    for corpus, root in REL:
        xs = {}; es = {}
        for d, _, fs in os.walk(root):
            for f in fs:
                m = re.match(r'^(SN[0-9]+)\.(xlsx|edf)$', f)
                if m:
                    (xs if m.group(2) == 'xlsx' else es)[m.group(1)] = os.path.join(d, f)
        fps[corpus] = collections.defaultdict(list)
        for rid in sorted(xs, key=lambda k: (int(k[2:]), k)):
            x = {'corpus': corpus, 'rid': rid, 'num': int(rid[2:]), 'fp': None, 'key': None}
            r = tab.get((corpus, hid(corpus, rid)))
            if r is None:
                notab += 1; continue
            x['drop'] = r['drop']
            if rid in es:
                try:
                    x['fp'] = isl.fingerprint(es[rid])
                    x['key'] = isl.key(isl.workbook(xs[rid]))
                except Exception:
                    pass
            recs.append(x)
        for rid in es:
            try:
                fps[corpus][isl.fingerprint(es[rid])].append(rid)
            except Exception:
                fp_fail[corpus] += 1
        print(corpus, 'workbooks', len(xs), 'signal files', len(es), 'signal files with no fingerprint', fp_fail[corpus],
              'signal files with no workbook', len(set(es) - set(xs)), flush=True)
    print('workbooks with no table row:', notab)
    valid = lambda x: x['drop'] == '' or x['drop'] in DUP      # a row that failed for a reason of its own is not valid
    for corpus, _ in REL:
        groups = collections.defaultdict(list)
        for x in recs:
            if x['corpus'] == corpus and x['fp'] is not None and x['key'] is not None:
                groups[x['fp']].append(x)
        g_same = g_two = keep_bad = wrong_same = wrong_two = with_failed = 0
        for g in groups.values():
            if len(g) < 2:
                continue
            if any(not valid(x) for x in g):
                with_failed += 1
            if all(x['key'] == g[0]['key'] for x in g):
                g_same += 1
                keep = min(g, key=lambda x: (x['num'], x['rid']))
                if not valid(keep):
                    keep_bad += 1
                    wrong_same += sum(1 for x in g if x is not keep and x['drop'] == DUP[0])
            else:
                g_two += 1
                good = [x for x in g if valid(x)]
                if len(set(x['key'] for x in good)) < 2:
                    wrong_two += sum(1 for x in good if x['drop'] == DUP[1])
        print(corpus, 'groups on one signal: same scoring', g_same, ', two scorings', g_two, '; groups holding a failed recording:', with_failed)
        print('   same-scoring groups whose kept recording failed for its own reason:', keep_bad, '; good recordings dropped because of it:', wrong_same)
        print('   recordings dropped as "two scorings" where only one VALID scoring exists:', wrong_two)
    used2 = collections.defaultdict(int)
    for x in recs:
        if x['corpus'] == 'isl2' and x['fp'] is not None and x['drop'] == '':
            used2[x['fp']] += 1
    n_in2 = 0; n_no_used = 0
    for x in recs:
        if x['corpus'] == 'isl1' and x['drop'] == DUP[2]:
            n_in2 += 1
            if not used2.get(x['fp']):
                n_no_used += 1
    print('first-release recordings dropped as "in the second release":', n_in2, '; of these with NO used second-release recording on that signal:', n_no_used)
    print('drop reasons in the table:', sorted(collections.Counter((x['corpus'], x['drop']) for x in recs if x['drop']).items()))
print('END', part)
