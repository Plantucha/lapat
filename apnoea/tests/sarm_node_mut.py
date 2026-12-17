# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# sarm_node_mut.py -- faults put into sarm.mjs one at a time; each must make sarm_node_kat.py fail.
# Usage: python3 -I -B -u sarm_node_mut.py <sarm.mjs> <release root> <sarm_node_kat.py> <work dir (made new)>
import os
import shutil
import subprocess
import sys

src_path, root, kat_path, work = sys.argv[1:5]
os.makedirs(work)
src = open(src_path).read()
FAULTS = [
    ('divisor-61', 'q.asleep / 60', 'q.asleep / 61'),
    ('hours-are-minutes', 'q.asleep / 60', 'q.asleep'),
    ('sat-low-51', 'grid(s, 50, 100)', 'grid(s, 51, 100)'),
    ('sat-low-49', 'grid(s, 50, 100)', 'grid(s, 49, 100)'),
    ('sat-high-99', 'grid(s, 50, 100)', 'grid(s, 50, 99)'),
    ('sat-high-101', 'grid(s, 50, 100)', 'grid(s, 50, 101)'),
    ('pulse-low-31', 'grid(p, 30, 200)', 'grid(p, 31, 200)'),
    ('pulse-low-29', 'grid(p, 30, 200)', 'grid(p, 29, 200)'),
    ('pulse-high-199', 'grid(p, 30, 200)', 'grid(p, 30, 199)'),
    ('pulse-high-201', 'grid(p, 30, 200)', 'grid(p, 30, 201)'),
    ('pulse-high-220', 'grid(p, 30, 200)', 'grid(p, 30, 220)'),
    ('pulse-high-210', 'grid(p, 30, 200)', 'grid(p, 30, 210)'),
    ('non-number-is-missing', "if (typeof x !== 'number') throw new Error('wrapper: a value that is no number and not missing');",
     "if (typeof x !== 'number') continue;"),
    ('true-is-a-number', "if (typeof x !== 'number') throw", "if (typeof x !== 'number' && typeof x !== 'boolean') throw"),
    ('text-is-a-number', "if (typeof x !== 'number') throw", "if (typeof x !== 'number' && typeof x !== 'string') throw"),
    ('list-is-missing', "if (typeof x !== 'number') throw", "if (typeof x !== 'number' && typeof x !== 'object') throw"),
    ('grid-low-strict', 'r >= lo', 'r > lo'),
    ('grid-high-strict', 'r <= hi', 'r < hi'),
    ('pulse-dropped', 'const pulse = none ? new Float64Array(s.length).fill(NaN) : grid(p, 30, 200);', 'const pulse = new Float64Array(s.length).fill(NaN);'),
    ('no-pulse-is-no-object', 'const pulse = none ? new Float64Array(s.length).fill(NaN) : grid(p, 30, 200);', 'const pulse = none ? null : grid(p, 30, 200);'),
    ('one-value-pulse-is-no-pulse', '(Array.isArray(p) && p.length === 0)', '(Array.isArray(p) && p.length <= 1)'),
    ('no-rounding', 'const r = Math.floor(x + 0.5);', 'const r = x;'),
    ('rounding-down', 'const r = Math.floor(x + 0.5);', 'const r = Math.floor(x);'),
    ('half-goes-down', 'const r = Math.floor(x + 0.5);', 'const r = Math.ceil(x - 0.5);'),
    ('limit-before-rounding', 'if (r >= lo && r <= hi) d[i] = r;', 'if (x >= lo && x <= hi) d[i] = r;'),
    ('value-stored-as-it-is', 'if (r >= lo && r <= hi) d[i] = r;', 'if (r >= lo && r <= hi) d[i] = x;'),
    ('scored-epochs-wrong', 'scored_epochs: q.scored', 'scored_epochs: q.scored + 1'),
    ('sat-sum-wrong', 'sat_sum: total(spo2)', 'sat_sum: total(spo2) + 1'),
    ('pulse-sum-wrong', 'pulse_sum: total(pulse)', 'pulse_sum: total(pulse) + 1'),
    ('pin-unchecked', 'if (hashes[f] !== PINNED[f]) {', 'if (false) {'),
    ('pin-status-0', 'process.exit(3);', 'process.exit(0);'),
    ('length-unchecked', 'p.length !== s.length', 'false'),
    ('hour-unchecked', 'if (s.length < MIN_SECONDS)', 'if (false)'),
    ('hour-3599', 'MIN_SECONDS = 3600;', 'MIN_SECONDS = 3599;'),
    ('hour-3601', 'MIN_SECONDS = 3600;', 'MIN_SECONDS = 3601;'),
    ('valid-unchecked', 'if (valid < MIN_VALID)', 'if (false)'),
    ('valid-inclusive', 'if (valid < MIN_VALID)', 'if (valid <= MIN_VALID)'),
    ('valid-0.3', 'MIN_VALID = 0.5;', 'MIN_VALID = 0.3;'),
    ('overwrite', "fs.openSync(outFile, 'wx')", "fs.openSync(outFile, 'w')"),
    ('refusal-gives-zero', 'rec.est_sleep_h = null;', 'rec.est_sleep_h = 0;'),
    ('header-without-hashes', 'JSON.stringify({ header: true, hashes, node: process.version })', 'JSON.stringify({ header: true, node: process.version })'),
    ('header-without-runtime', 'JSON.stringify({ header: true, hashes, node: process.version })', 'JSON.stringify({ header: true, hashes })'),
]
base = subprocess.run([sys.executable, '-I', '-B', kat_path, src_path, root, os.path.join(work, 'base')], capture_output=True, text=True)
print('unchanged file: rc', base.returncode, base.stdout.strip().split('\n')[0])
if base.returncode != 0:
    print(base.stdout[-2000:])
    print(base.stderr[-1000:])
    sys.exit(2)
caught = 0
unusable = 0
for name, old, new in FAULTS:
    if src.count(old) != 1:
        print('  NOT APPLIED (text found %d times): %s' % (src.count(old), name))
        unusable += 1
        continue
    d = os.path.join(work, name)
    os.makedirs(d)
    p = os.path.join(d, 'sarm.mjs')
    open(p, 'w').write(src.replace(old, new))
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(src_path)), 'sarm_sum.py'), d)   # the test runs it beside the wrapper
    try:
        r = subprocess.run([sys.executable, '-I', '-B', kat_path, p, root, os.path.join(d, 'w')], capture_output=True, text=True, timeout=1500)
        rc, out = r.returncode, r.stdout
    except subprocess.TimeoutExpired:
        rc, out = 99, ''
    failed = [x.strip() for x in out.splitlines() if x.strip().startswith('FAILED:')]
    if rc != 0 and failed:
        caught += 1
        print('  caught: %s (%d checks failed; first: %s)' % (name, len(failed), failed[0][8:110]))
    elif rc != 0:
        print('  NOT A CLEAN CATCH: %s (the test file stopped with status %d and named no failed check)' % (name, rc))
    else:
        print('  MISSED: %s' % name)
print('sarm_node_mut: %d faults, %d caught, %d not applied' % (len(FAULTS), caught, unusable))
sys.exit(0 if caught == len(FAULTS) and unusable == 0 else 1)
