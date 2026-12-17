#!/usr/bin/env python3
# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""fs_mut.py -- faults put into fit.py and score.py one at a time; the known-answer test must fail for each.
Usage: python3 -I -B fs_mut.py <fit.py> <score.py> <fs_kat.py> <work dir>   (exit 0 = every fault caught)"""
import os
import subprocess
import sys

fit_path, score_path, kat_path, work = sys.argv[1:5]
SRC = {'fit': open(fit_path).read(), 'score': open(score_path).read()}

M = [
    ('fit', 'weight-none', "w = 1.0 / n_by_set[r['set']]", 'w = 1.0'),
    ('fit', 'target-no-log', "y = math.log1p(r['ref'])", "y = r['ref']"),
    ('fit', 'term-no-log', 'xs.append(math.log1p(v))', 'xs.append(v)'),
    ('fit', 'no-floor', 'return max(0.0, math.expm1(z))', 'return math.expm1(z)'),
    ('fit', 'exp-not-expm1', 'return max(0.0, math.expm1(z))', 'return max(0.0, math.exp(z))'),
    ('fit', 'seen-not-refused', "if set_name in obj['seen_sets']:", 'if False:'),
    ('fit', 'hash-not-checked', "if h != obj.get('hash'):", 'if False:'),
    ('fit', 'hash-without-seen', "'seen_sets': sorted(seen), 'n_by_set'", "'n_by_set'"),
    ('fit', 'never-fit-on-ignored', " and r['set'] not in never_fit_on", ''),
    ('fit', 'held-set-in-fit', "r['set'] != held and ", ''),
    ('fit', 'no-intercept', 'x = [1.0] + row_x(r, terms)', 'x = [0.0] + row_x(r, terms)'),
    ('fit', 'intercept-dropped', 'z = coef[0] + sum(', 'z = sum('),
    ('fit', 'arm-a2b-gated', "'A2b': ('odi3u_rate', 'burden_u', 'delta', 't90'),", "'A2b': ('odi3_rate', 'burden', 'delta', 't90'),"),
    ('fit', 'arm-a2a-gated', "'A2a': ('odi3u_rate',),", "'A2a': ('odi3_rate',),"),
    ('fit', 'fixed-a13-gated', "'A1-3': 'odi3u_rate',", "'A1-3': 'odi3_rate',"),
    ('fit', 'fixed-a0', "'A0': 'a0',", "'A0': 'odi4_rate',"),
    ('fit', 'fixed-a14', "'A1-4': 'odi4u_rate',", "'A1-4': 'odi3u_rate',"),
    ('fit', 'missing-ref-kept', "if not _num(r.get('ref')):", "if r.get('ref') is None and False:"),
    ('fit', 'negative-term-ok', 'if v < 0:', 'if False:'),
    ('fit', 'overwrite', "with open(path, 'x') as f:", "with open(path, 'w') as f:"),
    ('fit', 'plain-coef-used', "coef = [float.fromhex(c) for c in obj['coef_hex']]", "coef = [float(c) for c in obj['coef']]"),
    ('fit', 'coef-count-unchecked', "if len(coef) != len(obj['terms']) + 1:", 'if False:'),
    ('fit', 'terms-unchecked', "if obj['arm'] not in ARMS or tuple(obj['terms']) != tuple(ARMS[obj['arm']]):", "if obj['arm'] not in ARMS:"),
    ('fit', 'arm-unchecked', "if obj['arm'] not in ARMS or tuple(obj['terms']) != tuple(ARMS[obj['arm']]):",
     "if obj['arm'] in ARMS and tuple(obj['terms']) != tuple(ARMS[obj['arm']]):"),
    ('fit', 'plain-copy-unchecked', 'not isinstance(a, float) or a.hex() != b.hex() for a, b in zip(plain, coef)):', 'False for a, b in zip(plain, coef)):'),
    ('fit', 'row-set-unchecked', "if row.get('set') is not None and row['set'] in obj['seen_sets']:", 'if False:'),
    ('score', 'top-band-of-estimate', 'return bias([(e, r) for e, r in pairs if r >= edge])', 'return bias([(e, r) for e, r in pairs if e >= edge])'),
    ('score', 'top-band-strict', 'return bias([(e, r) for e, r in pairs if r >= edge])', 'return bias([(e, r) for e, r in pairs if r > edge])'),
    ('score', 'top-band-15', 'TOP_BAND = 30.0', 'TOP_BAND = 15.0'),
    ('score', 'bias-rule-signed', 'return abs(a) <= abs(b)', 'return a <= b'),
    ('score', 'bias-rule-strict', 'return abs(a) <= abs(b)', 'return abs(a) < abs(b)'),
    ('score', 'recommend-without-bias', 'if q1 and bias_ok is True:', 'if q1:'),
    ('score', 'recommend-bias-unknown', 'if q1 and bias_ok is True:', 'if q1 and bias_ok is not False:'),
    ('score', 'recommend-zero-is-yes', 'q1 = q1_low is not None and q1_low > 0', 'q1 = q1_low is not None and q1_low >= 0'),
    ('score', 'recommend-q2-zero-is-yes', 'q2 = q2_low is not None and q2_low > 0', 'q2 = q2_low is not None and q2_low >= 0'),
    ('score', 'recommend-order', "    if q1 and bias_ok is True:\n        return 'A2b'\n    if q2:\n        return 'A2a'",
     "    if q2:\n        return 'A2a'\n    if q1 and bias_ok is True:\n        return 'A2b'"),
    ('score', 'paired-one-arm', 'if a is None or b is None:\n            return None\n        return a - b', 'if a is None and b is None:\n            return None\n        return (a or 0.0) - (b or 0.0)'),
    ('score', 'level-primary-95', 'LEVEL_PRIMARY = 97.5', 'LEVEL_PRIMARY = 95.0'),
    ('score', 'band-strict', 'if x >= e:', 'if x > e:'),
    ('score', 'band-edge', 'BAND_EDGES = (5.0, 15.0, 30.0)', 'BAND_EDGES = (5.0, 15.0, 25.0)'),
    ('score', 'ties-not-shared', '== v[order[i]]:', '< v[order[i]]:'),
    ('score', 'spearman-two', 'if n < 3:', 'if n < 2:'),
    ('score', 'bias-sign', 'return sum(e - r for e, r in pairs) / len(pairs)', 'return sum(r - e for e, r in pairs) / len(pairs)'),
    ('score', 'loa-n', '/ (n - 1))', '/ n)'),
    ('score', 'loa-z', 'LOA_Z = 1.96', 'LOA_Z = 2.0'),
    ('score', 'median-even', 'else (s[k // 2 - 1] + s[k // 2]) / 2', 'else s[k // 2]'),
    ('score', 'error-signed', '_median([abs(e - r) for e, r in pairs])', '_median([(e - r) for e, r in pairs])'),
    ('score', 'kappa-observed', 'obs += abs(be - br) / (nb - 1)', 'obs += (1 if be != br else 0)'),
    ('score', 'kappa-expected', '* abs(i - j) / (nb - 1)', '* (1 if i != j else 0)'),
    ('score', 'kappa-form', 'return 1.0 - obs / exp', 'return obs / exp'),
    ('score', 'sens-strict', 'sum(1 for e in pos if e >= cut)', 'sum(1 for e in pos if e > cut)'),
    ('score', 'sens-ref-strict', 'pos = [e for e, r in pairs if r >= cut]', 'pos = [e for e, r in pairs if r > cut]'),
    ('score', 'spec-inclusive', 'sum(1 for e in neg if e < cut)', 'sum(1 for e in neg if e <= cut)'),
    ('score', 'spec-ref-inclusive', 'neg = [e for e, r in pairs if r < cut]', 'neg = [e for e, r in pairs if r <= cut]'),
    ('score', 'cut-10', 'CUT = 15.0', 'CUT = 10.0'),
    ('score', 'percentile-len', 'pos = (q / 100) * (len(s) - 1)', 'pos = (q / 100) * len(s)'),
    ('score', 'percentile-no-interp', 'return s[lo] + (s[hi] - s[lo]) * (pos - lo)', 'return s[lo]'),
    ('score', 'resample-across-sets', 'sample.append(items[rng.randrange(k)])', 'sample.append(everything[rng.randrange(len(everything))])'),
    ('score', 'resample-short', 'for _j in range(k):', 'for _j in range(k - 1):'),
    ('score', 'tail-not-halved', 'tail = (100.0 - level) / 2', 'tail = (100.0 - level)'),
    ('score', 'n-boot-200', 'N_BOOT = 2000', 'N_BOOT = 200'),
    ('score', 'seed-ignored', 'rng = random.Random(seed)', 'rng = random.Random(1)'),
    ('score', 'no-value-counted', "        if v is None:\n            none += 1", "        if v is None:\n            vals.append(0.0)"),
    ('score', 'paired-sign', '        return a - b', '        return b - a'),
    ('score', 'paired-arm', 'b = fn([(it[1], it[2]) for it in items])', 'b = fn([(it[0], it[2]) for it in items])'),
    ('score', 'rule-zero-drops', "not d['low'] > 0", "not d['low'] >= 0"),
    ('score', 'bias-rule-one-arm', 'b = top_band_bias([(it[1], it[2]) for it in items])', 'b = top_band_bias([(it[0], it[2]) for it in items])'),
    ('score', 'bias-rule-unpaired-ok', "            raise ValueError('an item without both estimates and a reference')", '            pass'),
    ('score', 'answer-zero-is-yes', "return 'yes' if low > 0 else 'no'", "return 'yes' if low >= 0 else 'no'"),
    ('score', 'answer-no-value-is-no', "        return 'no value'", "        return 'no'"),
    ('score', 'readout-bias-unknown', "'bias_condition': bias_ok is True,", "'bias_condition': bias_ok is not False,"),
    ('score', 'readout-answers-swapped', "{'q1': answer(q1_low), 'q2': answer(q2_low),", "{'q1': answer(q2_low), 'q2': answer(q1_low),"),
    ('score', 'subject-first-recording-only', 'return stat([it for sub in subjects for it in sub])', 'return stat([it for sub in subjects for it in sub[:1]])'),
    ('score', 'subject-level-ignored', 'return bootstrap(strata, stat_of_subjects, n_boot=n_boot, seed=seed, level=level)',
     'return bootstrap(strata, stat_of_subjects, n_boot=n_boot, seed=seed)'),
    ('score', 'subject-seed-ignored', 'return bootstrap(strata, stat_of_subjects, n_boot=n_boot, seed=seed, level=level)',
     'return bootstrap(strata, stat_of_subjects, n_boot=n_boot, level=level)'),
    ('score', 'rule-any', "            return 'keep'\n    return 'drop'", "            continue\n    return 'drop'"),
]

os.makedirs(work, exist_ok=True)
base = subprocess.run([sys.executable, '-I', '-B', kat_path, fit_path, score_path], capture_output=True, text=True)
print('unchanged modules: rc %d, %s' % (base.returncode, base.stdout.strip().splitlines()[0] if base.stdout.strip() else ''))
if base.returncode != 0:
    print(base.stdout[-3000:])
    print(base.stderr[-1500:])
    sys.exit(2)
bad = []
missed = []
for which, name, old, new in M:
    src = SRC[which]
    if src.count(old) != 1:
        bad.append('%s %s (found %d times)' % (which, name, src.count(old)))
        continue
    p = os.path.join(work, 'fs_mut_%s.py' % name.replace('.', '_'))
    open(p, 'w').write(src.replace(old, new))
    args = [p, score_path] if which == 'fit' else [fit_path, p]
    r = subprocess.run([sys.executable, '-I', '-B', kat_path] + args, capture_output=True, text=True)
    os.remove(p)
    if r.returncode == 0:
        missed.append('%s %s' % (which, name))
    elif not any(x.strip().startswith('FAIL') for x in r.stdout.splitlines()):      # a stopped test file is no catch
        missed.append('%s %s (NOT A CLEAN CATCH: the test file stopped with status %d and named no failed check)' % (which, name, r.returncode))
print('faults %d, caught %d, missed %d, unusable %d' % (len(M), len(M) - len(missed) - len(bad), len(missed), len(bad)))
for m in missed:
    print('  MISSED ' + m)
for b in bad:
    print('  UNUSABLE ' + b)
sys.exit(1 if (missed or bad) else 0)
