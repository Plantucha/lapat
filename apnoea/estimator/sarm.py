# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# sarm.py -- the sleep-time (S) terms of section 4.2: the count terms per hour of ESTIMATED sleep.
# Standard library only. Reads no file; the caller gives the figures.
#
#   odi3u_s  = (3 % events, no gate) / estimated sleep hours, published with one decimal (as the shipped rate)
#   burden_u_s = burden_u * measured hours / estimated sleep hours   (burden_u is per measured hour)
# The delta index and the time under 90 % are not rates and stay as they are.
# A recording with no estimate of sleep, or with under MIN_SLEEP_H of estimated sleep, has no S term.
import decimal
import math

MIN_SLEEP_H = 2.0
MIN_EPOCHS = 120        # one hour of 30 s epochs: under it the stager refuses a series
MIN_VALID = 0.5         # share of the seconds with a measured saturation: under it the stager refuses a series
S_FIXED = {'A1-3S': 'odi3u_s'}
S_ARMS = {'A2b-S': ('odi3u_s', 'burden_u_s', 'delta', 't90')}
# corpora the released stager was fitted on (its model card); a held-out set on this list is marked in the tables
STAGER_FIT_SETS = ('ucd', 'isl')


def to_fixed(x, digits=1):
    """JavaScript toFixed on the exact double: half-up on the decimal expansion of the stored value."""
    q = decimal.Decimal(1).scaleb(-digits)
    return float(decimal.Decimal(x).quantize(q, rounding=decimal.ROUND_HALF_UP))


def _number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def sleep_hours(rec):
    """Estimated sleep hours of one line of the sleep-hours file; None when the recording has no S estimate: the
    wrapper or the stager refused the series, a figure is missing, the line holds under one hour of epochs, or under
    half of the seconds were measured. (The floor of 2 h of estimated sleep is applied in `s_terms`.)"""
    if rec.get('refused') is not None:
        return None
    h, epochs, valid = rec.get('est_sleep_h'), rec.get('epochs'), rec.get('valid')
    if not _number(h) or not _number(epochs) or not _number(valid):
        return None
    if epochs < MIN_EPOCHS or valid < MIN_VALID:
        return None
    return float(h)


def s_terms(n_events_u, burden_u, n_measured, est_sleep_h):
    """-> {'odi3u_s': .., 'burden_u_s': ..}; both None when the recording has no S estimate."""
    none = {'odi3u_s': None, 'burden_u_s': None}
    if est_sleep_h is None or not math.isfinite(est_sleep_h) or est_sleep_h < MIN_SLEEP_H:
        return none
    if n_events_u is None or n_measured is None or n_measured < 60:
        return none
    out = {'odi3u_s': to_fixed(n_events_u / est_sleep_h, 1)}
    out['burden_u_s'] = None if burden_u is None else burden_u * (n_measured / 3600.0) / est_sleep_h
    return out


def marked(held_out_set):
    """True when the stager was fitted on the held-out set: the S figure is printed with a mark."""
    return held_out_set in STAGER_FIT_SETS


def register(fit_module):
    """Add the S arms to the tables of fit.py at run time (the file fit.py is not changed)."""
    for k, v in S_ARMS.items():
        if k in fit_module.ARMS and fit_module.ARMS[k] != v:
            raise ValueError('arm name taken: ' + k)
        fit_module.ARMS[k] = v
    for k, v in S_FIXED.items():
        if k in fit_module.FIXED and fit_module.FIXED[k] != v:
            raise ValueError('arm name taken: ' + k)
        fit_module.FIXED[k] = v
