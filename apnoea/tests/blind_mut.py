#!/usr/bin/env python3
# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""blind_mut.py -- Lapat: fault list of the blind-read runner. Each fault is put into a copy of run_blind.py, and the checks
(the synthetic mode of the runner, then the known-answer test) must then fail.

  python3 -I -B blind_mut.py <folder of run_blind.py> <folder of the estimator files> <blind_kat.py>

Made-up rows only. A fault that the checks do not find is printed as SURVIVED and the status is 1. A fault counts as found only when a
check ran to its end and named a failed check: a check that only stopped (an error) is printed as NOT A CLEAN CATCH,
and the status is 1 then too.
"""
import os
import shutil
import subprocess
import sys
import tempfile

FAULTS = [
    ('a person of exactly 18 is left out', "age < ADULT_AGE", "age <= ADULT_AGE"),
    ('a recording of exactly 2 h is left out', "t['n_measured'] < MIN_MEASURED", "t['n_measured'] <= MIN_MEASURED"),
    ('the primary tests at the 95 % level', "    level = S.LEVEL_PRIMARY\n", "    level = S.LEVEL_FIT\n"),
    ('the arms of Q1 the other way round', "Q1_ARMS = ('A2b', 'A1-3')", "Q1_ARMS = ('A1-3', 'A2b')"),
    ('the arms of Q2 the other way round', "Q2_ARMS = ('A0', 'A2a')", "Q2_ARMS = ('A2a', 'A0')"),
    ('Q1 on the median absolute error', "q1 = S.bootstrap_subjects(st1, S.paired_difference(S.spearman)",
     "q1 = S.bootstrap_subjects(st1, S.paired_difference(S.median_abs_error)"),
    ('Q2 on the bias', "q2 = S.bootstrap_subjects(st2, S.paired_difference(S.median_abs_error)",
     "q2 = S.bootstrap_subjects(st2, S.paired_difference(S.bias)"),
    ('the recording is the unit that is drawn', ".setdefault(r['person'], []).append(item)", ".setdefault(r['id'], []).append(item)"),
    ('the cohort is the stratum', "by.setdefault(r['set'], {})", "by.setdefault(r['cohort'], {})"),
    ('the bias condition always holds', "bias_ok = S.bias_not_larger(items)", "bias_ok = True"),
    ('the top-band figure of the first arm from the second arm', "'top_a': S.top_band_bias([(it[0], it[2]) for it in items])",
     "'top_a': S.top_band_bias([(it[1], it[2]) for it in items])"),
    ('every fitted arm from one object', "est[arm] = {r['id']: F.predict(objects[arm], r['set'], r) for r in rows}",
     "est[arm] = {r['id']: F.predict(objects['A2a'], r['set'], r) for r in rows}"),
    ('the secondary table against the primary reference', "pr, lf = pairs(grows, est[arm], key='ref2')", "pr, lf = pairs(grows, est[arm], key='ref')"),
    ('the point figure from the first resample', "'point': seen[-1][k]", "'point': seen[0][k]"),
    ('the limits with the point figure among the resamples', "for row in seen[:-1] if row[k] is not None]", "for row in seen[1:] if row[k] is not None]"),
    ('figures of a small group are printed', "            if len(pr) < MIN_CELL:\n                L.append('| %s | %s | %s |%s' % (arm",
     "            if len(pr) < 0:\n                L.append('| %s | %s | %s |%s' % (arm"),
    ('comparison figures of a small group are printed', "if n_in < MIN_CELL:", "if n_in < 0:"),
    ('split figures of a small group are printed', "            if len(pr) < MIN_CELL:\n                L.append('| %s | %s | %s | %s | n/a | n/a | n/a |' % (sname",
     "            if len(pr) < 0:\n                L.append('| %s | %s | %s | %s | n/a | n/a | n/a |' % (sname"),
    ('secondary figures of a small group are printed', "            if len(pr) < MIN_CELL:\n                L.append('| %s | %s | %s | %s | n/a | n/a | n/a | n/a |' % (gname",
     "            if len(pr) < 0:\n                L.append('| %s | %s | %s | %s | n/a | n/a | n/a | n/a |' % (gname"),
    ('the word draft only in small letters', "if b'draft' in data.lower():", "if b'draft' in data:"),
    ('any object file passes the pin', "if sha != pinned.get(arm):", "if False:"),
    ('the text need not name the objects', "        if arm + '.json' not in named.get(sha, ()):\n", "        if False:\n"),
    ('the hash of an object in a line without its file name counts', "        if arm + '.json' not in named.get(sha, ()):\n", "        if sha not in named:\n"),
    ('the text need not name the code files', "if os.path.basename(p) not in named.get(_sha_file(p), ()):", "if False:"),
    ('the hash of a code file in a line without its file name counts', "if os.path.basename(p) not in named.get(_sha_file(p), ()):", "if _sha_file(p) not in named:"),
    ('a hash inside a longer word counts', "r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])'", "r'[0-9a-f]{64}'"),
    ('a number with a sign is taken', "NUMBER = re.compile(r'^[0-9]+", "NUMBER = re.compile(r'^-?[0-9]+"),
    ('a recording named twice is taken', "if (r['cohort'], r['rec']) in seen:", "if False:"),
    ('a cohort in two strata is taken', "if stratum_of.setdefault(r['cohort'], r['stratum']) != r['stratum']:", "if False:"),
    ('a stratum named as an open set is taken', "if r['stratum'] in FIT_SETS or r['cohort'] in FIT_SETS:", "if False:"),
    ('a cohort named as an open set is taken', "if r['stratum'] in FIT_SETS or r['cohort'] in FIT_SETS:", "if r['stratum'] in FIT_SETS:"),
    ('a name in capital letters or in quotation marks is taken', "if r[c] and not NAME.match(r[c]):", "if False:"),
    ('a reference over 1000 is taken', "(_f(r[c]) is None or _f(r[c]) > MAX_REFERENCE)", "(_f(r[c]) is None)"),
    ('the primary block prints figures of under 10 recordings',
     "small1, small2, small_top = pt['n1'] < MIN_CELL, pt['n2'] < MIN_CELL, pt['top_n'] < MIN_CELL", "small1, small2, small_top = False, False, False"),
    ('the primary block prints a count under 10', "_n(pt['n1']), _n(pt['persons1'])", "pt['n1'], pt['persons1']"),
    ('the primary block prints the count of a top band under 10', "% (S.TOP_BAND, _n(pt['top_n']),", "% (S.TOP_BAND, pt['top_n'],"),
    ('real mode: no stamp gate', "    ok, why, sha = stamp_gate(stamp_tool, text, pinned=stamp_pin)\n    if not ok:", "    ok, why, sha = stamp_gate(stamp_tool, text, pinned=stamp_pin)\n    if False:"),
    ('real mode: no stop when the text does not name the code', "    ok, why_c = code_gate(text)\n    if not ok:", "    ok, why_c = code_gate(text)\n    if False:"),
    ('real mode: the pins of the made-up objects are not passed on (stands for: another pin)', "object_gate(obj_dir, text, pinned=object_pin)", "object_gate(obj_dir, text, pinned={a: _sha_file(os.path.join(obj_dir, a + '.json')) for a in FITTED_ARMS})"),
    ('real mode: no stop when the out dir exists', "    if os.path.exists(out):\n        print('stop: the out dir exists')", "    if False:\n        print('stop: the out dir exists')"),
    ('real mode: no stop when the marker dir is not there', "    if not os.path.isdir(marker_dir):", "    if False:"),
    ('real mode: no stop on a fault of form', "    if faults or sf:\n        print('stop: the table", "    if False:\n        print('stop: the table"),
    ('real mode: no stop on a fault of a series file', "    if faults or sf:\n        print('stop: the table", "    if faults:\n        print('stop: the table"),
    ('real mode: no marker', "    if not claim_once(marker_dir, 'pre-statement", "    if False and not claim_once(marker_dir, 'pre-statement"),
    ('real mode: the marker after the first use of a reference',
     "    table_sha = _sha_file(table)\n    if not claim_once(",
     "    table_sha = _sha_file(table)\n    build_rows(raw, terms_from_file(table))\n    if not claim_once("),
    ('real mode: an error after the marker shows its text', "print('stop after the marker: an error of the kind %s; the marker stays' % type(e).__name__)", "print('stop after the marker: %s' % e)"),
    ('a table that cannot be read is an error with its path', "    except (OSError, UnicodeDecodeError, csv.Error):\n        raise TableError('the table cannot be read')\n", "    except csv.Error:\n        raise TableError('the table cannot be read')\n"),
    ('the marker is written again', "f = open(os.path.join(folder, MARKER), 'x')", "f = open(os.path.join(folder, MARKER), 'w')"),
    ('a text that is not in the list passes', "if listed.get(os.path.basename(text)) != sha:", "if False:"),
    ('any stamp tool passes the pin', "if _sha_file(stamp_tool) != pinned:", "if False:"),
    ('a tool with status 0 and no verified stamp passes',
     "if not counted or max(counted) < 1 or last != ALL_HOLD or any('FAIL' in ln for ln in lines):", "if False:"),
    ('a series file of a wrong shape passes', "if s.ndim != 1 or p.ndim != 1 or s.dtype.kind != 'f' or p.dtype.kind != 'f':", "if False:"),
    ('a pulse series of another length passes', "if len(p) not in (0, len(s)):", "if False:"),
    ('left out: no stratum is left out', "po = primary_tests([r for r in rows if r['set'] != s], est, n_boot)", "po = primary_tests(rows, est, n_boot)"),
    ('left out: only the named stratum is kept', "if r['set'] != s], est, n_boot)", "if r['set'] == s], est, n_boot)"),
    ('left out: Q1 figures of under 10 recordings are printed', "no_fig if po['n1'] < MIN_CELL else", "no_fig if False else"),
    ('left out: Q2 figures of under 10 recordings are printed', "no_fig if po['n2'] < MIN_CELL else", "no_fig if False else"),
    ('left out: the Q2 cell holds the Q1 difference', "_ci(po['q2'])", "_ci(po['q1'])"),
    ('left out: the count of a small group is printed', "s, _n(po['n1']),", "s, po['n1'],"),
    ('left out: the Q2 count of a small group is printed', "_n(po['n2']), no_fig", "po['n2'], no_fig"),
    ('left out: a line for one stratum only', "    if len(strata) < 2:\n        L += ['One stratum only", "    if False:\n        L += ['One stratum only"),
    ('left out: the Q2 count cell holds the Q1 count', "_n(po['n2']), no_fig if po['n2']", "_n(po['n1']), no_fig if po['n2']"),
    ('left out: the heading names another level', "% (S.LEVEL_PRIMARY, S.LEVEL_PRIMARY), '|---|---|---|---|---|---|']", "% (95.0, 95.0), '|---|---|---|---|---|---|']"),
    ('splits: the count of a small group is printed', "sname, arm, _n(len(pr)), _left(lf))", "sname, arm, len(pr), _left(lf))"),
]


def tree(src, est_dir, text):
    d = tempfile.mkdtemp()
    os.makedirs(os.path.join(d, 'blind'))
    shutil.copytree(est_dir, os.path.join(d, 'estimator'), ignore=shutil.ignore_patterns('__pycache__'))
    with open(os.path.join(d, 'blind', 'run_blind.py'), 'w') as f:
        f.write(text)
    return d


def named_fail(r):
    """A check that failed and was named: status 1, a line that starts with FAIL, and the line of counts at the end."""
    lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
    return r.returncode == 1 and bool(lines) and lines[-1].startswith('checks ') and any(ln.startswith('FAIL') for ln in lines)


def checks_fail(d, kat):
    """('found', where) when one of the two checks names a failed check. ('stopped', where) when a check only stopped
    (an error, another status) and none named a failed check: that is no catch. ('', '') when both pass."""
    py = [sys.executable, '-I', '-B']
    runs = (('synthetic', py + [os.path.join(d, 'blind', 'run_blind.py'), 'synthetic', os.path.join(d, 'out')]),
            ('known-answer test', py + [kat, os.path.join(d, 'blind')]))
    stopped = ''
    for where, cmd in runs:
        r = subprocess.run(cmd, capture_output=True, text=True)
        if named_fail(r):
            return 'found', where
        if r.returncode != 0 and not stopped:
            stopped = where
    return ('stopped', stopped) if stopped else ('', '')


def main(argv):
    if len(argv) != 4:
        print(__doc__)
        return 2
    src_dir, est_dir, kat = argv[1:4]
    src = open(os.path.join(src_dir, 'run_blind.py')).read()
    d = tree(src, est_dir, src)
    failed, where = checks_fail(d, kat)
    shutil.rmtree(d)
    if failed:
        print('stop: the checks fail on the file with no fault (%s)' % where)
        return 2
    print('ok  : the checks pass on the file with no fault')
    bad = 0
    for name, old, new in FAULTS:
        if src.count(old) != 1:
            print('FAIL: the fault could not be placed (%d places): %s' % (src.count(old), name))
            bad += 1
            continue
        d = tree(src, est_dir, src.replace(old, new))
        failed, where = checks_fail(d, kat)
        shutil.rmtree(d)
        if failed == 'found':
            print('ok  : found by the %s: %s' % (where, name))
        elif failed:
            print('NOT A CLEAN CATCH (the %s stopped and named no failed check): %s' % (where, name))
            bad += 1
        else:
            print('SURVIVED: %s' % name)
            bad += 1
    print('faults %d, not found %d' % (len(FAULTS), bad))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
