# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# gate_mut2.py -- faults put into the stamp gate of run_fit.py one at a time; each must make gate_kat2.py fail.
# Usage: python3 -I -B -u gate_mut2.py <folder of run_fit.py> <release root> <gate_kat2.py> <work dir (made new)>
# Each fault gets its own folder with a copy of every .py file of the first folder and the changed run_fit.py.
# Reads no recording and no reference.
import glob
import os
import shutil
import subprocess
import sys

est_dir, root, kat_path, work = sys.argv[1:5]
os.makedirs(work)
src = open(os.path.join(est_dir, 'run_fit.py')).read()
W = 'dra' + 'ft'
FAULTS = [
    ('no-stop-for-an-absent-tool', "    if not os.path.isfile(stamp_tool):\n        return False, 'the stamp tool is not there', None\n", ""),
    ('no-stop-for-an-absent-text', "    if not os.path.isfile(text) or os.path.getsize(text) == 0:\n",
     "    if os.path.isfile(text) and os.path.getsize(text) == 0:\n"),
    ('no-stop-for-a-text-outside-the-folder', "    if os.path.dirname(os.path.abspath(text)) != folder:\n", "    if False:\n"),
    ('no-stop-for-the-word', "    if b'%s' in data.lower():\n" % W, "    if False:\n"),
    ('the-word-in-small-letters-only', "    if b'%s' in data.lower():\n" % W, "    if b'%s' in data:\n" % W),
    ('the-word-as-a-whole-word-only', "    if b'%s' in data.lower():\n" % W, "    if b' %s.' in data.lower() or b' %s\\n' in data.lower():\n" % (W, W)),
    ('the-marker-before-the-stamp-gate', "        ok, why, sha = stamp_gate(stamp_tool, text)\n",
     "        claim_once(root, 'made-up')\n        ok, why, sha = stamp_gate(stamp_tool, text)\n"),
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
        print('  NOT CAUGHT: %s' % name)
print('faults %d, caught %d, not applied %d' % (len(FAULTS), caught, unusable))
sys.exit(0 if caught == len(FAULTS) and unusable == 0 else 1)
