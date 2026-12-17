# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# sarm_mut.py -- faults put into sarm.py one at a time; each must make sarm_kat.py fail.
# Usage: python3 -I -B sarm_mut.py <sarm.py> <fit.py> <sarm_kat.py> <work dir (made new)>
import sys, os, subprocess

src_path, fit_path, kat_path, work = sys.argv[1:5]
os.makedirs(work)
src = open(src_path).read()
FAULTS = [
    ('sleep-limit-inclusive', 'est_sleep_h < MIN_SLEEP_H', 'est_sleep_h <= MIN_SLEEP_H'),
    ('sleep-limit-1h', 'MIN_SLEEP_H = 2.0', 'MIN_SLEEP_H = 1.0'),
    ('sleep-limit-3h', 'MIN_SLEEP_H = 2.0', 'MIN_SLEEP_H = 3.0'),
    ('rate-times', 'n_events_u / est_sleep_h', 'n_events_u * est_sleep_h'),
    ('rate-two-decimals', 'to_fixed(n_events_u / est_sleep_h, 1)', 'to_fixed(n_events_u / est_sleep_h, 2)'),
    ('rate-not-rounded', 'to_fixed(n_events_u / est_sleep_h, 1)', '(n_events_u / est_sleep_h)'),
    ('half-even', 'rounding=decimal.ROUND_HALF_UP', 'rounding=decimal.ROUND_HALF_EVEN'),
    ('half-down', 'rounding=decimal.ROUND_HALF_UP', 'rounding=decimal.ROUND_HALF_DOWN'),
    ('burden-no-measured-hours', 'burden_u * (n_measured / 3600.0) / est_sleep_h', 'burden_u / est_sleep_h'),
    ('burden-no-sleep-hours', 'burden_u * (n_measured / 3600.0) / est_sleep_h', 'burden_u * (n_measured / 3600.0)'),
    ('burden-minutes', 'n_measured / 3600.0', 'n_measured / 60.0'),
    ('burden-absent-zero', 'None if burden_u is None else', '0.0 if burden_u is None else'),
    ('measured-61', 'n_measured < 60', 'n_measured < 61'),
    ('measured-59', 'n_measured < 60', 'n_measured < 59'),
    ('nan-sleep-passes', 'or not math.isfinite(est_sleep_h) ', ''),
    ('none-sleep-passes', 'est_sleep_h is None or ', ''),
    ('none-count-passes', 'n_events_u is None or ', ''),
    ('none-measured-passes', 'or n_measured is None ', ''),
    ('stager-list-short', "STAGER_FIT_SETS = ('ucd', 'isl')", "STAGER_FIT_SETS = ('ucd',)"),
    ('stager-list-long', "STAGER_FIT_SETS = ('ucd', 'isl')", "STAGER_FIT_SETS = ('ucd', 'isl', 'psga')"),
    ('fixed-reads-measured-rate', "S_FIXED = {'A1-3S': 'odi3u_s'}", "S_FIXED = {'A1-3S': 'odi3u_rate'}"),
    ('arm-reads-measured-burden', "('odi3u_s', 'burden_u_s', 'delta', 't90')", "('odi3u_s', 'burden_u', 'delta', 't90')"),
    ('arm-reads-measured-rate', "('odi3u_s', 'burden_u_s', 'delta', 't90')", "('odi3u_rate', 'burden_u_s', 'delta', 't90')"),
    ('arm-three-terms', "('odi3u_s', 'burden_u_s', 'delta', 't90')", "('odi3u_s', 'burden_u_s', 'delta')"),
    ('line-refusal-ignored', "    if rec.get('refused') is not None:\n        return None\n", ''),
    ('line-epochs-119', 'MIN_EPOCHS = 120 ', 'MIN_EPOCHS = 119 '),
    ('line-epochs-121', 'MIN_EPOCHS = 120 ', 'MIN_EPOCHS = 121 '),
    ('line-epochs-unchecked', 'if epochs < MIN_EPOCHS or valid < MIN_VALID:', 'if valid < MIN_VALID:'),
    ('line-valid-unchecked', 'if epochs < MIN_EPOCHS or valid < MIN_VALID:', 'if epochs < MIN_EPOCHS:'),
    ('line-valid-strict', 'valid < MIN_VALID:', 'valid <= MIN_VALID:'),
    ('line-valid-0.4', 'MIN_VALID = 0.5 ', 'MIN_VALID = 0.4 '),
    ('line-missing-field-ok', 'if not _number(h) or not _number(epochs) or not _number(valid):', 'if not _number(h):'),
    ('line-bool-is-number', ' and not isinstance(v, bool)', ''),
    ('line-nan-is-number', ' and math.isfinite(v)', ''),
    ('taken-arm-accepted', "if k in fit_module.ARMS and fit_module.ARMS[k] != v:", "if False:"),
    ('taken-fixed-accepted', "if k in fit_module.FIXED and fit_module.FIXED[k] != v:", "if False:"),
    ('arms-not-added', 'fit_module.ARMS[k] = v', 'pass'),
    ('fixed-not-added', 'fit_module.FIXED[k] = v', 'pass'),
]
base = subprocess.run([sys.executable, '-I', '-B', kat_path, src_path, fit_path], capture_output=True, text=True)
print('unchanged file: rc', base.returncode, base.stdout.strip().split('\n')[0])
if base.returncode != 0:
    sys.exit(2)
caught = 0
for name, old, new in FAULTS:
    if src.count(old) != 1:
        print('  NOT APPLIED (text found %d times): %s' % (src.count(old), name))
        continue
    p = os.path.join(work, 'sarm_%s.py' % name.replace('-', '_'))
    open(p, 'w').write(src.replace(old, new))
    try:
        r = subprocess.run([sys.executable, '-I', '-B', kat_path, p, fit_path], capture_output=True, text=True, timeout=120)
        rc, out = r.returncode, r.stdout
    except subprocess.TimeoutExpired:
        rc, out = 99, ''
    if rc != 0 and any(x.strip().startswith('FAILED:') for x in out.splitlines()):
        caught += 1
    elif rc != 0:
        print('  NOT A CLEAN CATCH (the test file stopped with status %d and named no failed check): %s' % (rc, name))
    else:
        print('  MISSED:', name)
print('sarm_mut: %d faults, %d caught' % (len(FAULTS), caught))
sys.exit(0 if caught == len(FAULTS) else 1)
