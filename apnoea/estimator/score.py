#!/usr/bin/env python3
# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""score.py -- apnoea-severity study: the measures and the bootstrap.

A pair is (estimate, reference). Bands of an index: under 5, 5 to under 15, 15 to under 30, 30 and over.
Bootstrap: recordings are drawn again within each set; percentile limits; a fixed seed. Standard library only.
This file reads nothing; the caller gives the pairs.
"""
import math
import random

BAND_EDGES = (5.0, 15.0, 30.0)
CUT = 15.0
N_BOOT = 2000
SEED = 20261215
LOA_Z = 1.96


def band(x):
    b = 0
    for e in BAND_EDGES:
        if x >= e:
            b += 1
    return b


def _ranks(v):
    """Ranks from 1, ties get the mean rank."""
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        mean_rank = (i + j) / 2 + 1
        for k in range(i, j + 1):
            r[order[k]] = mean_rank
        i = j + 1
    return r


def spearman(pairs):
    n = len(pairs)
    if n < 3:
        return None
    ra = _ranks([p[0] for p in pairs])
    rb = _ranks([p[1] for p in pairs])
    ma = sum(ra) / n
    mb = sum(rb) / n
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    va = sum((x - ma) ** 2 for x in ra)
    vb = sum((y - mb) ** 2 for y in rb)
    if va == 0 or vb == 0:
        return None
    return cov / math.sqrt(va * vb)


def bias(pairs):
    """Mean of estimate minus reference."""
    if not pairs:
        return None
    return sum(e - r for e, r in pairs) / len(pairs)


def limits_of_agreement(pairs):
    """(lower, upper): bias -/+ 1.96 standard deviations of the differences (n - 1 in the variance)."""
    n = len(pairs)
    if n < 2:
        return None
    d = [e - r for e, r in pairs]
    m = sum(d) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in d) / (n - 1))
    return (m - LOA_Z * sd, m + LOA_Z * sd)


def _median(v):
    s = sorted(v)
    k = len(s)
    return s[k // 2] if k % 2 else (s[k // 2 - 1] + s[k // 2]) / 2


def median_abs_error(pairs):
    if not pairs:
        return None
    return _median([abs(e - r) for e, r in pairs])


def weighted_kappa(pairs):
    """Agreement of the four bands, linear weights: 1 - observed disagreement / disagreement expected by chance."""
    n = len(pairs)
    if n == 0:
        return None
    nb = len(BAND_EDGES) + 1
    me = [0] * nb
    mr = [0] * nb
    obs = 0.0
    for e, r in pairs:
        be = band(e)
        br = band(r)
        me[be] += 1
        mr[br] += 1
        obs += abs(be - br) / (nb - 1)
    obs /= n
    exp = 0.0
    for i in range(nb):
        for j in range(nb):
            exp += (me[i] / n) * (mr[j] / n) * abs(i - j) / (nb - 1)
    if exp == 0:
        return None
    return 1.0 - obs / exp


def sensitivity(pairs, cut=CUT):
    pos = [e for e, r in pairs if r >= cut]
    if not pos:
        return None
    return sum(1 for e in pos if e >= cut) / len(pos)


def specificity(pairs, cut=CUT):
    neg = [e for e, r in pairs if r < cut]
    if not neg:
        return None
    return sum(1 for e in neg if e < cut) / len(neg)


MEASURES = {'spearman': spearman, 'bias': bias, 'median_abs_error': median_abs_error, 'kappa': weighted_kappa,
            'sensitivity': sensitivity, 'specificity': specificity}


def measures(pairs):
    """All measures of one arm on one list of recordings. Pairs with a missing estimate must be taken out before."""
    out = {'n': len(pairs)}
    for name, fn in MEASURES.items():
        out[name] = fn(pairs)
    loa = limits_of_agreement(pairs)
    out['loa_low'] = None if loa is None else loa[0]
    out['loa_high'] = None if loa is None else loa[1]
    return out


def percentile(values, q):
    """q in 0..100; linear between the two nearest sorted values."""
    s = sorted(values)
    if not s:
        return None
    pos = (q / 100) * (len(s) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def bootstrap(strata, stat, n_boot=N_BOOT, seed=SEED, level=95.0):
    """strata: {set name: list of items}. stat: function of a list of items (the sets joined) -> number or None.
    Each resample draws, within each set, as many items as the set has, with replacement.
    Every call starts the generator from the same seed, so two calls on the same strata draw the same recordings:
    the intervals of one table are not independent of each other, and that is intended (stated in section 7).
    `level` is the two-sided level in percent; the caller names it (LEVEL_FIT or LEVEL_PRIMARY).
    Returns point, low, high, the count of resamples and the count of resamples with no value."""
    names = sorted(strata)
    everything = [it for nm in names for it in strata[nm]]
    rng = random.Random(seed)
    vals = []
    none = 0
    for _ in range(n_boot):
        sample = []
        for nm in names:
            items = strata[nm]
            k = len(items)
            for _j in range(k):
                sample.append(items[rng.randrange(k)])
        v = stat(sample)
        if v is None:
            none += 1
        else:
            vals.append(v)
    tail = (100.0 - level) / 2
    return {'point': stat(everything), 'low': percentile(vals, tail), 'high': percentile(vals, 100.0 - tail),
            'n_boot': n_boot, 'no_value': none}


def bootstrap_subjects(strata, stat, n_boot=N_BOOT, seed=SEED, level=95.0):
    """As `bootstrap`, but the unit that is drawn is a subject. strata: {cohort: list of subjects}; a subject is the
    list of the items of that person's recordings, and all of them are drawn together. `stat` gets the items of the
    drawn subjects joined. With one recording per subject the result is that of `bootstrap` on the same recordings
    in the same order."""
    def stat_of_subjects(subjects):
        return stat([it for sub in subjects for it in sub])
    return bootstrap(strata, stat_of_subjects, n_boot=n_boot, seed=seed, level=level)


LEVEL_FIT = 95.0         # the intervals of the fit side (rule 6.3 and the tables of section 7)
LEVEL_PRIMARY = 97.5     # each of the two primary tests of the blind read (section 8.4): limits at 1.25 and 98.75
TOP_BAND = 30.0


def top_band_bias(pairs, edge=TOP_BAND):
    """Mean of estimate minus reference over the recordings whose REFERENCE is `edge` or over. None if there is none."""
    return bias([(e, r) for e, r in pairs if r >= edge])


def bias_not_larger(items):
    """Rule 8.5. items: (estimate of arm a, estimate of arm b, reference), one per recording where BOTH arms have an
    estimate, so the two figures are on the same recordings by construction; an item without both estimates is an
    error. True when the absolute top-band bias of arm a is not larger than that of arm b (point figures). None when
    no recording has a reference in the top band."""
    for it in items:
        if len(it) != 3 or any(v is None or not math.isfinite(v) for v in it):
            raise ValueError('an item without both estimates and a reference')
    a = top_band_bias([(it[0], it[2]) for it in items])
    b = top_band_bias([(it[1], it[2]) for it in items])
    if a is None or b is None:
        return None
    return abs(a) <= abs(b)


def answer(low):
    """The answer of one primary test from the lower limit of its interval: 'yes' when it is above zero, 'no' when
    it is not, 'no value' when the interval has no limit. In rule 8.5 'no value' counts as not yes."""
    if low is None:
        return 'no value'
    return 'yes' if low > 0 else 'no'


def read_out(q1_low, q2_low, bias_ok):
    """What the blind read reports of rules 8.4 and 8.5: both answers, the bias condition and the recommendation."""
    return {'q1': answer(q1_low), 'q2': answer(q2_low), 'bias_condition': bias_ok is True,
            'recommended': recommend(q1_low, q2_low, bias_ok)}


def recommend(q1_low, q2_low, bias_ok):
    """Rule 8.5. q1_low, q2_low: lower limits of the two primary intervals (None = no value); bias_ok: the result of
    bias_not_larger for A2b against A1-3. Returns 'A2b', 'A2a' or 'dip count'."""
    q1 = q1_low is not None and q1_low > 0
    q2 = q2_low is not None and q2_low > 0
    if q1 and bias_ok is True:
        return 'A2b'
    if q2:
        return 'A2a'
    return 'dip count'


def paired_difference(fn):
    """Statistic of items (estimate a, estimate b, reference): fn of arm a minus fn of arm b, same recordings."""
    def stat(items):
        a = fn([(it[0], it[2]) for it in items])
        b = fn([(it[1], it[2]) for it in items])
        if a is None or b is None:
            return None
        return a - b
    return stat


def keep_or_drop(diffs):
    """Rule 6.3. diffs: one bootstrap result per held-out set, of the paired difference of the median absolute
    error (with the set in question on the fit side, minus without). 'drop' only if every interval is above zero."""
    if not diffs:
        return 'keep'
    for d in diffs:
        if d['low'] is None or not d['low'] > 0:
            return 'keep'
    return 'drop'
