#!/usr/bin/env python3
# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""run_fit.py -- apnoea-severity study: the fit-side run (sections 6 and 7 of the pre-statement).

  python3 -I -B run_fit.py synthetic <out dir> [n per set]
        plumbing check on made-up rows, and the checks of the start rules; reads no recording
  python3 -I -B run_fit.py real <study root> <out dir> <stamp tool> <stamped pre-statement> <sleep-hours file>

The real run starts only when the stamp tool verifies the stamps of the text (see `stamp_gate`). It is one-shot: it
refuses an existing out dir; it checks that the reference tables of the study root and the files of the stager are
the pinned ones; then it writes a marker file in the study root before it parses a reference; a second start finds
the marker and stops. The marker guards against a second start by accident: a person who removes it, or who copies
the study root, can start again, and so can a direct call of `run`. `tables.md` holds no row of one recording (it holds figures per set, per split
and pooled, the coefficients and the hashes); `rows.tsv` is per recording and stays in the out dir.
"""
import csv
import hashlib
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import est as E      # noqa: E402
import fit as F      # noqa: E402
import score as S    # noqa: E402
import sarm as SA    # noqa: E402

SA.register(F)                             # the sleep-time arms of section 4.2 join the tables of fit.py

FIT_SETS = ('isl', 'psga', 'ucd')          # the fit pool; iSLEEPS releases 1 and 2 are one set
SECONDARY_ONLY = ('apsaa',)                # never on the fit side; scored once with the frozen objects
TABLES = (('ref', 'reftable.tsv'), ('ref-isl', 'reftable.tsv'), ('ref-apsaa', 'reftable.tsv'))
QUESTION_SET = 'psga'                      # rule 6.3
RULE_ARM = 'A2b'
BASE_ARM = 'A1-3'
ALL_ARMS = tuple(F.FIXED) + tuple(F.ARMS)
S_NAMES = tuple(SA.S_FIXED) + tuple(SA.S_ARMS)
CI_MEASURES = ('spearman', 'bias', 'median_abs_error', 'kappa', 'sensitivity', 'specificity')
MARK = ' (+)'
MARKER = 'fit-side-run.started'
LIST_NAME = 'TEXTS.sha256'
# The pins of the real run (SHA-256). The stamp tool is pre-statements/stamp.py of the repository.
STAMP_TOOL_SHA256 = '86bb8b05ffe26807cc714cb6bee133197f580d0ff6f28370265ef4022b56a17d'
STAGER_SHA256 = {
    'examples/my_night.mjs': 'b69dee5d22f1a21b3c23a0e4a7f65b648840e226f684a7d2bc6b951da8d9e507',
    'features/oximeter/stage-lab-oxyblocks.mjs': '76a218694578cfc77e24e8ad8667249baaa2e4d581aa5ca52e2d095b4ec04da2',
    'formulas/stage_ref.mjs': '411b11a7703e466f3d87fab827c571a4256eb03fa4882d5fedd59ea8d49b8323',
    'formulas/oximeter/oxy-two-pass-f4-dis-2026-11-24.json': 'c0e28fd2da9f7a04833257a5d96098d269eaf210e08fc5eaaceef7c653638aaf',
}
TABLE_SHA256 = {
    'ref': '8322574d5613496d2fd8906e712f3248dba6554fada051bc01daa9849c2016a2',
    'ref-isl': 'd92b1ae69f302d230e01f81d7eba5d8657dae22d41b7411a7dc55e50e30c0bb5',
    'ref-apsaa': '56c290e87547de98567229637468f0becaa04446c61ba2b919b8f1e5b9ed73c0',
}
STAMPS_LINE = re.compile(r'stamp: (\d+) stamps of (\d+) files checked$')
ALL_HOLD = 'stamp: all checks hold'


def _num(v):
    return v is not None and isinstance(v, (int, float)) and math.isfinite(v)


def _f(text):
    try:
        v = float(text)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def set_of(corpus):
    return 'isl' if corpus.startswith('isl') else corpus


def _sha_file(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def stamp_gate(stamp_tool, text, pinned=STAMP_TOOL_SHA256):
    """The start rule of the real run. Returns (ok, reason, SHA-256 of the text).
    All of these must hold: the stamp tool is the pinned file of the repository (its SHA-256); the text is a file in
    the folder of the stamp tool; the text does not hold the word "draft" anywhere, in any letter case; the list of
    stamped texts of that folder names it with its SHA-256; the stamp tool, run as `verify <text>`, ends with status
    0, counts at least one checked stamp, prints no failed check and says that all checks hold.
    `pinned` is an argument only so that the checks of this gate can run on made-up tools; `main` never passes it."""
    if not os.path.isfile(stamp_tool):
        return False, 'the stamp tool is not there', None
    if _sha_file(stamp_tool) != pinned:
        return False, 'the stamp tool is not the pinned file of the repository', None
    if not os.path.isfile(text) or os.path.getsize(text) == 0:
        return False, 'the text is not there', None
    folder = os.path.dirname(os.path.abspath(stamp_tool))
    if os.path.dirname(os.path.abspath(text)) != folder:
        return False, 'the text is not in the folder of the stamp tool', None
    data = open(text, 'rb').read()
    sha = hashlib.sha256(data).hexdigest()
    if b'draft' in data.lower():
        return False, 'the text is a draft', sha
    listed = {}
    lp = os.path.join(folder, LIST_NAME)
    if os.path.isfile(lp):
        for line in open(lp, encoding='utf-8'):
            parts = line.split()
            if len(parts) == 2 and not line.startswith('#'):
                listed[parts[1]] = parts[0]
    if listed.get(os.path.basename(text)) != sha:
        return False, 'the list of stamped texts does not name this text with this hash', sha
    r = subprocess.run([sys.executable, '-I', '-B', os.path.abspath(stamp_tool), 'verify', os.path.abspath(text)],
                       capture_output=True, text=True)
    lines = r.stdout.strip().splitlines()
    last = lines[-1].strip() if lines else 'no output'
    if r.returncode != 0:
        return False, 'the stamp tool does not verify the text (%s)' % last[:120], sha
    counted = [int(m.group(1)) for m in (STAMPS_LINE.match(ln.strip()) for ln in lines) if m]
    if not counted or max(counted) < 1 or last != ALL_HOLD or any('FAIL' in ln for ln in lines):
        return False, 'the stamp tool ended with status 0 but did not report verified stamps (%s)' % last[:120], sha
    return True, 'the stamp tool verifies the text', sha


def table_gate(root, pinned=None):
    """The study root is the one of the stamped reference rules: each reference table has its pinned SHA-256.
    `pinned` is an argument only for the checks of this gate; `main` never passes it."""
    pinned = TABLE_SHA256 if pinned is None else pinned
    for folder, name in TABLES:
        p = os.path.join(root, folder, name)
        if not os.path.isfile(p):
            return False, 'no reference table in %s' % folder
        if _sha_file(p) != pinned.get(folder):
            return False, 'the reference table of %s is not the pinned one' % folder
    return True, 'the reference tables are the pinned ones'


def stager_gate(header):
    """The sleep-hours file was made with the pinned files of the stager (the wrapper writes their hashes first)."""
    got = (header or {}).get('hashes')
    if not isinstance(got, dict) or got != STAGER_SHA256:
        return False, 'the sleep-hours file does not name the pinned files of the stager'
    return True, 'the sleep-hours file names the pinned files of the stager'


def claim_once(root, note):
    """The one-shot marker of the real run. False if a run was started before."""
    try:
        f = open(os.path.join(root, MARKER), 'x')
    except FileExistsError:
        return False
    with f:
        f.write('%s %s\n' % (time.strftime('%Y-%m-%d %H:%M:%S %Z'), note))
    return True


def load_sleep(path):
    """{'<folder>__<corpus>-<hid>': estimated sleep hours or None}, and the header of the sleep-hours file.
    The header is the FIRST line of the file and the only header. With no header in the first line, or with one more
    header on a later line, no header is returned, and `stager_gate` then refuses the file."""
    out = {}
    header = None
    bad = False
    for k, line in enumerate(open(path)):
        if not line.strip():
            continue
        j = json.loads(line)
        if k == 0 and j.get('header') is True:
            header = j
            continue
        if k == 0 or 'header' in j:
            bad = True                                 # no header in the first line, or one more header later
            continue
        name = j['name'][:-5] if j['name'].endswith('.json') else j['name']
        out[name] = SA.sleep_hours(j)                  # None when the wrapper or the stager refused the series
    return out, (None if bad else header)


def load_rows(root, sleep):
    """Rows of the kept recordings: reference figures from the tables, terms from the stored series."""
    import numpy as np
    rows = []
    left = {}
    for folder, name in TABLES:
        with open(os.path.join(root, folder, name), newline='') as f:
            for r in csv.DictReader(f, delimiter='\t'):
                if (r.get('drop') or '').strip():
                    left['dropped by the reference rules'] = left.get('dropped by the reference rules', 0) + 1
                    continue
                rid = '%s-%s' % (r['corpus'], r['hid'])
                p = os.path.join(root, folder, 'sig', rid + '.npz')
                if not os.path.exists(p):
                    left['no stored series'] = left.get('no stored series', 0) + 1
                    continue
                z = np.load(p, allow_pickle=False)
                row = E.terms(z['spo2'].tolist(), z['pulse'].tolist())
                row.update(SA.s_terms(row['odi3_ungated'], row['burden_u'], row['n_measured'],
                                      sleep.get('%s__%s' % (folder, rid))))
                row.update({'id': rid, 'set': set_of(r['corpus']), 'ref': _f(r.get('ref_primary')),
                            'ref2': _f(r.get('ref_secondary'))})
                rows.append(row)
    return rows, left


def synthetic_rows(n_per_set, seed=5):
    """Made-up rows: the reference follows the A2b terms with noise; set 'psga' is shifted to the severe end."""
    rng = random.Random(seed)
    rows = []
    for s in FIT_SETS + SECONDARY_ONLY:
        for k in range(n_per_set):
            sev = rng.uniform(0.5, 1.0) if s == 'psga' else rng.uniform(0.0, 1.0)
            odi = 70 * sev * rng.uniform(0.7, 1.3)
            row = {'id': '%s-%03d' % (s, k), 'set': s, 'n_measured': 25000, 'measured_share': rng.uniform(0.9, 1.0),
                   'odi3u_rate': round(odi, 1), 'odi4u_rate': round(odi * 0.7, 1), 'odi3_rate': round(odi * 0.8, 1),
                   'odi4_rate': round(odi * 0.55, 1), 'burden_u': odi * rng.uniform(0.5, 3.0),
                   'delta': 0.2 + sev * rng.uniform(0.2, 1.0), 't90': 30 * sev * rng.random(),
                   'rises': None if k % 9 == 0 else 40 * rng.random()}
            row['burden'] = row['burden_u'] * 0.8
            row['a0'] = round(row['odi4_rate'] * 1.1, 1)
            row['odi3_ungated'] = int(round(odi * 25000 / 3600))
            sleep_h = 1.5 if k % 11 == 10 else rng.uniform(4.0, 6.5)
            row.update(SA.s_terms(row['odi3_ungated'], row['burden_u'], row['n_measured'], sleep_h))
            z = 0.4 + 0.6 * math.log1p(row['odi3u_rate']) + 0.25 * math.log1p(row['burden_u']) + rng.gauss(0, 0.25)
            ref = max(0.0, math.expm1(z))
            row['ref'] = None if s in SECONDARY_ONLY or k % 17 == 16 else ref
            row['ref2'] = ref * 0.8
            rows.append(row)
    return rows


def pairs(rows, est, key='ref'):
    out = []
    left = {'no estimate': 0, 'no reference': 0}
    for r in rows:
        e = est.get(r['id'])
        if not _num(r.get(key)):
            left['no reference'] += 1
        elif not _num(e):
            left['no estimate'] += 1
        else:
            out.append((e, r[key]))
    return out, left


def _left(left):
    return ', '.join('%s %d' % kv for kv in sorted(left.items()) if kv[1]) or '0'


def _paired_left(rows, est_a, est_b, name_a, name_b, key='ref'):
    """Why a recording is not in a comparison of two arms: the first reason that holds, in this order."""
    ka = 'no estimate (%s)' % name_a
    kb = 'no estimate (%s)' % name_b
    left = {'no reference': 0, ka: 0, kb: 0}
    for r in rows:
        if not _num(r.get(key)):
            left['no reference'] += 1
        elif not _num(est_a.get(r['id'])):
            left[ka] += 1
        elif not _num(est_b.get(r['id'])):
            left[kb] += 1
    return left


def _strata(rows, est, key='ref', est_b=None):
    st = {}
    for r in rows:
        e = est.get(r['id'])
        if not _num(r.get(key)) or not _num(e):
            continue
        if est_b is None:
            st.setdefault(r['set'], []).append((e, r[key]))
        else:
            b = est_b.get(r['id'])
            if _num(b):
                st.setdefault(r['set'], []).append((e, b, r[key]))
    return st


def _fmt(v, nd=2):
    return 'n/a' if v is None else ('%.*f' % (nd, v))


def _ci(b, nd=2):
    text = '%s (%s to %s)' % (_fmt(b['point'], nd), _fmt(b['low'], nd), _fmt(b['high'], nd))
    if b.get('no_value'):
        text += ' [%d of %d resamples with no value]' % (b['no_value'], b['n_boot'])
    return text


def _arm(arm, group):
    """Arm name for a table; an S figure is marked where the stager was fitted on recordings of the group."""
    if arm in S_NAMES and (group == 'pooled' or SA.marked(group)):
        return arm + MARK
    return arm


def run(rows, out_dir, n_boot=S.N_BOOT, header='', force_decision=None):
    os.makedirs(out_dir)                               # an existing folder stops the run
    os.makedirs(os.path.join(out_dir, 'objects'))
    level = S.LEVEL_FIT
    fit_rows = [r for r in rows if r['set'] in FIT_SETS]
    sec_rows = [r for r in rows if r['set'] in SECONDARY_ONLY]
    res = {'n_rows': len(rows), 'paired_left': {}}
    L = [header, '',
         'Intervals: %g %%, bootstrap within set, %d resamples. S figures marked%s: the stager was fitted on recordings of '
         'that set (%s); in the pooled rows the mark is always set.' % (level, n_boot, MARK, ', '.join(SA.STAGER_FIT_SETS)),
         'Splits by sex and by age group are not made on the fit side: the reference tables of the open sets carry neither.',
         '']

    # 6.1 leave one set out
    est = {}
    for arm in F.FIXED:
        est[arm] = {r['id']: F.fixed_estimate(arm, r) for r in fit_rows}
    for arm in F.ARMS:
        est[arm], _ = F.leave_one_set_out(arm, fit_rows)

    # 6.3 keep or drop the question set (once per run; the real run is one-shot by its marker)
    without, _ = F.leave_one_set_out(RULE_ARM, fit_rows, never_fit_on=(QUESTION_SET,))
    diffs = []
    L += ['## Rule 6.3 (%s on the fit side: keep or drop), arm %s' % (QUESTION_SET, RULE_ARM), '',
          '| held-out set | n | left out | median absolute error, with minus without (%g %% interval) |' % level, '|---|---|---|---|']
    for held in FIT_SETS:
        if held == QUESTION_SET:
            continue
        hrows = [r for r in fit_rows if r['set'] == held]
        st = _strata(hrows, est[RULE_ARM], est_b=without)
        b = S.bootstrap(st, S.paired_difference(S.median_abs_error), n_boot=n_boot, level=level)
        diffs.append(b)
        n_in = sum(len(v) for v in st.values())
        pl = _paired_left(hrows, est[RULE_ARM], without, 'with', 'without')
        res['paired_left'][('rule 6.3', held)] = (n_in, pl, len(hrows))
        L.append('| %s | %d | %s | %s |' % (held, n_in, _left(pl), _ci(b)))
    decision = S.keep_or_drop(diffs) if force_decision is None else force_decision
    res['rule_6_3'] = decision
    res['without'] = without
    kept_sets = tuple(s for s in FIT_SETS if not (decision == 'drop' and s == QUESTION_SET))
    L += ['', 'Decision: **%s**. Sets of the final fit: %s.' % (decision, ', '.join(kept_sets)), '']
    if decision == 'drop':
        # the out-of-fold estimates of the tables below must come from fits that the final fit could have made
        for arm in F.ARMS:
            est[arm], _ = F.leave_one_set_out(arm, fit_rows, never_fit_on=(QUESTION_SET,))
        L += ['After the drop, every out-of-fold estimate below comes from a fit without %s on the fit side '
              '(%s itself is scored with the fit on the other sets).' % (QUESTION_SET, QUESTION_SET), '']

    # 6.4 final objects
    objects = {}
    L += ['## Final objects (rule 6.4)', '', '| arm | terms | coefficients (intercept first) | recordings by set | left out | hash |',
          '|---|---|---|---|---|---|']
    for arm in F.ARMS:
        obj, left = F.fit(arm, [r for r in fit_rows if r['set'] in kept_sets])
        F.save_object(obj, os.path.join(out_dir, 'objects', arm + '.json'))
        objects[arm] = obj
        L.append('| %s | %s | %s | %s | %s | %s |' % (_arm(arm, 'pooled'), ', '.join(obj['terms']), ', '.join('%.4f' % c for c in obj['coef']),
                                                      ', '.join('%s %d' % kv for kv in sorted(obj['n_by_set'].items())),
                                                      _left(left), obj['hash'][:16]))
    res['objects'] = objects

    # 7 measures, out of fold
    L += ['', '## Fit-side figures, out of fold (not estimates of blind performance)', '']
    res['measures'] = {}
    groups = [(s, [r for r in fit_rows if r['set'] == s]) for s in FIT_SETS] + [('pooled', fit_rows)]
    for gname, grows in groups:
        L += ['### %s' % gname, '',
              '| arm | n | left out | Spearman | bias | limits of agreement | median abs. error | band kappa | sens. at 15 | spec. at 15 |',
              '|---|---|---|---|---|---|---|---|---|---|']
        for arm in ALL_ARMS:
            pr, left = pairs(grows, est[arm])
            st = _strata(grows, est[arm])
            ci = {m: S.bootstrap(st, S.MEASURES[m], n_boot=n_boot, level=level) for m in CI_MEASURES}
            loa = S.limits_of_agreement(pr)
            res['measures'][(gname, arm)] = {m: ci[m]['point'] for m in CI_MEASURES}
            res['measures'][(gname, arm)]['n'] = len(pr)
            L.append('| %s | %d | %s | %s | %s | %s | %s | %s | %s | %s |' % (
                _arm(arm, gname), len(pr), _left(left),
                _ci(ci['spearman'], 3), _ci(ci['bias']), 'n/a' if loa is None else '%.2f to %.2f' % loa,
                _ci(ci['median_abs_error']), _ci(ci['kappa'], 3), _ci(ci['sensitivity'], 3), _ci(ci['specificity'], 3)))
        L += ['', '| arm, against %s | n (both arms) | left out | Spearman difference | median abs. error difference |' % BASE_ARM,
              '|---|---|---|---|---|']
        for arm in ALL_ARMS:
            if arm == BASE_ARM:
                continue
            st = _strata(grows, est[arm], est_b=est[BASE_ARM])
            d1 = S.bootstrap(st, S.paired_difference(S.spearman), n_boot=n_boot, level=level)
            d2 = S.bootstrap(st, S.paired_difference(S.median_abs_error), n_boot=n_boot, level=level)
            n_in = sum(len(v) for v in st.values())
            pl = _paired_left(grows, est[arm], est[BASE_ARM], arm, BASE_ARM)
            res['paired_left'][(gname, arm)] = (n_in, pl, len(grows))
            L.append('| %s | %d | %s | %s | %s |' % (_arm(arm, gname), n_in, _left(pl), _ci(d1, 3), _ci(d2)))
        L.append('')

    # splits (pooled, point figures)
    L += ['## Splits, pooled, point figures', '', '| split | arm | n | left out | bias | median abs. error |', '|---|---|---|---|---|---|']
    names = ('under 5', '5 to under 15', '15 to under 30', '30 and over')
    splits = [('reference %s' % names[b], [r for r in fit_rows if _num(r.get('ref')) and S.band(r['ref']) == b])
              for b in range(4)]
    splits += [('measured share 95 % and over', [r for r in fit_rows if _num(r.get('measured_share')) and r['measured_share'] >= 0.95]),
               ('measured share under 95 %', [r for r in fit_rows if _num(r.get('measured_share')) and r['measured_share'] < 0.95])]
    for sname, srows in splits:
        for arm in ALL_ARMS:
            pr, left = pairs(srows, est[arm])
            L.append('| %s | %s | %d | %s | %s | %s |' % (sname, _arm(arm, 'pooled'), len(pr), _left(left), _fmt(S.bias(pr)),
                                                          _fmt(S.median_abs_error(pr))))

    # secondary reference, no refit
    L += ['', '## Against the secondary reference (no refit), point figures', '',
          '| group | arm | n | left out | Spearman | bias | median abs. error | band kappa |', '|---|---|---|---|---|---|---|---|']
    for gname, grows in groups:
        for arm in ALL_ARMS:
            pr, left = pairs(grows, est[arm], key='ref2')
            L.append('| %s | %s | %d | %s | %s | %s | %s | %s |' % (gname, _arm(arm, gname), len(pr), _left(left), _fmt(S.spearman(pr), 3),
                                                                    _fmt(S.bias(pr)), _fmt(S.median_abs_error(pr)),
                                                                    _fmt(S.weighted_kappa(pr), 3)))

    # the secondary-only set: frozen objects, once
    for sname in SECONDARY_ONLY:
        srows = [r for r in sec_rows if r['set'] == sname]
        L += ['', '## %s: frozen objects against the secondary reference (descriptive)' % sname, '',
              '| arm | n | left out | Spearman | bias | median abs. error | band kappa |', '|---|---|---|---|---|---|---|']
        for arm in ALL_ARMS:
            if arm in F.FIXED:
                e = {r['id']: F.fixed_estimate(arm, r) for r in srows}
            else:
                e = {r['id']: F.predict(objects[arm], sname, r) for r in srows}
            est.setdefault(arm, {}).update(e)
            pr, left = pairs(srows, e, key='ref2')
            res['measures'][(sname, arm)] = {'n': len(pr)}
            L.append('| %s | %d | %s | %s | %s | %s | %s |' % (
                _arm(arm, sname), len(pr), _left(left),
                _fmt(S.spearman(pr), 3), _fmt(S.bias(pr)), _fmt(S.median_abs_error(pr)), _fmt(S.weighted_kappa(pr), 3)))

    with open(os.path.join(out_dir, 'tables.md'), 'x') as f:
        f.write('\n'.join(L) + '\n')
    cols = ['id', 'set', 'ref', 'ref2'] + sorted({k for r in rows for k in r} - {'id', 'set', 'ref', 'ref2'})
    with open(os.path.join(out_dir, 'rows.tsv'), 'x', newline='') as f:       # per recording: stays in the out dir
        w = csv.writer(f, delimiter='\t')
        # s_mark '+': the S figures of this row are of a set that the stager was fitted on
        w.writerow(cols + ['est_' + a for a in ALL_ARMS] + ['s_mark'])
        for r in rows:
            w.writerow([r.get(c) for c in cols] + [est[a].get(r['id']) for a in ALL_ARMS] + ['+' if SA.marked(r['set']) else ''])
    res['est'] = est
    res['tables'] = '\n'.join(L)
    return res


def _gate_checks():
    """The start rules on made-up files. A made-up stamp tool is pinned by its own hash for these checks only; one
    check shows that the pin of the real run refuses it."""
    out = []
    d = tempfile.mkdtemp()
    other = tempfile.mkdtemp()
    troot = tempfile.mkdtemp()
    said = "print('stamp: 2 stamps of 1 files checked')\nprint('stamp: all checks hold')\n"
    tools = {
        'yes.py': "import sys\nif sys.argv[1:2] != ['verify'] or len(sys.argv) != 3:\n    sys.exit(3)\n" + said,
        'silent.py': "import sys\nsys.exit(0)\n",
        'nostamps.py': "print('stamp: 0 stamps of 1 files checked')\nprint('stamp: all checks hold')\n",
        'failline.py': "print('  FAIL  text.md: no stamp')\n" + said,
        'notlast.py': said + "print('one more line')\n",
        'no.py': "import sys\nprint('stamp: 2 stamps of 1 files checked')\nprint('stamp: 1 check(s) FAILED')\nsys.exit(1)\n",
    }
    pin = {}
    for name, body in tools.items():
        open(os.path.join(d, name), 'w').write(body)
        pin[name] = _sha_file(os.path.join(d, name))

    def tool(name):
        return os.path.join(d, name)

    def gate(name, t):
        return stamp_gate(tool(name), t, pinned=pin[name])

    status0 = 'the stamp tool ended with status 0 but did not report verified stamps'
    text = os.path.join(d, 'text.md')
    open(text, 'w').write('# Study pre-statement\n\nA made-up text.\n')
    sha = _sha_file(text)
    lp = os.path.join(d, LIST_NAME)
    out.append(('refused: the text is not in the list of stamped texts', gate('yes.py', text)[0] is False))
    open(lp, 'w').write('%s  text.md\n' % sha)
    out.append(('started: listed text, the pinned stamp tool says yes', gate('yes.py', text) == (True, 'the stamp tool verifies the text', sha)))
    out.append(('refused: a stamp tool that is not the pinned file of the repository (the pin of the real run)',
                stamp_gate(tool('yes.py'), text)[:2] == (False, 'the stamp tool is not the pinned file of the repository')))
    out.append(('refused: a stamp tool pinned by the hash of another file',
                stamp_gate(tool('yes.py'), text, pinned=pin['silent.py'])[0] is False))
    out.append(('refused: status 0 and no output', gate('silent.py', text)[1].startswith(status0)))
    out.append(('refused: status 0 and no stamp counted', gate('nostamps.py', text)[1].startswith(status0)))
    out.append(('refused: status 0 and a failed line', gate('failline.py', text)[1].startswith(status0)))
    out.append(('refused: status 0 and another last line', gate('notlast.py', text)[1].startswith(status0)))
    out.append(('refused: the stamp tool says no', gate('no.py', text)[1].startswith('the stamp tool does not verify the text')))
    out.append(('refused: no stamp tool', stamp_gate(tool('none.py'), text)[0] is False))
    out.append(('refused: no text', gate('yes.py', os.path.join(d, 'none.md'))[0] is False))
    drafts = ('# Study pre-statement, DRAFT 9\n\nA made-up text.\n',
              '# Study pre-statement\n\n' + 'A made-up line.\n' * 60 + 'This is a Draft for review.\n')
    for k, body in enumerate(drafts):
        draft = os.path.join(d, 'draft%d.md' % k)
        open(draft, 'w').write(body)
        open(lp, 'a').write('%s  draft%d.md\n' % (_sha_file(draft), k))
        out.append(('refused: a draft, even when listed (%s)' % ('word at the top' if k == 0 else 'word in small letters, far down'),
                    gate('yes.py', draft)[:2] == (False, 'the text is a draft')))
    open(text, 'a').write('one more line\n')
    out.append(('refused: the text was changed after it was listed',
                gate('yes.py', text)[1] == 'the list of stamped texts does not name this text with this hash'))
    far = os.path.join(other, 'text.md')
    open(far, 'w').write('# Study pre-statement\n\nA made-up text.\n')
    out.append(('refused: a text outside the folder of the stamp tool',
                gate('yes.py', far)[1] == 'the text is not in the folder of the stamp tool'))
    out.append(('the marker: the first claim holds', claim_once(other, 'made-up') is True))
    out.append(('the marker: a second claim is refused', claim_once(other, 'made-up') is False))
    # the reference tables of the study root
    pins = {}
    for folder, name in TABLES:
        os.makedirs(os.path.join(troot, folder))
        open(os.path.join(troot, folder, name), 'w').write('made-up table of %s\n' % folder)
        pins[folder] = _sha_file(os.path.join(troot, folder, name))
    out.append(('tables: made-up tables with their own pins pass', table_gate(troot, pins)[0] is True))
    out.append(('tables: the pins of the real run refuse made-up tables', table_gate(troot)[0] is False))
    last_folder, last_name = TABLES[-1]
    open(os.path.join(troot, last_folder, last_name), 'a').write('one more row\n')
    out.append(('tables: one changed table is refused', table_gate(troot, pins) == (False, 'the reference table of %s is not the pinned one' % last_folder)))
    os.remove(os.path.join(troot, TABLES[0][0], TABLES[0][1]))
    out.append(('tables: a missing table is refused', table_gate(troot, pins) == (False, 'no reference table in %s' % TABLES[0][0])))
    # the header of the sleep-hours file
    good = dict(STAGER_SHA256)
    out.append(('stager: a header with the four pinned hashes passes', stager_gate({'header': True, 'hashes': good})[0] is True))
    k0 = sorted(good)[0]
    bad = dict(good)
    bad[k0] = ('0' if good[k0][0] != '0' else '1') + good[k0][1:]
    out.append(('stager: one other hash is refused', stager_gate({'hashes': bad})[0] is False))
    less = dict(good)
    del less[k0]
    out.append(('stager: a missing file is refused', stager_gate({'hashes': less})[0] is False))
    more = dict(good)
    more['one/more.mjs'] = good[k0]
    out.append(('stager: one more file is refused', stager_gate({'hashes': more})[0] is False))
    out.append(('stager: no header is refused', stager_gate(None)[0] is False and stager_gate({})[0] is False))
    for folder in (d, other, troot):
        shutil.rmtree(folder)
    return out


def _row_marks(out_dir):
    with open(os.path.join(out_dir, 'rows.tsv'), newline='') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    return bool(rows) and all((r['s_mark'] == '+') == (r['set'] in SA.STAGER_FIT_SETS) and r['s_mark'] in ('+', '') for r in rows)


def main(argv):
    if len(argv) >= 3 and argv[1] == 'synthetic':
        n = int(argv[3]) if len(argv) > 3 else 40
        rows = synthetic_rows(n)
        res = run(rows, argv[2], n_boot=200, header='# SYNTHETIC rows: a plumbing check, no recording was read')
        drop = run(rows, os.path.join(argv[2], 'drop-branch'), n_boot=50, force_decision='drop',
                   header='# SYNTHETIC rows, the drop branch of rule 6.3 forced')
        not_q = [r['id'] for r in rows if r['set'] in FIT_SETS and r['set'] != QUESTION_SET]
        marked_lines = [ln for ln in res['tables'].split('\n') if ln.startswith('| A2b-S')]
        checks = [
            ('rows', res['n_rows'] == 4 * n),
            ('decision is a word of the rule', res['rule_6_3'] in ('keep', 'drop')),
            ('an object for each fitted arm, the S arm with them', sorted(res['objects']) == sorted(F.ARMS) and 'A2b-S' in res['objects']),
            ('objects saw no secondary-only set', all('apsaa' not in o['seen_sets'] for o in res['objects'].values())),
            ('every fit-side recording has an A2b estimate', all(v is not None for k, v in res['est']['A2b'].items())),
            ('the fitted arm beats the plain count on rows made that way',
             res['measures'][('pooled', 'A2b')]['median_abs_error'] < res['measures'][('pooled', 'A1-3')]['median_abs_error']),
            ('recordings with no reference are left out', res['measures'][('pooled', 'A1-3')]['n'] < 3 * n),
            ('A2c leaves out recordings with no pulse term',
             res['measures'][('pooled', 'A2c')]['n'] < res['measures'][('pooled', 'A2b')]['n']),
            ('the S arms leave out recordings under 2 h of estimated sleep',
             res['measures'][('pooled', 'A2b-S')]['n'] < res['measures'][('pooled', 'A2b')]['n']
             and res['measures'][('pooled', 'A1-3S')]['n'] == res['measures'][('pooled', 'A2b-S')]['n']),
            ('S figures are marked for ucd, isl and pooled, and not for psga',
             sum(1 for ln in marked_lines if ln.startswith('| A2b-S' + MARK)) >= 6
             and any(ln.startswith('| A2b-S |') for ln in marked_lines)),
            ('the secondary-only set is scored', res['measures'][('apsaa', 'A2b')]['n'] == n),
            ('the final-objects table marks the S arm',
             any(ln.startswith('| A2b-S' + MARK + ' | odi3u_s, ') for ln in res['tables'].split('\n'))
             and not any(ln.startswith('| A2b-S | odi3u_s, ') for ln in res['tables'].split('\n'))),
            ('the per-recording file marks each row of a set the stager was fitted on, and no other row', _row_marks(argv[2])),
            ('both comparison tables state the recordings left out',
             len(res['paired_left']) == 2 + 4 * (len(ALL_ARMS) - 1)
             and all(n_in + sum(pl.values()) == total for n_in, pl, total in res['paired_left'].values())
             and res['paired_left'][('pooled', 'A2c')][1]['no estimate (A2c)'] > 0
             and res['paired_left'][('pooled', 'A2b')][1]['no reference'] > 0
             and sum(1 for ln in res['tables'].split('\n') if ln.startswith('| arm, against') and '| left out |' in ln) == 4
             and sum(1 for ln in res['tables'].split('\n') if ln.startswith('| held-out set | n | left out |')) == 1),
            ('drop branch: no final object saw the question set',
             all(QUESTION_SET not in o['seen_sets'] for o in drop['objects'].values())),
            ('drop branch: the tabled estimates of the other sets come from fits without the question set',
             all(drop['est'][RULE_ARM][i] == drop['without'][i] for i in not_q)),
            ('keep branch: the tabled estimates come from fits with the question set',
             res['rule_6_3'] != 'keep' or any(res['est'][RULE_ARM][i] != res['without'][i] for i in not_q)),
        ] + _gate_checks()
        ok = True
        for name, cond in checks:
            print('%s: %s' % ('ok  ' if cond else 'FAIL', name))
            ok = ok and bool(cond)
        print('checks %d, failed %d' % (len(checks), sum(1 for _, c in checks if not c)))
        return 0 if ok else 1
    if len(argv) == 7 and argv[1] == 'real':
        root, out, stamp_tool, text, sleep_path = argv[2:7]
        ok, why, sha = stamp_gate(stamp_tool, text)
        if not ok:
            print('stop: %s' % why)
            return 2
        if os.path.exists(out):
            print('stop: the out dir exists')
            return 2
        if not os.path.isfile(sleep_path):
            print('stop: the sleep-hours file is not there')
            return 2
        sleep, sleep_head = load_sleep(sleep_path)             # estimated sleep hours; this file holds no reference
        ok, why_s = stager_gate(sleep_head)
        if not ok:
            print('stop: %s' % why_s)
            return 2
        ok, why_t = table_gate(root)
        if not ok:
            print('stop: %s' % why_t)
            return 2
        if not claim_once(root, 'pre-statement sha256 %s' % sha):
            print('stop: a fit-side run was started before (marker file %s in the study root)' % MARKER)
            return 2
        rows, left = load_rows(root, sleep)
        no_s = sum(1 for r in rows if r.get('odi3u_s') is None)
        head = ('# Fit-side run\n\nPre-statement sha256 %s (%s). Rows %d. Left out before the run: %s. Rows with no S term: %d. '
                'Files of the stager (sha256, equal to the pinned values): %s. Reference tables (sha256, equal to the pinned '
                'values): %s.') % (
            sha, why, len(rows), ', '.join('%s %d' % kv for kv in sorted(left.items())) or 'none', no_s,
            ', '.join('%s %s' % (k, v[:16]) for k, v in sorted(sleep_head['hashes'].items())),
            ', '.join('%s %s' % (k, v[:16]) for k, v in sorted(TABLE_SHA256.items())))
        run(rows, out, header=head)
        print('done: %d rows; tables in the out dir' % len(rows))
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
