# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# gate_kat.py -- the start gate of run_fit.py against the REAL stamp tool and the real files of the repository.
# Usage: python3 -I -B gate_kat.py <folder of run_fit.py> <release root> <work dir (made new)>
# Reads no recording and no reference. The real mode of `main` is called only with a study root that is not there, or
# with a made-up study root in the work dir (made-up tables, a marker of a started run):
# each such call must stop at the gate that the check names, with the words of that gate.
import contextlib
import hashlib
import io
import json
import os
import shutil
import sys

est_dir, root, work = sys.argv[1:4]
sys.path.insert(0, est_dir)
import run_fit as R      # noqa: E402

os.makedirs(work)
n_ok = 0
bad = []


def ck(name, cond):
    global n_ok
    if cond:
        n_ok += 1
    else:
        bad.append(name)


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


pre = os.path.join(root, 'pre-statements')
tool = os.path.join(pre, 'stamp.py')
ck('the pinned hash is that of the stamp tool of the repository', sha(tool) == R.STAMP_TOOL_SHA256)
ck('the pinned hashes are those of the four files of the stager',
   {f: sha(os.path.join(root, f)) for f in R.STAGER_SHA256} == R.STAGER_SHA256 and len(R.STAGER_SHA256) == 4)

# a stamped text of the repository that does not hold the word of an unfinished text
listed = {}
for line in open(os.path.join(pre, R.LIST_NAME), encoding='utf-8'):
    parts = line.split()
    if len(parts) == 2 and not line.startswith('#'):
        listed[parts[1]] = parts[0]
clean = sorted(n for n in listed if os.path.isfile(os.path.join(pre, n)) and b'draft' not in open(os.path.join(pre, n), 'rb').read().lower())
ck('the repository holds a stamped text to try the gate on', len(clean) > 0)
if clean:
    name = clean[0]
    text = os.path.join(pre, name)
    got = R.stamp_gate(tool, text)
    ck('the real stamp tool verifies a stamped text of the repository: the gate opens', got == (True, 'the stamp tool verifies the text', listed[name]))
    # a copy of the folder: the same tool, the same proofs, the text changed by one byte and listed with its new hash
    c1 = os.path.join(work, 'changed')
    shutil.copytree(pre, c1)
    open(os.path.join(c1, name), 'ab').write(b'\n')
    new_hash = sha(os.path.join(c1, name))
    lines = open(os.path.join(c1, R.LIST_NAME), encoding='utf-8').read().split('\n')
    lines = [('%s  %s' % (new_hash, name)) if ln.split()[1:2] == [name] else ln for ln in lines]
    open(os.path.join(c1, R.LIST_NAME), 'w', encoding='utf-8').write('\n'.join(lines))
    got = R.stamp_gate(os.path.join(c1, 'stamp.py'), os.path.join(c1, name))
    ck('a changed text, listed with its new hash: the real stamp tool does not verify it, the gate stays shut',
       got[0] is False and got[1].startswith('the stamp tool does not verify the text'))
    # a text that was never stamped, listed by hand
    c2 = os.path.join(work, 'unstamped')
    shutil.copytree(pre, c2)
    open(os.path.join(c2, 'made-up.md'), 'w').write('# A made-up text\n\nNever stamped.\n')
    open(os.path.join(c2, R.LIST_NAME), 'a', encoding='utf-8').write('%s  made-up.md\n' % sha(os.path.join(c2, 'made-up.md')))
    got = R.stamp_gate(os.path.join(c2, 'stamp.py'), os.path.join(c2, 'made-up.md'))
    ck('a text with no stamp, listed by hand: the gate stays shut', got[0] is False and got[1].startswith('the stamp tool does not verify the text'))
    # a stub in place of the stamp tool, in a folder with a listed text
    c3 = os.path.join(work, 'stub')
    os.makedirs(c3)
    open(os.path.join(c3, 'stamp.py'), 'w').write("print('stamp: 2 stamps of 1 files checked')\nprint('stamp: all checks hold')\n")
    open(os.path.join(c3, 'made-up.md'), 'w').write('# A made-up text\n\nNever stamped.\n')
    open(os.path.join(c3, R.LIST_NAME), 'w').write('%s  made-up.md\n' % sha(os.path.join(c3, 'made-up.md')))
    got = R.stamp_gate(os.path.join(c3, 'stamp.py'), os.path.join(c3, 'made-up.md'))
    ck('a stub that says yes in place of the stamp tool: the gate stays shut', got[:2] == (False, 'the stamp tool is not the pinned file of the repository'))
    # the real stamp tool with one more byte
    c4 = os.path.join(work, 'tool-changed')
    shutil.copytree(pre, c4)
    open(os.path.join(c4, 'stamp.py'), 'ab').write(b'\n')
    got = R.stamp_gate(os.path.join(c4, 'stamp.py'), os.path.join(c4, name))
    ck('the stamp tool with one more byte: the gate stays shut', got[:2] == (False, 'the stamp tool is not the pinned file of the repository'))
    # an empty text
    open(os.path.join(c2, 'empty.md'), 'w').close()
    got = R.stamp_gate(os.path.join(c2, 'stamp.py'), os.path.join(c2, 'empty.md'))
    ck('an empty text: the gate stays shut', got[:2] == (False, 'the text is not there'))

    # `main` in the real mode. The sleep-hours file is there and its header is right, so the stamp gate is the only
    # gate that can give the words that these checks want; the study root is not there, so nothing can start.
    sleep_ok = os.path.join(work, 'sleep-ok.jsonl')
    with open(sleep_ok, 'w') as f:
        f.write(json.dumps({'header': True, 'hashes': R.STAGER_SHA256, 'node': 'v0'}) + '\n')
        f.write(json.dumps({'name': 'made-up__a-1.json', 'est_sleep_h': 5.0, 'scored_epochs': 900, 'epochs': 960, 'valid': 0.9}) + '\n')

    def real(tool_path, text_path, sleep_path, study_root=None, out=None):
        buf = io.StringIO()
        out = os.path.join(work, 'out') if out is None else out
        study_root = os.path.join(work, 'no-root') if study_root is None else study_root
        try:
            with contextlib.redirect_stdout(buf):
                rc = R.main(['run_fit.py', 'real', study_root, out, tool_path, text_path, sleep_path])
        except Exception as e:      # a gate that is not there lets `main` go on to a step that cannot work here
            return 99, 'error: %s' % type(e).__name__, os.path.exists(out)
        return rc, buf.getvalue().strip(), os.path.exists(out)

    ck('main, real mode, a stub in place of the stamp tool: stops at the stamp gate (status 2, its words, no out dir)',
       real(os.path.join(c3, 'stamp.py'), os.path.join(c3, 'made-up.md'), sleep_ok)
       == (2, 'stop: the stamp tool is not the pinned file of the repository', False))
    got = real(os.path.join(c2, 'stamp.py'), os.path.join(c2, 'made-up.md'), sleep_ok)
    ck('main, real mode, the real stamp tool and a text with no stamp: stops at the stamp gate',
       got[0] == 2 and got[1].startswith('stop: the stamp tool does not verify the text') and got[2] is False)
    ck('main, real mode, a stamped text and no sleep-hours file: stops there',
       real(tool, text, os.path.join(work, 'no-sleep.jsonl')) == (2, 'stop: the sleep-hours file is not there', False))
    sleep_two = os.path.join(work, 'sleep-late-header.jsonl')
    with open(sleep_two, 'w') as f:
        f.write(json.dumps({'name': 'made-up__a-1.json', 'est_sleep_h': 5.0, 'scored_epochs': 900, 'epochs': 960, 'valid': 0.9}) + '\n')
        f.write(json.dumps({'header': True, 'hashes': R.STAGER_SHA256, 'node': 'v0'}) + '\n')
    ck('main, real mode, a stamped text and a sleep-hours file with its header on the second line: stops at the stager gate',
       real(tool, text, sleep_two) == (2, 'stop: the sleep-hours file does not name the pinned files of the stager', False))
    ck('main, real mode, a stamped text and a right sleep-hours file, no study root: stops at the table gate',
       real(tool, text, sleep_ok) == (2, 'stop: no reference table in %s' % R.TABLES[0][0], False))
    # an out dir that exists: the stop after the stamp gate. The dir is made here and must stay empty.
    out_there = os.path.join(work, 'out-there')
    os.makedirs(out_there)
    ck('main, real mode, a stamped text and an out dir that exists: stops there, and writes nothing into it',
       real(tool, text, sleep_ok, out=out_there) == (2, 'stop: the out dir exists', True) and os.listdir(out_there) == [])
    # the one-shot marker. A made-up study root with made-up tables; for these calls only, the pinned table hashes are
    # those of the made-up tables, so that `main` gets past the table gate and reaches the marker. No recording is there.
    made_root = os.path.join(work, 'made-up-root')
    made_pins = {}
    for folder, table in R.TABLES:
        os.makedirs(os.path.join(made_root, folder))
        open(os.path.join(made_root, folder, table), 'w').write('made-up table of %s\n' % folder)
        made_pins[folder] = sha(os.path.join(made_root, folder, table))
    ck('main, real mode, a made-up study root with other tables than the pinned ones: stops at the table gate',
       real(tool, text, sleep_ok, study_root=made_root)
       == (2, 'stop: the reference table of %s is not the pinned one' % R.TABLES[0][0], False)
       and not os.path.exists(os.path.join(made_root, R.MARKER)))
    marker = os.path.join(made_root, R.MARKER)
    open(marker, 'w').write('made-up marker\n')
    real_pins = R.TABLE_SHA256
    R.TABLE_SHA256 = made_pins
    try:
        got = real(tool, text, sleep_ok, study_root=made_root)
    finally:
        R.TABLE_SHA256 = real_pins
    ck('main, real mode, past the table gate with a marker of a started run in the study root: stops at the marker',
       got == (2, 'stop: a fit-side run was started before (marker file %s in the study root)' % R.MARKER, False))
    ck('the marker of the started run is not changed by that call', open(marker).read() == 'made-up marker\n')
    ck('the pinned table hashes of the runner are the real ones again', R.TABLE_SHA256 is real_pins and R.TABLE_SHA256 != made_pins)

# the header of a sleep-hours file: the first line, and the only header
HEAD = json.dumps({'header': True, 'hashes': R.STAGER_SHA256, 'node': 'v0'})
LINE = json.dumps({'name': 'made-up__a-1.json', 'est_sleep_h': 5.0, 'scored_epochs': 900, 'epochs': 960, 'valid': 0.9})
OTHER = dict(R.STAGER_SHA256)
OTHER[sorted(OTHER)[0]] = '0' * 64


def sleep_file(tag, lines):
    p = os.path.join(work, 'sleep-%s.jsonl' % tag)
    open(p, 'w').write(''.join(x + '\n' for x in lines))
    try:
        got, head = R.load_sleep(p)
    except Exception as e:      # an error of the reader is a value: the check that asked then fails with its name
        return 'raised %s' % type(e).__name__, None
    return R.stager_gate(head)[0], got


ok_, rows_ = sleep_file('a', [HEAD, LINE])
ck('sleep-hours file, the header first: the stager gate opens and the line is read', ok_ is True and rows_ == {'made-up__a-1': 5.0})
ck('sleep-hours file, the header on the second line: refused', sleep_file('b', [LINE, HEAD])[0] is False)
ck('sleep-hours file, an empty first line and then the header: refused', sleep_file('c', ['', HEAD, LINE])[0] is False)
ck('sleep-hours file, two headers: refused', sleep_file('d', [HEAD, LINE, HEAD])[0] is False)
ck('sleep-hours file, a second header with other hashes: refused',
   sleep_file('e', [HEAD, LINE, json.dumps({'header': True, 'hashes': OTHER})])[0] is False)
ck('sleep-hours file, no header: refused', sleep_file('f', [LINE])[0] is False)
ck('sleep-hours file, no line at all: refused', sleep_file('g', [])[0] is False)
ck('sleep-hours file, the header with one other hash: refused', sleep_file('h', [json.dumps({'header': True, 'hashes': OTHER}), LINE])[0] is False)
ck('sleep-hours file, a first line that says header with another value than true: refused',
   sleep_file('i', [json.dumps({'header': 1, 'hashes': R.STAGER_SHA256}), LINE])[0] is False)

# the header of a sleep-hours file made by the wrapper, if one is given
if len(sys.argv) > 4:
    head = json.loads(open(sys.argv[4]).readline())
    ck('the header of the sleep-hours file passes the stager gate', R.stager_gate(head)[0] is True)
if len(sys.argv) > 5:
    ck('the reference tables of the study root are the pinned ones', R.table_gate(sys.argv[5])[0] is True)
    ck('no marker of a started run in the study root', not os.path.exists(os.path.join(sys.argv[5], R.MARKER)))

print('gate_kat: %d checks pass, %d fail' % (n_ok, len(bad)))
for b in bad:
    print('  FAILED:', b)
sys.exit(1 if bad else 0)
