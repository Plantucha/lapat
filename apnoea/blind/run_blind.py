#!/usr/bin/env python3
# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""run_blind.py -- Lapat (apnoea severity from one-hertz oximetry): the blind read (section 8 of the study
pre-statement).

  python3 -I -B run_blind.py synthetic <out dir> [persons per cohort]
        plumbing check on made-up rows, and the checks of the start rules; reads no recording
  python3 -I -B run_blind.py check <table>
        the form of the table and of the series files; uses no reference value and no series value; may run again
  python3 -I -B run_blind.py real <table> <objects dir> <out dir> <stamp tool> <stamped pre-statement of the read> <marker dir>

The table (tab-separated, one line per recording, this header): stratum, cohort, person, rec, age, sex, ref_primary,
ref_secondary, series. `stratum` is the unit inside which persons are drawn again: it is the cohort of rule 8.4 (one
study; two visits of one study are one stratum). `cohort` is only the group of a descriptive table (a visit); where
a study has one visit the two names are the same. Both names are small letters, digits and hyphens. `person` is a key that is the same for all recordings of one person in a
stratum; `age` in years, or empty where it is not stored; `sex` F, M or empty; the two references in events an hour,
or empty; `series` the path of a file with two arrays, `spo2` and `pulse`, one value each second, a missing second
as not-a-number (the form of the stored series of the fit side). A path that is not absolute is taken from the folder
of the table.

The real run starts only when: the stamp tool verifies the stamps of the text; the text names, each in one line
with the name of the file, the SHA-256 of this file, of the three estimator files and of each frozen object; the frozen objects are the pinned files; the table and
the series files have the right form. Then it writes a marker file in the marker dir, before it uses a reference;
a second start finds the marker and stops. The marker guards against a second start by accident only.

`tables.md` holds no line of one recording and no figure of a group with fewer than 10 recordings. The two answers
and the recommendation are words and are printed in every case; the interval of a test with fewer than 10
recordings and the bias figures of a top band with fewer than 10 recordings are not printed.
Status of the real mode: 0 done; 2 a stop before the marker; 3 a stop after the marker.
`rows-PER-RECORDING.tsv` is per recording: it stays in the out dir, with the session that ran the read.
"""
import csv
import hashlib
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
EST_DIR = os.path.join(os.path.dirname(HERE), 'estimator')
sys.path.insert(0, EST_DIR)
import est as E      # noqa: E402
import fit as F      # noqa: E402
import score as S    # noqa: E402

COLUMNS = ('stratum', 'cohort', 'person', 'rec', 'age', 'sex', 'ref_primary', 'ref_secondary', 'series')
FIXED_ARMS = ('A0', 'A1-3', 'A1-4', 'A1-3g', 'A1-4g')
FITTED_ARMS = ('A2a', 'A2b', 'A2a-g', 'A2b-g', 'A2c')          # no S arm on the blind side (section 8)
if tuple(F.FIXED) != FIXED_ARMS or tuple(F.ARMS) != FITTED_ARMS:
    raise RuntimeError('the arms of fit.py are not the arms of the blind read')
ALL_ARMS = FIXED_ARMS + FITTED_ARMS
BASE_ARM = 'A1-3'
Q1_ARMS = ('A2b', 'A1-3')          # Spearman of the first minus Spearman of the second
Q2_ARMS = ('A0', 'A2a')            # median absolute error of the first minus that of the second
FIT_SETS = ('apsaa', 'isl', 'psga', 'ucd')      # a stratum must not carry the name of an open set of the study
ADULT_AGE = 18.0
MIN_MEASURED = 7200                # seconds of measured oximetry (2 h), after the whole-percent rule
MIN_CELL = 10                      # a group with fewer recordings gets no figure in tables.md
LEVEL_DESCRIPTIVE = 95.0           # every interval that is not one of the two primary tests
SHARE_CUT = 0.95
AGE_GROUPS = (('age 18 to 39', 18.0, 40.0), ('age 40 to 64', 40.0, 65.0), ('age 65 and over', 65.0, float('inf')))
BAND_NAMES = ('under 5', '5 to under 15', '15 to under 30', '30 and over')
CI_MEASURES = ('spearman', 'bias', 'median_abs_error', 'kappa', 'sensitivity', 'specificity')
MARKER = 'blind-read.started'
ROWS_NAME = 'rows-PER-RECORDING.tsv'
LIST_NAME = 'TEXTS.sha256'
# The pins of the real run (SHA-256). The stamp tool is pre-statements/stamp.py of the repository.
STAMP_TOOL_SHA256 = '86bb8b05ffe26807cc714cb6bee133197f580d0ff6f28370265ef4022b56a17d'
OBJECT_SHA256 = {
    'A2a': 'dbdeaf170c54ceaa795c15c83b107c4fcb55bd3fac61626e96eeb04c01f3b923',
    'A2b': 'c376104d90bc576e489f6f160d8d2fba699345cdad7eabd25963287eaac6139f',
    'A2a-g': 'd451cd17dd0dfaf6b61be3438adee0d5a833b679d939192b3918b2c543acdff0',
    'A2b-g': '6810742ec17f6000a9ce80a16891aa1b4471eb72d1c57534cd1ca4773cf55c1b',
    'A2c': '3e2e9267e723bed94b06ef4ddf4988d98ec8a2215f79acfdc1994ba6ac33605f',
}
CODE_FILES = (os.path.abspath(__file__), os.path.join(EST_DIR, 'est.py'), os.path.join(EST_DIR, 'fit.py'),
              os.path.join(EST_DIR, 'score.py'))
STAMPS_LINE = re.compile(r'stamp: (\d+) stamps of (\d+) files checked$')
ALL_HOLD = 'stamp: all checks hold'
NUMBER = re.compile(r'^[0-9]+(\.[0-9]+)?$')
NAME = re.compile(r'^[a-z0-9][a-z0-9-]*$')       # a stratum and a cohort
MAX_REFERENCE = 1000.0                           # events an hour; a larger cell is a fault of form


def _num(v):
    return v is not None and isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _f(text):
    """A cell of the table as a number: plain decimal digits only; anything else, and the empty cell, is None."""
    if text is None or not NUMBER.match(text):
        return None
    v = float(text)
    return v if math.isfinite(v) else None


def _sha_file(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def progress(text):
    sys.stderr.write('%s %s\n' % (time.strftime('%H:%M:%S'), text))
    sys.stderr.flush()


# ---- the start rules ----

def stamp_gate(stamp_tool, text, pinned=STAMP_TOOL_SHA256):
    """Returns (ok, reason, SHA-256 of the text). All of these must hold: the stamp tool is the pinned file of the
    repository; the text is a file in the folder of the stamp tool; the text does not hold the word "draft", in any
    letter case; the list of stamped texts of that folder names it with its SHA-256; the stamp tool, run as
    `verify <text>`, ends with status 0, counts at least one checked stamp, prints no failed check and says that all
    checks hold. `pinned` is an argument only so that the checks of this gate can run on made-up tools; `main` never
    passes it."""
    if not os.path.isfile(stamp_tool):
        return False, 'the stamp tool is not there', None
    if _sha_file(stamp_tool) != pinned:
        return False, 'the stamp tool is not the pinned file of the repository', None
    if not os.path.isfile(text) or os.path.getsize(text) == 0:
        return False, 'the text is not there', None
    folder = os.path.dirname(os.path.abspath(stamp_tool))
    if os.path.dirname(os.path.abspath(text)) != folder:
        return False, 'the text is not in the folder of the stamp tool', None
    with open(text, 'rb') as f:
        data = f.read()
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


def _named(text_path):
    """hash -> the file names that stand in one line with it. A hash is a word of 64 hexadecimal digits; a file name
    is the last part of a word of letters, digits, dots, hyphens, underscores and slashes."""
    with open(text_path, 'rb') as f:
        data = f.read().decode('utf-8', 'replace')
    out = {}
    for line in data.splitlines():
        for h in re.findall(r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])', line):
            out.setdefault(h, set()).update(os.path.basename(w) for w in re.findall(r'[A-Za-z0-9._/-]+', line))
    return out


def code_gate(text_path, files=CODE_FILES):
    """The stamped text of the read names the SHA-256 of this file and of each estimator file, as they are on disk,
    each in one line with the name of the file."""
    named = _named(text_path)
    for p in files:
        if not os.path.isfile(p):
            return False, 'a code file is not there: %s' % os.path.basename(p)
        if os.path.basename(p) not in named.get(_sha_file(p), ()):
            return False, 'the stamped text does not name the hash of %s' % os.path.basename(p)
    return True, 'the stamped text names the code files'


def object_gate(obj_dir, text_path, pinned=None):
    """Each frozen object is the pinned file, the stamped text names its SHA-256 in one line with its file name, its
    own hash holds and it is of its arm. Returns (ok, reason, objects). `pinned` is an argument only for the checks of this gate."""
    pinned = OBJECT_SHA256 if pinned is None else pinned
    named = _named(text_path)
    objects = {}
    for arm in FITTED_ARMS:
        p = os.path.join(obj_dir, arm + '.json')
        if not os.path.isfile(p):
            return False, 'no object file of arm %s' % arm, None
        sha = _sha_file(p)
        if sha != pinned.get(arm):
            return False, 'the object file of arm %s is not the pinned one' % arm, None
        if arm + '.json' not in named.get(sha, ()):
            return False, 'the stamped text does not name the object file of arm %s' % arm, None
        try:
            obj = F.load_object(p)
        except (F.ObjectError, ValueError) as e:
            return False, 'the object of arm %s is damaged (%s)' % (arm, e), None
        if obj['arm'] != arm:
            return False, 'the object file of arm %s holds another arm' % arm, None
        objects[arm] = obj
    return True, 'the frozen objects are the pinned ones and the text names them', objects


def claim_once(folder, note):
    """The one-shot marker of the real run. False if a read was started before."""
    try:
        f = open(os.path.join(folder, MARKER), 'x')
    except FileExistsError:
        return False
    with f:
        f.write('%s %s\n' % (time.strftime('%Y-%m-%d %H:%M:%S %Z'), note))
    return True


# ---- the table ----

class TableError(Exception):
    """The table does not have the stated form."""


def read_table(path):
    try:
        with open(path, newline='', encoding='utf-8') as f:
            rd = csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)
            if rd.fieldnames is None or tuple(rd.fieldnames) != COLUMNS:
                raise TableError('the first line of the table is not the stated header')
            return list(rd)
    except (OSError, UnicodeDecodeError, csv.Error):
        raise TableError('the table cannot be read')


def check_table(raw):
    """Faults of form, as (line number, reason). No fault text holds a value of the table. A reference cell is only
    tested for its form (empty, or plain decimal digits)."""
    faults = []
    stratum_of = {}
    seen = set()
    if not raw:
        faults.append((1, 'the table has no line'))
    for k, r in enumerate(raw):
        line = k + 2
        if None in r or any(r.get(c) is None for c in COLUMNS):
            faults.append((line, 'the line does not have nine cells'))
            continue
        for c in ('stratum', 'cohort', 'person', 'rec', 'series'):
            if not r[c] or r[c] != r[c].strip():
                faults.append((line, 'an empty cell, or a blank at an end: %s' % c))
        for c in ('stratum', 'cohort'):
            if r[c] and not NAME.match(r[c]):
                faults.append((line, 'a name that is not small letters, digits and hyphens: %s' % c))
        if r['stratum'] in FIT_SETS or r['cohort'] in FIT_SETS:
            faults.append((line, 'a stratum or a cohort with the name of an open set of the study'))
        if r['cohort'] == 'pooled':
            faults.append((line, 'a cohort with the name pooled'))
        if stratum_of.setdefault(r['cohort'], r['stratum']) != r['stratum']:
            faults.append((line, 'a cohort in two strata'))
        if (r['cohort'], r['rec']) in seen:
            faults.append((line, 'a recording named twice in one cohort'))
        seen.add((r['cohort'], r['rec']))
        if r['age'] != '' and (_f(r['age']) is None or _f(r['age']) > 130):
            faults.append((line, 'an age that is not a plain number up to 130'))
        if r['sex'] not in ('', 'F', 'M'):
            faults.append((line, 'a sex cell that is not F, M or empty'))
        for c in ('ref_primary', 'ref_secondary'):
            if r[c] != '' and (_f(r[c]) is None or _f(r[c]) > MAX_REFERENCE):
                faults.append((line, 'a reference cell that is not empty and not a plain number up to 1000: %s' % c))
    return faults


def series_path(table_path, cell):
    return cell if os.path.isabs(cell) else os.path.join(os.path.dirname(os.path.abspath(table_path)), cell)


def series_fault(path):
    """None, 'absent', or the reason why the file does not have the stated form. Reads no value."""
    import numpy as np
    if not os.path.isfile(path):
        return 'absent'
    try:
        z = np.load(path, allow_pickle=False)
        if 'spo2' not in z.files or 'pulse' not in z.files:
            return 'a series file without the two arrays'
        s, p = z['spo2'], z['pulse']
    except Exception:                                  # a file that is not an array file, or a damaged one
        return 'a series file that cannot be read'
    if s.ndim != 1 or p.ndim != 1 or s.dtype.kind != 'f' or p.dtype.kind != 'f':
        return 'a series that is not one row of floating-point numbers'
    if len(p) not in (0, len(s)):
        return 'a pulse series of another length than the saturation series'
    return None


def check_series(table_path, raw):
    """(faults as (line number, reason), count of absent files). An absent file is not a fault: the recording is
    left out and counted."""
    faults = []
    absent = 0
    for k, r in enumerate(raw):
        why = series_fault(series_path(table_path, r['series']))
        if why == 'absent':
            absent += 1
        elif why is not None:
            faults.append((k + 2, why))
    return faults, absent


def terms_from_file(table_path):
    def terms_of(r):
        import numpy as np
        p = series_path(table_path, r['series'])
        if not os.path.isfile(p):
            return None
        z = np.load(p, allow_pickle=False)
        return E.terms(z['spo2'].tolist(), z['pulse'].tolist())
    return terms_of


def build_rows(raw, terms_of):
    """Rows of the recordings that enter, and the count of recordings left out, by cohort and reason. The first
    reason that holds, in this order: under 18; no stored series; under 2 h of measured oximetry."""
    rows = []
    left = {}
    no_age = {}

    def out(cohort, why):
        left[(cohort, why)] = left.get((cohort, why), 0) + 1

    for r in raw:
        age = _f(r['age'])
        if age is not None and age < ADULT_AGE:
            out(r['cohort'], 'under 18')
            continue
        t = terms_of(r)
        if t is None:
            out(r['cohort'], 'no stored series')
            continue
        if not _num(t.get('n_measured')) or t['n_measured'] < MIN_MEASURED:
            out(r['cohort'], 'under 2 h of measured oximetry')
            continue
        if age is None:
            no_age[r['cohort']] = no_age.get(r['cohort'], 0) + 1
        row = dict(t)
        row.update({'id': '%s/%s' % (r['cohort'], r['rec']), 'set': r['stratum'], 'cohort': r['cohort'],
                    'person': r['person'], 'age': age, 'sex': r['sex'],
                    'ref': _f(r['ref_primary']), 'ref2': _f(r['ref_secondary'])})
        rows.append(row)
    return rows, left, no_age


# ---- figures ----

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


def paired_left(rows, est_a, est_b, name_a, name_b, key='ref'):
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


def subject_strata(rows, est, key='ref', est_b=None):
    """{stratum: list of subjects}; a subject is the list of the items of one person's recordings that enter. The
    order is fixed: strata by name (in the bootstrap), persons by key, recordings by id. A person with no recording
    that enters is not a subject. An item is (estimate, reference), or (estimate a, estimate b, reference)."""
    by = {}
    for r in sorted(rows, key=lambda r: (r['set'], r['person'], r['id'])):
        e = est.get(r['id'])
        if not _num(r.get(key)) or not _num(e):
            continue
        if est_b is None:
            item = (e, r[key])
        else:
            b = est_b.get(r['id'])
            if not _num(b):
                continue
            item = (e, b, r[key])
        by.setdefault(r['set'], {}).setdefault(r['person'], []).append(item)
    return {s: [by[s][p] for p in sorted(by[s])] for s in by}


def items_of(strata):
    return [it for s in sorted(strata) for sub in strata[s] for it in sub]


def boot_many(strata, stats, n_boot, level):
    """Several statistics on the resamples of ONE call of the bootstrap by person of score.py: {name: result in the
    form of score.bootstrap}. Each call of that bootstrap starts from the same seed, so this gives the figures of one
    call per statistic; the known-answer test compares the two."""
    names = list(stats)
    seen = []

    def stat(items):
        seen.append([stats[m](items) for m in names])
        return 0.0

    S.bootstrap_subjects(strata, stat, n_boot=n_boot, level=level)
    if len(seen) != n_boot + 1:
        raise RuntimeError('the bootstrap did not call the statistic once per resample and once on all recordings')
    tail = (100.0 - level) / 2
    out = {}
    for k, m in enumerate(names):
        vals = [row[k] for row in seen[:-1] if row[k] is not None]
        out[m] = {'point': seen[-1][k], 'low': S.percentile(vals, tail), 'high': S.percentile(vals, 100.0 - tail),
                  'n_boot': n_boot, 'no_value': n_boot - len(vals)}
    return out


def _fmt(v, nd=2):
    return 'n/a' if v is None else ('%.*f' % (nd, v))


def _ci(b, nd=2):
    text = '%s (%s to %s)' % (_fmt(b['point'], nd), _fmt(b['low'], nd), _fmt(b['high'], nd))
    if b.get('no_value'):
        text += ' [%d of %d resamples with no value]' % (b['no_value'], b['n_boot'])
    return text


def _left(left):
    return ', '.join('%s %d' % kv for kv in sorted(left.items()) if kv[1]) or '0'


def _n(n):
    return str(n) if n >= MIN_CELL else 'under %d' % MIN_CELL


def primary_tests(rows, est, n_boot):
    """Rules 8.4 and 8.5: the two tests, the bias condition and the recommendation."""
    level = S.LEVEL_PRIMARY
    st1 = subject_strata(rows, est[Q1_ARMS[0]], est_b=est[Q1_ARMS[1]])
    st2 = subject_strata(rows, est[Q2_ARMS[0]], est_b=est[Q2_ARMS[1]])
    q1 = S.bootstrap_subjects(st1, S.paired_difference(S.spearman), n_boot=n_boot, level=level)
    q2 = S.bootstrap_subjects(st2, S.paired_difference(S.median_abs_error), n_boot=n_boot, level=level)
    items = items_of(st1)
    bias_ok = S.bias_not_larger(items)
    return {'q1': q1, 'q2': q2, 'bias_ok': bias_ok, 'read_out': S.read_out(q1['low'], q2['low'], bias_ok),
            'n1': len(items), 'persons1': sum(len(v) for v in st1.values()),
            'n2': len(items_of(st2)), 'persons2': sum(len(v) for v in st2.values()),
            'left1': paired_left(rows, est[Q1_ARMS[0]], est[Q1_ARMS[1]], *Q1_ARMS),
            'left2': paired_left(rows, est[Q2_ARMS[0]], est[Q2_ARMS[1]], *Q2_ARMS),
            'top_n': sum(1 for it in items if it[2] >= S.TOP_BAND),
            'top_a': S.top_band_bias([(it[0], it[2]) for it in items]),
            'top_b': S.top_band_bias([(it[1], it[2]) for it in items])}


def run(rows, left, no_age, objects, out_dir, n_boot=S.N_BOOT, header=''):
    os.makedirs(out_dir)                               # an existing folder stops the run
    res = {'n_rows': len(rows)}
    est = {}
    for arm in FIXED_ARMS:
        est[arm] = {r['id']: F.fixed_estimate(arm, r) for r in rows}
    for arm in FITTED_ARMS:
        est[arm] = {r['id']: F.predict(objects[arm], r['set'], r) for r in rows}
    cohorts = sorted({r['cohort'] for r in rows})
    strata = sorted({r['set'] for r in rows})
    persons = len({(r['set'], r['person']) for r in rows})
    L = [header, '',
         'Recordings that enter: %d, of %d persons, in %d cohorts and %d strata. Resamples: %d, seed %d, persons drawn '
         'again within each stratum. Level of the two primary tests: %g %%; of every other interval: %g %%. A group '
         'with fewer than %d recordings gets no figure.'
         % (len(rows), persons, len(cohorts), len(strata), n_boot, S.SEED, S.LEVEL_PRIMARY, LEVEL_DESCRIPTIVE, MIN_CELL),
         '']

    # left out before any estimate
    L += ['## Recordings left out before any estimate', '', '| cohort | reason | recordings |', '|---|---|---|']
    for (cohort, why), n in sorted(left.items()):
        L.append('| %s | %s | %d |' % (cohort, why, n))
    for cohort, n in sorted(no_age.items()):
        L.append('| %s | kept, age not stored | %d |' % (cohort, n))
    L.append('')

    # 8.4 and 8.5
    progress('primary tests')
    pt = primary_tests(rows, est, n_boot)
    res['primary'] = pt
    ro = pt['read_out']
    # the answers and the recommendation are words and are always printed; a figure of under 10 recordings is not
    small1, small2, small_top = pt['n1'] < MIN_CELL, pt['n2'] < MIN_CELL, pt['top_n'] < MIN_CELL
    no_fig = 'not printed (under %d recordings)' % MIN_CELL
    L += ['## Primary tests (rule 8.4) and the recommendation (rule 8.5)', '',
          '| test | recordings | persons | left out | difference (%g %% interval) | answer |' % S.LEVEL_PRIMARY, '|---|---|---|---|---|---|',
          '| Q1: Spearman of %s minus Spearman of %s | %s | %s | %s | %s | %s |'
          % (Q1_ARMS[0], Q1_ARMS[1], _n(pt['n1']), _n(pt['persons1']), _left(pt['left1']),
             no_fig if small1 else _ci(pt['q1'], 3), ro['q1']),
          '| Q2: median absolute error of %s minus that of %s | %s | %s | %s | %s | %s |'
          % (Q2_ARMS[0], Q2_ARMS[1], _n(pt['n2']), _n(pt['persons2']), _left(pt['left2']),
             no_fig if small2 else _ci(pt['q2']), ro['q2']),
          '',
          'Bias at a reference of %g or over, on the %s recordings of test Q1 in that band: %s. The bias condition %s.'
          % (S.TOP_BAND, _n(pt['top_n']),
             no_fig if small_top else '%s %s, %s %s' % (Q1_ARMS[0], _fmt(pt['top_a']), Q1_ARMS[1], _fmt(pt['top_b'])),
             'holds' if ro['bias_condition'] else 'does not hold'),
          '', 'Recommended by rule 8.5: **%s**.' % ro['recommended'], '']

    # the two tests with each stratum left out in turn: descriptive, rule 8.5 does not read this block
    res['left_out'] = {}
    L += ['## The primary tests with one stratum left out (descriptive)', '',
          'Rule 8.5 does not read this block. Each line holds the two tests of rule 8.4 on the recordings of all strata '
          'but the one that the line names.', '']
    if len(strata) < 2:
        L += ['One stratum only: no line.', '']
    else:
        L += ['| stratum left out | Q1: recordings | Q1: difference (%g %% interval) | Q2: recordings | Q2: difference (%g %% interval) | bias condition |'
              % (S.LEVEL_PRIMARY, S.LEVEL_PRIMARY), '|---|---|---|---|---|---|']
        for s in strata:
            progress('primary tests, one stratum left out')
            po = primary_tests([r for r in rows if r['set'] != s], est, n_boot)
            res['left_out'][s] = po
            L.append('| %s | %s | %s | %s | %s | %s |' % (
                s, _n(po['n1']), no_fig if po['n1'] < MIN_CELL else _ci(po['q1'], 3),
                _n(po['n2']), no_fig if po['n2'] < MIN_CELL else _ci(po['q2']), 'holds' if po['bias_ok'] else 'does not hold'))
        L.append('')

    # section 7, against the primary reference
    L += ['## Figures against the primary reference (descriptive)', '']
    res['measures'] = {}
    groups = [(c, [r for r in rows if r['cohort'] == c]) for c in cohorts] + [('pooled', rows)]
    for gname, grows in groups:
        progress('group %s' % gname)
        L += ['### %s' % gname, '',
              '| arm | n | left out | Spearman | bias | limits of agreement | median abs. error | band kappa | sens. at 15 | spec. at 15 |',
              '|---|---|---|---|---|---|---|---|---|---|']
        for arm in ALL_ARMS:
            pr, lf = pairs(grows, est[arm])
            res['measures'][(gname, arm)] = {'n': len(pr)}
            if len(pr) < MIN_CELL:
                L.append('| %s | %s | %s |%s' % (arm, _n(len(pr)), _left(lf), ' n/a |' * 7))
                continue
            ci = boot_many(subject_strata(grows, est[arm]), {m: S.MEASURES[m] for m in CI_MEASURES}, n_boot, LEVEL_DESCRIPTIVE)
            loa = S.limits_of_agreement(pr)
            res['measures'][(gname, arm)].update({m: ci[m] for m in CI_MEASURES})
            L.append('| %s | %d | %s | %s | %s | %s | %s | %s | %s | %s |' % (
                arm, len(pr), _left(lf), _ci(ci['spearman'], 3), _ci(ci['bias']),
                'n/a' if loa is None else '%.2f to %.2f' % loa, _ci(ci['median_abs_error']), _ci(ci['kappa'], 3),
                _ci(ci['sensitivity'], 3), _ci(ci['specificity'], 3)))
        L += ['', '| arm, against %s | n (both arms) | left out | Spearman difference | median abs. error difference |' % BASE_ARM,
              '|---|---|---|---|---|']
        for arm in ALL_ARMS:
            if arm == BASE_ARM:
                continue
            st = subject_strata(grows, est[arm], est_b=est[BASE_ARM])
            n_in = len(items_of(st))
            pl = paired_left(grows, est[arm], est[BASE_ARM], arm, BASE_ARM)
            if n_in < MIN_CELL:
                L.append('| %s | %s | %s | n/a | n/a |' % (arm, _n(n_in), _left(pl)))
                continue
            d = boot_many(st, {'spearman': S.paired_difference(S.spearman), 'mae': S.paired_difference(S.median_abs_error)},
                          n_boot, LEVEL_DESCRIPTIVE)
            L.append('| %s | %d | %s | %s | %s |' % (arm, n_in, _left(pl), _ci(d['spearman'], 3), _ci(d['mae'])))
        L.append('')

    # splits (pooled, point figures)
    progress('splits')
    L += ['## Splits, pooled, point figures', '', '| split | arm | n | left out | Spearman | bias | median abs. error |', '|---|---|---|---|---|---|---|']
    splits = [('reference %s' % BAND_NAMES[b], [r for r in rows if _num(r.get('ref')) and S.band(r['ref']) == b]) for b in range(4)]
    splits += [('measured share 95 % and over', [r for r in rows if _num(r.get('measured_share')) and r['measured_share'] >= SHARE_CUT]),
               ('measured share under 95 %', [r for r in rows if _num(r.get('measured_share')) and r['measured_share'] < SHARE_CUT])]
    splits += [('sex %s' % s, [r for r in rows if r['sex'] == s]) for s in ('F', 'M')]
    splits += [(name, [r for r in rows if _num(r['age']) and lo <= r['age'] < hi]) for name, lo, hi in AGE_GROUPS]
    res['splits'] = {}
    for sname, srows in splits:
        for arm in ALL_ARMS:
            pr, lf = pairs(srows, est[arm])
            res['splits'][(sname, arm)] = len(pr)
            if len(pr) < MIN_CELL:
                L.append('| %s | %s | %s | %s | n/a | n/a | n/a |' % (sname, arm, _n(len(pr)), _left(lf)))
            else:
                L.append('| %s | %s | %d | %s | %s | %s | %s |' % (sname, arm, len(pr), _left(lf), _fmt(S.spearman(pr), 3),
                                                                   _fmt(S.bias(pr)), _fmt(S.median_abs_error(pr))))

    # secondary reference, point figures
    L += ['', '## Against the secondary reference, point figures', '',
          '| group | arm | n | left out | Spearman | bias | median abs. error | band kappa |', '|---|---|---|---|---|---|---|---|']
    for gname, grows in groups:
        for arm in ALL_ARMS:
            pr, lf = pairs(grows, est[arm], key='ref2')
            if len(pr) < MIN_CELL:
                L.append('| %s | %s | %s | %s | n/a | n/a | n/a | n/a |' % (gname, arm, _n(len(pr)), _left(lf)))
            else:
                L.append('| %s | %s | %d | %s | %s | %s | %s | %s |' % (
                    gname, arm, len(pr), _left(lf), _fmt(S.spearman(pr), 3), _fmt(S.bias(pr)),
                    _fmt(S.median_abs_error(pr)), _fmt(S.weighted_kappa(pr), 3)))

    with open(os.path.join(out_dir, 'tables.md'), 'x') as f:
        f.write('\n'.join(L) + '\n')
    lead = ['id', 'set', 'cohort', 'person', 'age', 'sex', 'ref', 'ref2']
    cols = lead + sorted({k for r in rows for k in r} - set(lead))
    with open(os.path.join(out_dir, ROWS_NAME), 'x', newline='') as f:        # per recording: stays in the out dir
        w = csv.writer(f, delimiter='\t')
        w.writerow(cols + ['est_' + a for a in ALL_ARMS])
        for r in rows:
            w.writerow([r.get(c) for c in cols] + [est[a].get(r['id']) for a in ALL_ARMS])
    res['est'] = est
    res['tables'] = '\n'.join(L)
    return res


# ---- made-up rows and the checks of the plumbing ----

def _made_up_terms(rng, sev, n_measured, with_rises):
    odi = 70 * sev * rng.uniform(0.7, 1.3)
    t = {'n_measured': n_measured, 'measured_share': rng.uniform(0.9, 1.0), 'odi3u_rate': round(odi, 1),
         'odi4u_rate': round(odi * 0.7, 1), 'odi3_rate': round(odi * 0.8, 1), 'odi4_rate': round(odi * 0.55, 1),
         'burden_u': odi * rng.uniform(0.5, 3.0), 'delta': 0.2 + sev * rng.uniform(0.2, 1.0), 't90': 30 * sev * rng.random(),
         'rises': 40 * rng.random() if with_rises else None}
    t['burden'] = t['burden_u'] * 0.8
    t['a0'] = round(t['odi4_rate'] * 1.1, 1)
    z = 0.4 + 0.6 * math.log1p(t['odi3u_rate']) + 0.25 * math.log1p(t['burden_u']) + rng.gauss(0, 0.25)
    return t, max(0.0, math.expm1(z))


def synthetic(n_per, seed=7):
    """Made-up objects (fitted on made-up rows of the three open sets), a made-up table and the terms of its lines."""
    rng = random.Random(seed)
    fit_rows = []
    for s in ('isl', 'psga', 'ucd'):
        for k in range(60):
            t, ref = _made_up_terms(rng, rng.uniform(0.0, 1.0), 25000, True)
            t.update({'id': '%s-%03d' % (s, k), 'set': s, 'ref': ref})
            fit_rows.append(t)
    objects = {arm: F.fit(arm, fit_rows)[0] for arm in FITTED_ARMS}
    raw = []
    terms = {}
    plan = (('alpha', 'alpha-1', n_per), ('alpha', 'alpha-2', n_per // 2), ('beta', 'beta', n_per), ('gamma', 'gamma', 6))
    for stratum, cohort, n in plan:
        for k in range(n):
            t, ref = _made_up_terms(rng, rng.uniform(0.0, 1.0), 5000 if k % 23 == 22 else 25000, k % 9 != 0)
            age = '15' if k % 13 == 12 else ('' if k % 29 == 28 else '%d' % rng.randrange(18, 86))
            r = {'stratum': stratum, 'cohort': cohort, 'person': 'p%04d' % k, 'rec': 'r%04d' % k, 'age': age,
                 'sex': '' if k % 31 == 30 else ('F' if k % 2 else 'M'),
                 'ref_primary': '' if k % 17 == 16 else '%.1f' % ref, 'ref_secondary': '%.1f' % (ref * 0.8),
                 'series': 'made-up'}
            raw.append(r)
            terms[(cohort, r['rec'])] = None if k % 37 == 36 else t
    return objects, raw, (lambda r: terms[(r['cohort'], r['rec'])])


def _gate_checks():
    """The start rules on made-up files."""
    out = []
    d = tempfile.mkdtemp()
    other = tempfile.mkdtemp()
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

    def gate(name, t):
        return stamp_gate(os.path.join(d, name), t, pinned=pin[name])

    status0 = 'the stamp tool ended with status 0 but did not report verified stamps'
    # made-up objects and a made-up text that names them and the code files
    objects, _, _ = synthetic(20)
    od = os.path.join(d, 'objects')
    os.makedirs(od)
    opin = {}
    for arm, obj in objects.items():
        F.save_object(obj, os.path.join(od, arm + '.json'))
        opin[arm] = _sha_file(os.path.join(od, arm + '.json'))
    text = os.path.join(d, 'text.md')
    code_lines = ''.join('- `apnoea/x/%s` `%s`\n' % (os.path.basename(p), _sha_file(p)) for p in CODE_FILES)
    object_lines = ''.join('| `%s.json` | %s |\n' % (a, h) for a, h in sorted(opin.items()))
    body = '# Pre-statement of the read\n\nA made-up text.\n\n' + code_lines
    open(text, 'w').write(body + object_lines)
    sha = _sha_file(text)
    lp = os.path.join(d, LIST_NAME)
    out.append(('stamp: refused, the text is not in the list of stamped texts', gate('yes.py', text)[0] is False))
    open(lp, 'w').write('%s  text.md\n' % sha)
    out.append(('stamp: started, listed text and the pinned stamp tool says yes', gate('yes.py', text) == (True, 'the stamp tool verifies the text', sha)))
    out.append(('stamp: refused, a tool that is not the pinned file of the repository (the pin of the real run)',
                stamp_gate(os.path.join(d, 'yes.py'), text)[:2] == (False, 'the stamp tool is not the pinned file of the repository')))
    out.append(('stamp: refused, status 0 and no output', gate('silent.py', text)[1].startswith(status0)))
    out.append(('stamp: refused, status 0 and no stamp counted', gate('nostamps.py', text)[1].startswith(status0)))
    out.append(('stamp: refused, status 0 and a failed line', gate('failline.py', text)[1].startswith(status0)))
    out.append(('stamp: refused, status 0 and another last line', gate('notlast.py', text)[1].startswith(status0)))
    out.append(('stamp: refused, the tool says no', gate('no.py', text)[1].startswith('the stamp tool does not verify the text')))
    out.append(('stamp: refused, no text', gate('yes.py', os.path.join(d, 'none.md'))[0] is False))
    draft = os.path.join(d, 'draft.md')
    open(draft, 'w').write(body + 'This is a Draft for review.\n')
    open(lp, 'a').write('%s  draft.md\n' % _sha_file(draft))
    out.append(('stamp: refused, a draft, even when listed', gate('yes.py', draft)[:2] == (False, 'the text is a draft')))
    far = os.path.join(other, 'text.md')
    shutil.copy(text, far)
    out.append(('stamp: refused, a text outside the folder of the stamp tool', gate('yes.py', far)[1] == 'the text is not in the folder of the stamp tool'))
    # the code files
    out.append(('code: a text that names the four code files passes', code_gate(text)[0] is True))
    bare = os.path.join(d, 'bare.md')
    open(bare, 'w').write('# Pre-statement of the read\n\nNo hash is named here.\n')
    out.append(('code: a text that names no hash is refused', code_gate(bare)[0] is False))
    part = os.path.join(d, 'part.md')
    open(part, 'w').write(''.join('- `%s` `%s`\n' % (os.path.basename(p), _sha_file(p)) for p in CODE_FILES[1:]))
    out.append(('code: a text without the hash of this file is refused',
                code_gate(part) == (False, 'the stamped text does not name the hash of %s' % os.path.basename(CODE_FILES[0]))))
    longer = os.path.join(d, 'longer.md')
    open(longer, 'w').write(''.join('- `%s` `%sab`\n' % (os.path.basename(p), _sha_file(p)) for p in CODE_FILES))
    nameless = os.path.join(d, 'nameless.md')
    open(nameless, 'w').write(''.join('- `%s`\n' % _sha_file(p) for p in CODE_FILES) + ''.join('- `%s`\n' % h for h in opin.values()))
    crossed = os.path.join(d, 'crossed.md')
    names = [os.path.basename(p) for p in CODE_FILES]
    arms = sorted(opin)
    open(crossed, 'w').write(''.join('- `%s` `%s`\n' % (names[k - 1], _sha_file(p)) for k, p in enumerate(CODE_FILES))
                             + ''.join('- `%s.json` `%s`\n' % (arms[k - 1], opin[a]) for k, a in enumerate(arms)))
    out.append(('code: a hash inside a longer word is not a named hash', code_gate(longer)[0] is False))
    out.append(('code: the hashes with no file name in their lines are refused', code_gate(nameless)[0] is False))
    out.append(('code: each hash in the line of another file is refused', code_gate(crossed)[0] is False))
    # the objects
    ok, why, got = object_gate(od, text, pinned=opin)
    out.append(('objects: made-up objects with their own pins, named by the text, pass', ok is True and sorted(got) == sorted(FITTED_ARMS)))
    out.append(('objects: the pins of the real run refuse made-up objects', object_gate(od, text)[0] is False))
    out.append(('objects: a text that does not name them is refused',
                object_gate(od, bare, pinned=opin)[1] == 'the stamped text does not name the object file of arm %s' % FITTED_ARMS[0]))
    out.append(('objects: the hashes with no file name in their lines are refused',
                object_gate(od, nameless, pinned=opin)[1] == 'the stamped text does not name the object file of arm %s' % FITTED_ARMS[0]))
    out.append(('objects: each hash in the line of another object is refused', object_gate(od, crossed, pinned=opin)[0] is False))
    last = os.path.join(od, FITTED_ARMS[-1] + '.json')
    keep = open(last).read()
    open(last, 'w').write(keep.replace('"arm"', ' "arm"', 1))
    out.append(('objects: one changed file is refused', object_gate(od, text, pinned=opin)[1] == 'the object file of arm %s is not the pinned one' % FITTED_ARMS[-1]))
    swapped = dict(opin)
    shutil.copy(os.path.join(od, 'A2a.json'), last)
    swapped[FITTED_ARMS[-1]] = opin['A2a']
    out.append(('objects: the file of another arm under this name is refused: the text does not name it under this name',
                object_gate(od, text, pinned=swapped)[1] == 'the stamped text does not name the object file of arm %s' % FITTED_ARMS[-1]))
    both = os.path.join(d, 'both.md')
    open(both, 'w').write(open(text).read() + '| `%s.json` | %s |\n' % (FITTED_ARMS[-1], opin['A2a']))
    out.append(('objects: the file of another arm under this name is refused, even when pinned and named under this name',
                object_gate(od, both, pinned=swapped)[1] == 'the object file of arm %s holds another arm' % FITTED_ARMS[-1]))
    os.remove(last)
    out.append(('objects: a missing file is refused', object_gate(od, text, pinned=opin)[1] == 'no object file of arm %s' % FITTED_ARMS[-1]))
    out.append(('the marker: the first claim holds', claim_once(other, 'made-up') is True))
    out.append(('the marker: a second claim is refused', claim_once(other, 'made-up') is False))
    for folder in (d, other):
        shutil.rmtree(folder)
    return out


def _table_checks():
    _, raw, _ = synthetic(20)
    out = [('table: the made-up table has no fault', check_table(raw) == [])]

    def one(change, reason):
        rows = [dict(r) for r in raw]
        change(rows)
        got = [why for _, why in check_table(rows)]
        return any(why.startswith(reason) for why in got)

    def setcell(k, c, v):
        def change(rows):
            rows[k][c] = v
        return change

    out += [
        ('table: a stratum named as an open set is a fault', one(setcell(3, 'stratum', 'psga'), 'a stratum or a cohort with the name')),
        ('table: a cohort named as an open set is a fault', one(lambda rows: [r.update(cohort='ucd') for r in rows if r['cohort'] == 'gamma'], 'a stratum or a cohort with the name')),
        ('table: an open set in capital letters is a fault', one(setcell(3, 'stratum', 'UCD'), 'a name that is not')),
        ('table: a cohort name in quotation marks is a fault', one(setcell(3, 'cohort', '"' + raw[3]['cohort'] + '"'), 'a name that is not')),
        ('table: a cohort name with a slash is a fault', one(setcell(3, 'cohort', 'a/b'), 'a name that is not')),
        ('table: a reference over 1000 is a fault', one(setcell(3, 'ref_primary', '1000.5'), 'a reference cell')),
        ('table: a reference of exactly 1000 is no fault', check_table([dict(raw[0], ref_primary='1000')]) == []),
        ('table: a cohort in two strata is a fault', one(setcell(3, 'stratum', 'beta'), 'a cohort in two strata')),
        ('table: a recording named twice is a fault', one(setcell(3, 'rec', raw[2]['rec']), 'a recording named twice')),
        ('table: an age with a sign is a fault', one(setcell(3, 'age', '-4'), 'an age that is not')),
        ('table: an age in words is a fault', one(setcell(3, 'age', '90+'), 'an age that is not')),
        ('table: a reference cell with text is a fault', one(setcell(3, 'ref_primary', 'NA'), 'a reference cell')),
        ('table: a reference cell nan is a fault', one(setcell(3, 'ref_secondary', 'nan'), 'a reference cell')),
        ('table: a reference cell with a sign is a fault', one(setcell(3, 'ref_primary', '-1'), 'a reference cell')),
        ('table: an empty person key is a fault', one(setcell(3, 'person', ''), 'an empty cell')),
        ('table: a sex cell in small letters is a fault', one(setcell(3, 'sex', 'f'), 'a sex cell')),
        ('table: a short line is a fault', one(setcell(3, 'series', None), 'the line does not have nine cells')),
        ('table: a cohort named pooled is a fault', one(lambda rows: [r.update(cohort='pooled') for r in rows if r['cohort'] == 'gamma'], 'a cohort with the name pooled')),
        ('table: no line is a fault', [why for _, why in check_table([])] == ['the table has no line']),
        ('table: no fault text holds a cell value', all('15.5' not in why for _, why in check_table([dict(raw[0], ref_primary='x15.5')]))),
    ]
    return out


def real_mode(table, obj_dir, out, stamp_tool, text, marker_dir, stamp_pin=STAMP_TOOL_SHA256, object_pin=None, n_boot=S.N_BOOT):
    """The real run. Status 0: done. Status 2: a stop before the marker. Status 3: a stop after the marker. The last
    three arguments are there only so that the checks can run on made-up files; `main` never passes them."""
    object_pin = OBJECT_SHA256 if object_pin is None else object_pin
    ok, why, sha = stamp_gate(stamp_tool, text, pinned=stamp_pin)
    if not ok:
        print('stop: %s' % why)
        return 2
    ok, why_c = code_gate(text)
    if not ok:
        print('stop: %s' % why_c)
        return 2
    ok, why_o, objects = object_gate(obj_dir, text, pinned=object_pin)
    if not ok:
        print('stop: %s' % why_o)
        return 2
    if os.path.exists(out):
        print('stop: the out dir exists')
        return 2
    if not os.path.isdir(marker_dir):
        print('stop: the marker dir is not there')
        return 2
    try:
        raw = read_table(table)
    except TableError as e:
        print('stop: %s' % e)
        return 2
    faults = check_table(raw)
    sf, absent = ([], 0) if faults else check_series(table, raw)
    if faults or sf:
        print('stop: the table or a series file does not have the stated form (%d and %d faults); see the check mode' % (len(faults), len(sf)))
        return 2
    table_sha = _sha_file(table)
    if not claim_once(marker_dir, 'pre-statement sha256 %s, table sha256 %s' % (sha, table_sha)):
        print('stop: a blind read was started before (marker file %s in the marker dir)' % MARKER)
        return 2
    try:
        progress('terms of %d recordings' % len(raw))
        rows, left, no_age = build_rows(raw, terms_from_file(table))
        head = ('# Blind read\n\nPre-statement of the read sha256 %s (%s). Table sha256 %s, lines %d. Frozen objects (sha256, '
                'equal to the pinned values): %s. Code files (sha256, named by the pre-statement): %s.') % (
            sha, why, table_sha, len(raw), ', '.join('%s %s' % (a, object_pin[a][:16]) for a in FITTED_ARMS),
            ', '.join('%s %s' % (os.path.basename(p), _sha_file(p)[:16]) for p in CODE_FILES))
        run(rows, left, no_age, objects, out, n_boot=n_boot, header=head)
    except Exception as e:                             # no text of the error: it could hold a path or a value
        print('stop after the marker: an error of the kind %s; the marker stays' % type(e).__name__)
        return 3
    print('done: %d rows; tables in the out dir' % len(rows))
    return 0


def main(argv):
    if len(argv) >= 3 and argv[1] == 'synthetic':
        n = int(argv[3]) if len(argv) > 3 else 120
        objects, raw, terms_of = synthetic(n)
        rows, left, no_age = build_rows(raw, terms_of)
        res = run(rows, left, no_age, objects, argv[2], n_boot=200, header='# SYNTHETIC rows: a plumbing check, no recording was read')
        pt = res['primary']
        tables = res['tables']
        n_raw = len(raw)
        by_reason = {}
        for (_, why), c in left.items():
            by_reason[why] = by_reason.get(why, 0) + c
        st = subject_strata(rows, res['est']['A2b'])
        direct = S.bootstrap_subjects(st, S.spearman, n_boot=200, level=LEVEL_DESCRIPTIVE)
        many = res['measures'][('pooled', 'A2b')]['spearman']
        two = [sub for sub in st['alpha'] if len(sub) == 2]
        with open(os.path.join(argv[2], ROWS_NAME)) as f:
            n_file = sum(1 for _ in f) - 1
        checks = [
            ('every line of the table is a row or is left out with a reason', len(rows) + sum(left.values()) == n_raw),
            ('the three reasons occur: under 18, no stored series, under 2 h',
             all(by_reason.get(w, 0) > 0 for w in ('under 18', 'no stored series', 'under 2 h of measured oximetry'))),
            ('no row of a person under 18, and rows with no stored age are kept and counted',
             all(r['age'] is None or r['age'] >= 18 for r in rows) and sum(no_age.values()) == sum(1 for r in rows if r['age'] is None) > 0),
            ('every row has an estimate of the four-term arm', all(_num(v) for v in res['est']['A2b'].values())),
            ('the five-term arm has no estimate where the pulse term is missing', any(v is None for v in res['est']['A2c'].values())),
            ('both answers are words of rule 8.4', pt['read_out']['q1'] in ('yes', 'no', 'no value') and pt['read_out']['q2'] in ('yes', 'no', 'no value')),
            ('the recommendation is a word of rule 8.5', pt['read_out']['recommended'] in ('A2b', 'A2a', 'dip count')),
            ('the recommendation follows from the printed limits and the bias condition',
             pt['read_out']['recommended'] == S.recommend(pt['q1']['low'], pt['q2']['low'], pt['bias_ok'])),
            ('the primary intervals are wider than 95 % ones on the same resamples',
             pt['q1']['low'] <= S.bootstrap_subjects(subject_strata(rows, res['est']['A2b'], est_b=res['est']['A1-3']),
                                                     S.paired_difference(S.spearman), n_boot=200, level=95.0)['low']),
            ('test Q1 counts its recordings: in plus left out is all rows', pt['n1'] + sum(pt['left1'].values()) == len(rows)),
            ('test Q2 counts its recordings: in plus left out is all rows', pt['n2'] + sum(pt['left2'].values()) == len(rows)),
            ('recordings with no primary reference are left out of the tests', pt['left1']['no reference'] > 0),
            ('persons with two recordings are one subject', len(two) > 0 and pt['persons1'] < pt['n1']),
            ('several statistics on one call give the figures of one call each', all(many[k] == direct[k] for k in ('point', 'low', 'high', 'no_value'))),
            ('the small cohort gets no figure', res['measures'][('gamma', 'A2b')]['n'] < MIN_CELL and '| A2b | under %d |' % MIN_CELL in tables),
            ('tables.md names no recording and no person key', not re.search(r'\br\d{4}\b|\bp\d{4}\b', tables)),
            ('the per-recording file has one line for each row', n_file == len(rows)),
            ('the splits by sex and by age group are made', res['splits'][('sex F', 'A2b')] > 0 and res['splits'][('age 65 and over', 'A2b')] > 0),
            ('a stratum named as a set that the objects have seen is refused by the reader',
             _refused(lambda: F.predict(objects['A2b'], 'ucd', dict(rows[0], set='ucd')))),
        ] + _table_checks() + _gate_checks()
        ok = True
        for name, cond in checks:
            print('%s: %s' % ('ok  ' if cond else 'FAIL', name))
            ok = ok and bool(cond)
        print('checks %d, failed %d' % (len(checks), sum(1 for _, c in checks if not c)))
        return 0 if ok else 1
    if len(argv) == 3 and argv[1] == 'check':
        try:
            raw = read_table(argv[2])
        except TableError as e:
            print('stop: %s' % e)
            return 2
        faults = check_table(raw)
        sf, absent = ([], 0) if faults else check_series(argv[2], raw)
        for line, why in (faults + sf)[:40]:
            print('line %d: %s' % (line, why))
        print('lines %d; cohorts %d; strata %d; faults of the table %d; faults of series files %d; absent series files %d'
              % (len(raw), len({r.get('cohort') for r in raw}), len({r.get('stratum') for r in raw}), len(faults), len(sf), absent))
        return 0 if not faults and not sf else 1
    if len(argv) == 8 and argv[1] == 'real':
        return real_mode(*argv[2:8])
    print(__doc__)
    return 2


def _refused(call):
    try:
        call()
    except F.SeenSetError:
        return True
    return False


if __name__ == '__main__':
    sys.exit(main(sys.argv))
