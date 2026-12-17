# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# gate_mut.py -- faults put into run_fit.py one at a time; each must make gate_kat.py fail.
# Usage: python3 -I -B -u gate_mut.py <folder of run_fit.py> <release root> <gate_kat.py> <work dir (made new)>
# Each fault gets its own folder with a copy of every .py file of the first folder and the changed run_fit.py.
# Reads no recording and no reference.
# A fault counts as caught only when the test file ran to its end and named a failed check. A test file that only
# stopped (an error, a time limit) is no catch: it is printed as NOT A CLEAN CATCH and the status is 1.
import glob
import os
import shutil
import subprocess
import sys

est_dir, root, kat_path, work = sys.argv[1:5]
os.makedirs(work)
src = open(os.path.join(est_dir, 'run_fit.py')).read()
FAULTS = [
    ('main-without-stamp-gate', "        ok, why, sha = stamp_gate(stamp_tool, text)\n", "        ok, why, sha = True, 'made-up', 'made-up'\n"),
    ('main-without-stager-gate', "        ok, why_s = stager_gate(sleep_head)\n", "        ok, why_s = True, ''\n"),
    ('main-without-table-gate', "        ok, why_t = table_gate(root)\n", "        ok, why_t = True, ''\n"),
    ('main-without-out-dir-check', "        if os.path.exists(out):\n            print('stop: the out dir exists')\n",
     "        if False:\n            print('stop: the out dir exists')\n"),
    ('main-without-sleep-file-check', "        if not os.path.isfile(sleep_path):\n", "        if False:\n"),
    ('main-without-marker', "        if not claim_once(root, 'pre-statement sha256 %s' % sha):\n", "        if False:\n"),
    ('header-on-any-line', "        if k == 0 and j.get('header') is True:\n            header = j\n            continue\n        if k == 0 or 'header' in j:\n",
     "        if j.get('header') is True:\n            header = j\n            continue\n        if False:\n"),
    ('second-header-forgiven', "    return out, (None if bad else header)\n", "    return out, header\n"),
    ('stager-gate-open', "    if not isinstance(got, dict) or got != STAGER_SHA256:\n", "    if not isinstance(got, dict):\n"),
    ('empty-text-passes', "    if not os.path.isfile(text) or os.path.getsize(text) == 0:\n", "    if not os.path.isfile(text):\n"),
]


def kat(folder, w):
    try:
        r = subprocess.run([sys.executable, '-I', '-B', kat_path, folder, root, w], capture_output=True, text=True, timeout=1500)
        return r.returncode, r.stdout
    except subprocess.TimeoutExpired:
        return 99, ''


rc, out = kat(est_dir, os.path.join(work, 'base'))
print('unchanged file: rc', rc, out.strip().split('\n')[0] if out.strip() else '')
if rc != 0:
    print(out[-2000:])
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
    for f in glob.glob(os.path.join(est_dir, '*.py')):
        shutil.copy(f, d)
    open(os.path.join(d, 'run_fit.py'), 'w').write(src.replace(old, new))
    rc, out = kat(d, os.path.join(d, 'w'))
    failed = [x.strip() for x in out.splitlines() if x.strip().startswith('FAILED:')]
    if rc != 0 and failed:
        caught += 1
        print('  caught: %s (%d checks failed; first: %s)' % (name, len(failed), failed[0][8:110]))
    elif rc != 0:
        print('  NOT A CLEAN CATCH: %s (the test file stopped with status %d and named no failed check)' % (name, rc))
    else:
        print('  MISSED: %s' % name)
print('gate_mut: %d faults, %d caught, %d not applied' % (len(FAULTS), caught, unusable))
sys.exit(0 if caught == len(FAULTS) and unusable == 0 else 1)
