#!/usr/bin/env python3
# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""est_mut.py -- faults put into est.py one at a time; the known-answer test must fail for each.
Usage: python3 -I -B est_mut.py <est.py> <est_kat.py> <work dir>   (exit 0 = every fault caught)"""
import os
import subprocess
import sys

src_path, kat_path, work = sys.argv[1], sys.argv[2], sys.argv[3]
src = open(src_path).read()

M = [
    ('entry-strict', 'if v <= b - drop:', 'if v < b - drop:'),
    ('close-inclusive', 'if v > b - drop:', 'if v >= b - drop:'),
    ('length-strict', 'if dur < min_sec:', 'if dur <= min_sec:'),
    ('missing-counted', 'dur = end_raw - start - miss', 'dur = end_raw - start'),
    ('min-sec-9', 'MIN_SEC = 10 ', 'MIN_SEC = 9 '),
    ('min-sec-11', 'MIN_SEC = 10 ', 'MIN_SEC = 11 '),
    ('centile-50', 'PCT = 90 ', 'PCT = 50 '),
    ('centile-95', 'PCT = 90 ', 'PCT = 95 '),
    ('window-299', '\nWIN = 300 ', '\nWIN = 299 '),
    ('window-301', '\nWIN = 300 ', '\nWIN = 301 '),
    ('fill-59', 'MIN_FILL = 60 ', 'MIN_FILL = 59 '),
    ('fill-61', 'MIN_FILL = 60 ', 'MIN_FILL = 61 '),
    ('fill-at-start', 'cnt > 0 and nul > 0 and i > win and cnt < MIN_FILL', 'cnt > 0 and nul > 0 and cnt < MIN_FILL'),
    ('fall-2.5', 'FALL_RATE_MAX = 1.5', 'FALL_RATE_MAX = 2.5'),
    ('fall-0.5', 'FALL_RATE_MAX = 1.5', 'FALL_RATE_MAX = 0.5'),
    ('pulse-floor-0.45', 'PULSE_VALID_FLOOR = 0.5', 'PULSE_VALID_FLOOR = 0.45'),
    ('pulse-floor-inclusive', 'pulse_valid < PULSE_VALID_FLOOR', 'pulse_valid <= PULSE_VALID_FLOOR'),
    ('edge-41', 'EDGE_PULSE_DROP = 40', 'EDGE_PULSE_DROP = 41'),
    ('edge-strict', '>= EDGE_PULSE_DROP', '> EDGE_PULSE_DROP'),
    ('edge-before-at-onset', 'p_before = p[max(0, onset - 2)]', 'p_before = p[max(0, onset)]'),
    ('fall-from-onset-2', 'a = max(1, onset - 3)', 'a = max(1, onset - 2)'),
    ('fall-from-onset-4', 'a = max(1, onset - 3)', 'a = max(1, onset - 4)'),
    ('gate-win-9', 'GATE_WIN = 10', 'GATE_WIN = 9'),
    ('gate-win-11', 'GATE_WIN = 10', 'GATE_WIN = 11'),
    ('gate-hi', 'hi = min(n_p - 1, end + GATE_WIN)', 'hi = min(n_p - 1, end)'),
    ('gate-lo', 'lo = max(0, onset - GATE_WIN)', 'lo = max(0, onset)'),
    ('pulse-band', 'PULSE_MIN, PULSE_MAX = 30, 220', 'PULSE_MIN, PULSE_MAX = 0, 220'),
    ('min-measured-61', 'ODI_MIN_MEASURED = 60', 'ODI_MIN_MEASURED = 61'),
    ('min-measured-59', 'ODI_MIN_MEASURED = 60', 'ODI_MIN_MEASURED = 59'),
    ('a0-constant', 'A0_CONSTANT = 1.1', 'A0_CONSTANT = 1.0'),
    ('round-half-even', 'rounding=ROUND_HALF_UP', "rounding='ROUND_HALF_EVEN'"),
    ('value-round-even', 'return int(math.floor(v + 0.5))', 'return int(round(v))'),
    ('range-49', 'SPO2_MIN, SPO2_MAX = 50, 100', 'SPO2_MIN, SPO2_MAX = 49, 100'),
    ('range-101', 'SPO2_MIN, SPO2_MAX = 50, 100', 'SPO2_MIN, SPO2_MAX = 50, 101'),
    ('no-gate', 'ev = [e for e in ev_all if not is_artifact(e, p, s)]', 'ev = ev_all'),
    ('end-not-clamped', "'end': min(n - 1, end_raw)", "'end': end_raw"),
    ('no-flush', '    if in_ev:\n        push(n)', '    if in_ev:\n        pass'),
    ('nadir-last', 'if v < nadir:', 'if v <= nadir:'),
    ('rate-base', 'max(n_measured / 3600, 0.01)', 'max(n_measured / 3000, 0.01)'),
    ('burden-no-clamp', 'if d > 0:\n                tot += d', 'tot += d'),
    ('burden-unjudged', 'if s[i] is None or bl[i] is None:', 'if s[i] is None:'),
    ('burden-unit', '(tot / 60)', '(tot / 30)'),
    ('burden-4', "d['odi3_events'], d['n_measured'])", "d['odi4_events'], d['n_measured'])"),
    ('delta-min-5', 'block=12, min_meas=6', 'block=12, min_meas=5'),
    ('delta-block-10', 'block=12, min_meas=6', 'block=10, min_meas=6'),
    ('delta-bridge', 'if j + 1 in means:', 'if j + 2 in means:'),
    ('delta-signed', 'tot += abs(means[j + 1] - means[j])', 'tot += means[j + 1] - means[j]'),
    ('t90-inclusive', 'if v < 90)', 'if v <= 90)'),
    ('rise-open-7', 'open_at=6', 'open_at=7'),
    ('rise-open-strict', 'if v >= ref + open_at:', 'if v > ref + open_at:'),
    ('rise-close-2', 'close_at=3', 'close_at=2'),
    ('rise-close-4', 'close_at=3', 'close_at=4'),
    ('rise-close-inclusive', 'v < ref_held + close_at', 'v <= ref_held + close_at'),
    ('rise-len-4', 'min_len=3', 'min_len=4'),
    ('rise-smooth-7', 'smooth=5', 'smooth=7'),
    ('rise-hours', 'min_hours=2.0', 'min_hours=1.0'),
    ('rise-ref-win', 'ref_win=120', 'ref_win=10'),
    ('ungated-rate-gated', "out[key + 'u_rate'] = _rate(len(ev_all), n_meas)", "out[key + 'u_rate'] = _rate(len(ev), n_meas)"),
    ('ungated-rate-short', "            out[key + 'u_rate'] = None", "            out[key + 'u_rate'] = 0.0"),
    ('ungated-list-gated', "out[key + '_all'] = ev_all", "out[key + '_all'] = ev"),
    ('burden-u-gated', "d['odi3_all'], d['n_measured'])", "d['odi3_events'], d['n_measured'])"),
    ('burden-u-4', "d['odi3_all'], d['n_measured'])", "d['odi4_all'], d['n_measured'])"),
    ('empty-pulse-no-gate', "    if len(pulse) == 0:\n        pulse = [None] * len(spo2)\n    if len(pulse) != len(spo2):",
     "    if len(pulse) != len(spo2) and len(pulse) != 0:"),
    ('pulse-length-unchecked', "        raise ValueError('the pulse series and the saturation series differ in length')", '        pass'),
    ('delta-tail-block', 'while i + block <= n:', 'while i < n:'),
    ('rise-no-flush', '    if in_rise and n - start >= min_len:\n        count += 1', '    if in_rise and n - start >= min_len:\n        pass'),
    ('rise-flush-any', 'if in_rise and n - start >= min_len:', 'if in_rise:'),
    ('rise-smooth-2', 'if len(vals) >= 3:\n            sm[i] = _median(vals)', 'if len(vals) >= 2:\n            sm[i] = _median(vals)'),
    ('rise-band-29', 'q = [v if (v is not None and PULSE_MIN <= v <= PULSE_MAX) else None for v in p]',
     'q = [v if (v is not None and PULSE_MIN - 1 <= v <= PULSE_MAX) else None for v in p]'),
    ('median-even-low', 'return v[k // 2] if k % 2 else (v[k // 2 - 1] + v[k // 2]) / 2', 'return v[k // 2] if k % 2 else v[k // 2 - 1]'),
    ('pulse-round-floor', '            p.append(_round_half_up(float(v)))', '            p.append(int(math.floor(float(v))))'),
]

os.makedirs(work, exist_ok=True)
base = subprocess.run([sys.executable, '-I', '-B', kat_path, src_path], capture_output=True, text=True)
print('unchanged module: rc %d, %s' % (base.returncode, base.stdout.strip().splitlines()[0] if base.stdout.strip() else ''))
if base.returncode != 0:
    print(base.stdout[-3000:])
    print(base.stderr[-1500:])
    sys.exit(2)
bad = []
missed = []
for name, old, new in M:
    if src.count(old) != 1:
        bad.append('%s (found %d times)' % (name, src.count(old)))
        continue
    p = os.path.join(work, 'est_mut_%s.py' % name.replace('.', '_'))
    open(p, 'w').write(src.replace(old, new))
    r = subprocess.run([sys.executable, '-I', '-B', kat_path, p], capture_output=True, text=True)
    os.remove(p)
    if r.returncode == 0:
        missed.append(name)
    elif not any(x.strip().startswith('FAIL') for x in r.stdout.splitlines()):      # a stopped test file is no catch
        missed.append('%s (NOT A CLEAN CATCH: the test file stopped with status %d and named no failed check)' % (name, r.returncode))
print('faults %d, caught %d, missed %d, unusable %d' % (len(M), len(M) - len(missed) - len(bad), len(missed), len(bad)))
for m in missed:
    print('  MISSED ' + m)
for b in bad:
    print('  UNUSABLE ' + b)
sys.exit(1 if (missed or bad) else 0)
