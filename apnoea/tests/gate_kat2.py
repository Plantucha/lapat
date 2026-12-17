# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# gate_kat2.py -- the stops INSIDE the stamp gate of run_fit.py that gate_kat.py does not reach: a stamp tool that is
# not there, a text that is not there, a text outside the folder of the stamp tool, a text with the word of an
# unfinished text. Written after the fifth review (its minor point 1). Uses the REAL stamp tool of the repository.
# Usage: python3 -I -B gate_kat2.py <folder of run_fit.py> <release root> <work dir (made new)>
# Reads no recording and no reference. The real mode of `main` is called only with a made-up study root that is empty.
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


def gate(tool_path, text_path):
    """The gate; an error inside it is a failed check, not a stop of this file."""
    try:
        return R.stamp_gate(tool_path, text_path)
    except Exception as e:                                   # noqa: BLE001
        return ('raised', type(e).__name__, None)


pre = os.path.join(root, 'pre-statements')
tool = os.path.join(pre, 'stamp.py')
listed = {}
for line in open(os.path.join(pre, R.LIST_NAME), encoding='utf-8'):
    parts = line.split()
    if len(parts) == 2 and not line.startswith('#'):
        listed[parts[1]] = parts[0]
WORD = b'dra' + b'ft'
clean = sorted(n for n in listed if os.path.isfile(os.path.join(pre, n)) and WORD not in open(os.path.join(pre, n), 'rb').read().lower())
ck('the repository holds a stamped text to try the gate on', len(clean) > 0)
if clean:
    name = clean[0]
    text = os.path.join(pre, name)
    ck('the gate opens for that stamped text (so each stop below is the stop that the check names)',
       gate(tool, text) == (True, 'the stamp tool verifies the text', listed[name]))

    # 1. no stamp tool
    ck('a stamp tool that is not there: the gate stays shut',
       gate(os.path.join(work, 'no-such-folder', 'stamp.py'), text) == (False, 'the stamp tool is not there', None))
    ck('a folder in place of the stamp tool: the gate stays shut', gate(pre, text) == (False, 'the stamp tool is not there', None))

    # 2. no text
    ck('a text that is not there: the gate stays shut',
       gate(tool, os.path.join(pre, 'no-such-text.md')) == (False, 'the text is not there', None))
    ck('a folder in place of the text: the gate stays shut', gate(tool, pre) == (False, 'the text is not there', None))

    # 3. a stamped text, same bytes, same name, with its proofs beside it, but not in the folder of the stamp tool
    c1 = os.path.join(work, 'outside')
    shutil.copytree(pre, c1)
    ck('the copy of the stamped text has the same bytes', sha(os.path.join(c1, name)) == listed[name])
    ck('a stamped text outside the folder of the stamp tool: the gate stays shut',
       gate(tool, os.path.join(c1, name)) == (False, 'the text is not in the folder of the stamp tool', None))

    # 4. the word of an unfinished text, in a text that the list names with its hash
    c2 = os.path.join(work, 'word')
    shutil.copytree(pre, c2)
    tool2 = os.path.join(c2, 'stamp.py')
    ck('the stamp tool of the copy is the pinned file', sha(tool2) == R.STAMP_TOOL_SHA256)
    forms = [('small letters', b'This is a ' + WORD + b'.'), ('capitals', b'This is a ' + WORD.upper() + b'.'),
             ('mixed letters', b'This is a ' + WORD.capitalize() + b'.'), ('inside a longer word', b'This was re' + WORD + b'ed.'),
             ('the last bytes of the file', b'Not final: ' + WORD), ('the first bytes of the file', None)]
    last = None
    for k, (label, body) in enumerate(forms):
        fn = 'made-up-%d.md' % k
        p = os.path.join(c2, fn)
        data = (WORD + b' of a made-up text\n') if body is None else (b'# A made-up text\n\n' + body + (b'' if label.startswith('the last') else b'\n'))
        open(p, 'wb').write(data)
        open(os.path.join(c2, R.LIST_NAME), 'a', encoding='utf-8').write('%s  %s\n' % (sha(p), fn))
        ck('the word of an unfinished text, %s: the gate stays shut with the words of that stop' % label,
           gate(tool2, p) == (False, 'the text is a draft', sha(p)))
        last = p
    # the same text without the word gets past that stop (it has no stamp, so the gate stays shut at the stamp tool)
    p = os.path.join(c2, 'made-up-clean.md')
    open(p, 'wb').write(b'# A made-up text\n\nThis is final.\n')
    open(os.path.join(c2, R.LIST_NAME), 'a', encoding='utf-8').write('%s  made-up-clean.md\n' % sha(p))
    got = gate(tool2, p)
    ck('the same made-up text without the word gets past that stop', got[0] is False and str(got[1]).startswith('the stamp tool does not verify the text'))

    # `main` in the real mode, with a made-up study root that is there and empty: it must stop at the stamp gate with
    # these words, and it must write nothing into that root (the marker of a started run is written after the gates)
    sleep_ok = os.path.join(work, 'sleep-ok.jsonl')
    with open(sleep_ok, 'w') as f:
        f.write(json.dumps({'header': True, 'hashes': R.STAGER_SHA256, 'node': 'v0'}) + '\n')
        f.write(json.dumps({'name': 'made-up__a-1.json', 'est_sleep_h': 5.0, 'scored_epochs': 900, 'epochs': 960, 'valid': 0.9}) + '\n')

    study = os.path.join(work, 'made-up-study-root')
    os.makedirs(study)

    def real(tool_path, text_path):
        buf = io.StringIO()
        out = os.path.join(work, 'out')
        try:
            with contextlib.redirect_stdout(buf):
                rc = R.main(['run_fit.py', 'real', study, out, tool_path, text_path, sleep_ok])
        except Exception:                                    # noqa: BLE001
            rc = 99
        return rc, buf.getvalue().strip(), os.path.exists(out)

    ck('real mode, a text with the word: stop at the stamp gate, nothing written', real(tool2, last) == (2, 'stop: the text is a draft', False))
    ck('real mode, no stamp tool: stop at the stamp gate, nothing written',
       real(os.path.join(work, 'no-such-folder', 'stamp.py'), text) == (2, 'stop: the stamp tool is not there', False))
    ck('real mode, no text: stop at the stamp gate, nothing written',
       real(tool, os.path.join(pre, 'no-such-text.md')) == (2, 'stop: the text is not there', False))
    ck('real mode, a stamped text outside the folder of the stamp tool: stop at the stamp gate, nothing written',
       real(tool, os.path.join(c1, name)) == (2, 'stop: the text is not in the folder of the stamp tool', False))
    ck('no marker of a started run was made: the made-up study root is still empty', os.path.isdir(study) and os.listdir(study) == [])

print('checks %d, failed %d' % (n_ok + len(bad), len(bad)))
for b in bad:
    print('FAILED: %s' % b)
sys.exit(1 if bad else 0)
