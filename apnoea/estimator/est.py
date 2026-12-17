#!/usr/bin/env python3
# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""est.py -- apnoea-severity study: dip detector (a port of the shipped detector primitives) and the terms.

Input: two one-hertz series (oxygen saturation, pulse rate) with missing seconds. Output: counts, rates, terms.
No reference index is read here. No file is written here.

Port source (read-only): oxydex-util.js `computeCeilingBaselineArr`; oxydex-dsp.js `detectDesatEvents` (simple
re-rise close), `selfGateDesat`, `detectDesatEventsGated`, `detectODI`, the artifact subtraction of the 4 % count,
`computeAHIestimates` (first estimate only).
"""
import math
from decimal import Decimal, ROUND_HALF_UP

WIN = 300            # s, baseline window
PCT = 90             # centile of the baseline
MIN_FILL = 60        # a full window after a gap with fewer measured seconds has no baseline
MIN_SEC = 10         # measured seconds of an event
ODI_MIN_MEASURED = 60
SPO2_MIN, SPO2_MAX = 50, 100
GATE_WIN = 10
PULSE_MIN, PULSE_MAX = 30, 220
PULSE_VALID_FLOOR = 0.5
FALL_RATE_MAX = 1.5
EDGE_PULSE_DROP = 40
A0_CONSTANT = 1.1


def to_fixed(x, digits=1):
    """Number.prototype.toFixed: nearest, ties to the larger value, on the exact value of the double."""
    q = Decimal(1).scaleb(-digits)
    return float(Decimal(x).quantize(q, rounding=ROUND_HALF_UP))


def _round_half_up(v):
    return int(math.floor(v + 0.5))


def prepare(spo2, pulse):
    """Stored series (floats, NaN = missing) -> lists of int or None.
    Saturation: whole percent (half up); a value outside 50..100 is missing. Pulse: whole beats per minute.
    A series with no pulse at all (an empty pulse list) gets a pulse list of the same length with every second
    missing, as the shipped night routine builds it: the gate then still acts by its fall rule. A pulse list of
    another length than the saturation list is an error."""
    if len(pulse) == 0:
        pulse = [None] * len(spo2)
    if len(pulse) != len(spo2):
        raise ValueError('the pulse series and the saturation series differ in length')
    s = []
    for v in spo2:
        if v is None or not math.isfinite(v):
            s.append(None)
            continue
        r = _round_half_up(float(v))
        s.append(r if SPO2_MIN <= r <= SPO2_MAX else None)
    p = []
    for v in pulse:
        if v is None or not math.isfinite(v):
            p.append(None)
        else:
            p.append(_round_half_up(float(v)))
    return s, p


def ceiling_baseline(s, win=WIN, pct=PCT):
    """bl[i] = pct-th centile of the measured values in s[max(0,i-win) .. i-1]; None where there is no baseline."""
    n = len(s)
    bl = [None] * n
    hist = [0] * 101
    cnt = 0
    nul = 0
    for i in range(n):
        if i > 0:
            prev = s[i - 1]
            if prev is not None and 0 <= prev <= 100:
                hist[prev] += 1
                cnt += 1
            else:
                nul += 1
        if i > win:
            old = s[i - win - 1]
            if old is not None and 0 <= old <= 100:
                hist[old] -= 1
                cnt -= 1
            else:
                nul -= 1
        if cnt > 0 and nul > 0 and i > win and cnt < MIN_FILL:
            bl[i] = None
        elif cnt > 0:
            target = int(math.ceil((pct / 100) * cnt))
            if target < 1:
                target = 1
            acc = 0
            v = 100
            for b in range(101):
                acc += hist[b]
                if acc >= target:
                    v = b
                    break
            bl[i] = v
        else:
            bl[i] = None
    return bl


def detect_events(s, bl, drop, min_sec=MIN_SEC):
    """Events with entry at value <= baseline - drop and close at value > baseline - drop."""
    n = len(s)
    events = []
    in_ev = False
    start = nadir = nadir_idx = base = miss = 0

    def push(end_raw):
        dur = end_raw - start - miss
        if dur < min_sec:
            return
        events.append({'start': start, 'nadir_idx': nadir_idx, 'end': min(n - 1, end_raw), 'end_raw': end_raw,
                       'baseline': base, 'nadir': nadir, 'dur': dur, 'missing': miss})

    for i in range(n):
        v = s[i]
        b = bl[i]
        if v is None or b is None:
            if in_ev:
                miss += 1
            continue
        if not in_ev:
            if v <= b - drop:
                in_ev = True
                start = i
                nadir = v
                nadir_idx = i
                base = b
                miss = 0
        else:
            if v < nadir:
                nadir = v
                nadir_idx = i
            if v > b - drop:
                push(i)
                in_ev = False
    if in_ev:
        push(n)
    return events


def is_artifact(ev, p, s):
    """The shipped self-gate: steep fall, loss of a valid pulse in the window, or a pulse collapse at the edge."""
    if not p:
        return False
    onset = ev['start']
    nadir = ev['nadir_idx']
    end = ev['end']
    n_p = len(p)
    lo = max(0, onset - GATE_WIN)
    hi = min(n_p - 1, end + GATE_WIN)
    valid = tot = 0
    for i in range(lo, hi + 1):
        if s[i] is None:
            continue
        q = p[i]
        if q is None:
            continue
        tot += 1
        if PULSE_MIN <= q <= PULSE_MAX:
            valid += 1
    pulse_valid = (valid / tot) if tot > 0 else None
    fall = 0
    a = max(1, onset - 3)
    b = min(len(s) - 1, nadir)
    for k in range(a, b + 1):
        s0 = s[k - 1]
        s1 = s[k]
        if s0 is None or s1 is None:
            continue
        d = s0 - s1
        if d > fall:
            fall = d
    edge = False
    if nadir < n_p:
        p_before = p[max(0, onset - 2)]
        p_at = p[min(n_p - 1, nadir)]
        before_ok = p_before is not None and PULSE_MIN <= p_before <= PULSE_MAX
        at_bad = p_at is not None and (p_at < PULSE_MIN or p_at > PULSE_MAX or
                                       (before_ok and p_before - p_at >= EDGE_PULSE_DROP))
        edge = before_ok and at_bad
    if fall > FALL_RATE_MAX:
        return True
    if (pulse_valid is not None and pulse_valid < PULSE_VALID_FLOOR) or edge:
        return True
    return False


def _rate(count, n_measured):
    return to_fixed(count / max(n_measured / 3600, 0.01), 1)


def dips(s, p):
    """Counts and published rates of the 3 % and 4 % events, and the shipped estimate."""
    n_meas = sum(1 for v in s if v is not None)
    bl = ceiling_baseline(s)
    out = {'n_measured': n_meas, 'bl': bl}
    for drop in (3, 4):
        ev_all = detect_events(s, bl, drop)
        ev = [e for e in ev_all if not is_artifact(e, p, s)]
        key = 'odi%d' % drop
        out[key + '_events'] = ev
        out[key + '_all'] = ev_all
        out[key + '_ungated'] = len(ev_all)
        if n_meas >= ODI_MIN_MEASURED:
            out[key + '_count'] = len(ev)
            out[key + '_rate'] = _rate(len(ev), n_meas)
            out[key + 'u_rate'] = _rate(len(ev_all), n_meas)
        else:
            out[key + '_count'] = None
            out[key + '_rate'] = None
            out[key + 'u_rate'] = None
    r4 = out['odi4_rate']
    out['a0'] = None if r4 is None else to_fixed(r4 * A0_CONSTANT, 1)
    return out


# ---- terms of the fitted arms (definitions of this study, per hour of measured oximetry) ----

def hypoxic_burden(s, bl, events, n_meas):
    """Sum over the events of (event baseline - value), where positive, over the judged seconds of the event;
    percent-minutes per measured hour."""
    if n_meas < ODI_MIN_MEASURED:
        return None
    tot = 0
    for e in events:
        for i in range(e['start'], e['end_raw']):
            if s[i] is None or bl[i] is None:
                continue
            d = e['baseline'] - s[i]
            if d > 0:
                tot += d
    return (tot / 60) / (n_meas / 3600)


def delta_index(s, block=12, min_meas=6):
    """Mean absolute difference between the means of adjacent 12 s blocks; a block needs 6 measured seconds.
    Blocks are counted from the first second; seconds after the last whole block are not a block. A pair is two
    blocks next to each other that both have a mean."""
    means = {}
    n = len(s)
    k = 0
    i = 0
    while i + block <= n:
        vals = [v for v in s[i:i + block] if v is not None]
        if len(vals) >= min_meas:
            means[k] = sum(vals) / len(vals)
        k += 1
        i += block
    tot = 0.0
    pairs = 0
    for j in sorted(means):
        if j + 1 in means:
            tot += abs(means[j + 1] - means[j])
            pairs += 1
    return (tot / pairs) if pairs > 0 else None


def time_under_90(s):
    """Percent of the measured seconds under 90; no value under 60 measured seconds (the floor of the rates)."""
    m =[v for v in s if v is not None]
    if len(m) < ODI_MIN_MEASURED:
        return None
    return 100.0 * sum(1 for v in m if v < 90) / len(m)


def _median(vals):
    v = sorted(vals)
    k = len(v)
    return v[k // 2] if k % 2 else (v[k // 2 - 1] + v[k // 2]) / 2


def pulse_rises(p, smooth=5, ref_win=120, ref_min=60, open_at=6, close_at=3, min_len=3, min_hours=2.0):
    """Rate of pulse-rate rises per hour of measured pulse.
    A pulse value (already rounded to a whole number by prepare) outside 30..220 is missing. Smoothed value: median
    of the 5 s centred on the second (3 measured needed); at the two ends of the series the window holds only the
    seconds that exist; the median of an even count is the mean of the two middle values. Reference: median of the smoothed values of the 120 s before the second (60 needed). A rise opens when
    the smoothed value is 6 or more above the reference; that reference is held; the rise closes at the first second
    whose smoothed value is under reference + 3, or is missing. A rise of 3 s or more counts."""
    n = len(p)
    q = [v if (v is not None and PULSE_MIN <= v <= PULSE_MAX) else None for v in p]
    n_meas = sum(1 for v in q if v is not None)
    if n_meas < min_hours * 3600:
        return None
    half = smooth // 2
    sm = [None] * n
    for i in range(n):
        vals = [v for v in q[max(0, i - half):i + half + 1] if v is not None]
        if len(vals) >= 3:
            sm[i] = _median(vals)
    count = 0
    in_rise = False
    ref_held = 0
    start = 0
    for i in range(n):
        v = sm[i]
        if in_rise:
            if v is None or v < ref_held + close_at:
                if i - start >= min_len:
                    count += 1
                in_rise = False
            continue
        if v is None:
            continue
        hist = [x for x in sm[max(0, i - ref_win):i] if x is not None]
        if len(hist) < ref_min:
            continue
        ref = _median(hist)
        if v >= ref + open_at:
            in_rise = True
            ref_held = ref
            start = i
    if in_rise and n - start >= min_len:
        count += 1
    return count / (n_meas / 3600)


def terms(spo2, pulse):
    """All figures of one recording from the stored series. Keys: n_measured, odi3_count, odi3_rate, odi4_count,
    odi4_rate, odi3_ungated, odi4_ungated, odi3u_rate, odi4u_rate (rates with no artifact gate), a0, burden,
    burden_u (burden over the events with no gate), delta, t90, rises, measured_share."""
    s, p = prepare(spo2, pulse)
    d = dips(s, p)
    out = {k: d[k] for k in ('n_measured', 'odi3_count', 'odi3_rate', 'odi4_count', 'odi4_rate',
                             'odi3_ungated', 'odi4_ungated', 'odi3u_rate', 'odi4u_rate', 'a0')}
    out['burden'] = hypoxic_burden(s, d['bl'], d['odi3_events'], d['n_measured'])
    out['burden_u'] = hypoxic_burden(s, d['bl'], d['odi3_all'], d['n_measured'])
    out['delta'] = delta_index(s)
    out['t90'] = time_under_90(s)
    out['rises'] = pulse_rises(p)
    out['measured_share'] = (d['n_measured'] / len(s)) if len(s) else None
    return out
