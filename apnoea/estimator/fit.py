#!/usr/bin/env python3
# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""fit.py -- apnoea-severity study: the arms, the fit, the fitted object and its reader.

A row is a dict: 'id', 'set', 'ref' (reference index, or None) and the terms of est.terms().
Fit: target log(1 + reference); terms log(1 + term); least squares with an intercept; each recording of a set has
the same weight and each set of the fit side has the same total weight. Estimate: exp(fitted value) - 1, never under 0.
No selection of terms, no penalty, no tuning. Standard library only.
The hash of a fitted object has no key: it finds damage and a changed field, it is not a signature. The hashes of
the frozen objects are written into the stamped pre-statement of the blind read; that is what binds them.
"""
import hashlib
import json
import math

# Fitted arms: the terms, in order. The names are keys of est.terms().
ARMS = {
    'A2a': ('odi3u_rate',),
    'A2b': ('odi3u_rate', 'burden_u', 'delta', 't90'),
    'A2a-g': ('odi3_rate',),
    'A2b-g': ('odi3_rate', 'burden', 'delta', 't90'),
    'A2c': ('odi3u_rate', 'burden_u', 'delta', 't90', 'rises'),
}
# Arms with no fit: the estimate is one figure of est.terms().
FIXED = {
    'A0': 'a0',
    'A1-3': 'odi3u_rate',
    'A1-4': 'odi4u_rate',
    'A1-3g': 'odi3_rate',
    'A1-4g': 'odi4_rate',
}
PIVOT_MIN = 1e-10


class SeenSetError(Exception):
    """The reader was asked for an estimate on a set that the fitted object has seen."""


class ObjectError(Exception):
    """The fitted object is damaged, or a fit is not possible."""


def _num(v):
    return v is not None and isinstance(v, (int, float)) and math.isfinite(v)


def row_x(row, terms):
    """log(1 + term) for each term, or None if a term is missing."""
    xs = []
    for t in terms:
        v = row.get(t)
        if not _num(v):
            return None
        if v < 0:
            raise ValueError('a term under zero: %s' % t)
        xs.append(math.log1p(v))
    return xs


def usable(rows, terms):
    """Rows that can enter a fit, and the count of rows left out, by reason."""
    kept = []
    left = {}
    for r in rows:
        if not _num(r.get('ref')):
            left['no reference'] = left.get('no reference', 0) + 1
            continue
        if r['ref'] < 0:
            raise ValueError('a reference under zero')
        missing = [t for t in terms if not _num(r.get(t))]
        if missing:
            k = 'no term ' + missing[0]
            left[k] = left.get(k, 0) + 1
            continue
        kept.append(r)
    return kept, left


def _solve(a, b):
    """Gaussian elimination with partial pivoting on a small system."""
    n = len(b)
    m = [list(a[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(m[r][c]))
        if abs(m[piv][c]) < PIVOT_MIN:
            raise ObjectError('the terms do not allow a fit (singular system)')
        m[c], m[piv] = m[piv], m[c]
        for r in range(c + 1, n):
            f = m[r][c] / m[c][c]
            for k in range(c, n + 1):
                m[r][k] -= f * m[c][k]
    x = [0.0] * n
    for c in range(n - 1, -1, -1):
        x[c] = (m[c][n] - sum(m[c][k] * x[k] for k in range(c + 1, n))) / m[c][c]
    return x


def _digest(arm, terms, coef, seen, n_by_set):
    body = {'arm': arm, 'terms': list(terms), 'coef_hex': [float(c).hex() for c in coef],
            'seen_sets': sorted(seen), 'n_by_set': {k: n_by_set[k] for k in sorted(n_by_set)}}
    text = json.dumps(body, sort_keys=True, separators=(',', ':'))
    return body, hashlib.sha256(text.encode('utf-8')).hexdigest()


def make_object(arm, terms, coef, seen, n_by_set):
    body, h = _digest(arm, terms, coef, seen, n_by_set)
    body['coef'] = [float(c) for c in coef]
    body['hash'] = h
    return body


def check_object(obj):
    """Coefficients of a fitted object, after the check of its hash."""
    try:
        coef = [float.fromhex(c) for c in obj['coef_hex']]
        _, h = _digest(obj['arm'], obj['terms'], coef, obj['seen_sets'], obj['n_by_set'])
    except (KeyError, TypeError, ValueError):
        raise ObjectError('the fitted object is not complete')
    if h != obj.get('hash'):
        raise ObjectError('the fitted object does not match its hash')
    if len(coef) != len(obj['terms']) + 1:
        raise ObjectError('the fitted object has a wrong number of coefficients')
    if obj['arm'] not in ARMS or tuple(obj['terms']) != tuple(ARMS[obj['arm']]):
        raise ObjectError('the terms of the fitted object are not the terms of its arm')
    plain = obj.get('coef')
    if not isinstance(plain, list) or len(plain) != len(coef) or any(
            not isinstance(a, float) or a.hex() != b.hex() for a, b in zip(plain, coef)):
        raise ObjectError('the plain copy of the coefficients is not the hashed one')
    return coef


def fit(arm, rows, terms=None):
    """Weighted least squares of log(1 + ref) on an intercept and log(1 + term). Returns (object, left-out counts)."""
    terms = tuple(ARMS[arm] if terms is None else terms)
    kept, left = usable(rows, terms)
    n_by_set = {}
    for r in kept:
        n_by_set[r['set']] = n_by_set.get(r['set'], 0) + 1
    k = len(terms) + 1
    if len(kept) < k:
        raise ObjectError('fewer recordings than coefficients')
    xtx = [[0.0] * k for _ in range(k)]
    xty = [0.0] * k
    for r in kept:
        w = 1.0 / n_by_set[r['set']]
        x = [1.0] + row_x(r, terms)
        y = math.log1p(r['ref'])
        for i in range(k):
            xty[i] += w * x[i] * y
            for j in range(k):
                xtx[i][j] += w * x[i] * x[j]
    coef = _solve(xtx, xty)
    return make_object(arm, terms, coef, set(n_by_set), n_by_set), left


def predict(obj, set_name, row):
    """Estimate for one recording of a set that the object has not seen. None if a term is missing.
    Refused when the set named by the caller, or the set written in the row itself, is one the object has seen."""
    coef = check_object(obj)
    if set_name in obj['seen_sets']:
        raise SeenSetError('the object has seen the set %s' % set_name)
    if row.get('set') is not None and row['set'] in obj['seen_sets']:
        raise SeenSetError('the row is of the set %s, which the object has seen' % row['set'])
    xs = row_x(row, obj['terms'])
    if xs is None:
        return None
    z = coef[0] + sum(c * x for c, x in zip(coef[1:], xs))
    return max(0.0, math.expm1(z))


def fixed_estimate(arm, row):
    v = row.get(FIXED[arm])
    return float(v) if _num(v) else None


def leave_one_set_out(arm, rows, never_fit_on=()):
    """For each set: fit on the other sets (less those of `never_fit_on`), estimate each recording of the set.
    Returns ({id: estimate or None}, {held-out set: object})."""
    sets = sorted({r['set'] for r in rows})
    est = {}
    objects = {}
    for held in sets:
        train = [r for r in rows if r['set'] != held and r['set'] not in never_fit_on]
        obj, _ = fit(arm, train)
        objects[held] = obj
        for r in rows:
            if r['set'] == held:
                est[r['id']] = predict(obj, held, r)
    return est, objects


def save_object(obj, path):
    check_object(obj)
    with open(path, 'x') as f:
        json.dump(obj, f, sort_keys=True, indent=1)
        f.write('\n')


def load_object(path):
    with open(path) as f:
        obj = json.load(f)
    check_object(obj)
    return obj
