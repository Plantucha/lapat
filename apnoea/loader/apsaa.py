# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# apsaa.py -- APSAA loader for the apnoea-severity study: annotation text, oximetry text and pulse text of one recording.
# Rules: pre-statements/2026-12-15-apnoea-reference-rules.note-4.md (amendment A4), rules 2 to 6.
# Standard library and numpy only. No free parameter. A name or a form that the rules do not hold raises Stop.
import re
import numpy as np
import ahiref, oxiread


class Stop(ahiref.Stop):
    pass


class Empty(Exception):
    """The annotation file has its header and no row (rule 6): the recording is dropped, it is not an index of zero."""


HEADER = 'Event_Name,Start_Time,Duration'
COUNT = ('Obstructive Apnea', 'Central Apnea', 'Mixed Apnea', 'Hypopnea')
SKIP = ('Desaturation', 'Snore', 'No Effort')
RATE = 3
RATE_NAMES = {'spo2': 'SpO2_EG', 'pulse': 'Pulse_EG'}
TIME = re.compile(r'(\d\d):(\d\d):(\d\d)$')
NUMBER = re.compile(r'\d+(\.\d+)?$')
SHORT = 10.0


def rates(text):
    """The rate table of the archive: the oximetry and the pulse file must be at 3 per second (rule 5)."""
    ln = [x.strip() for x in text.splitlines() if x.strip()]
    if len(ln) != 2:
        raise Stop('rate table not as expected')
    names = [c.strip() for c in ln[0].split(',')]
    vals = [c.strip() for c in ln[1].split(',')]
    if len(names) != len(vals):
        raise Stop('rate table not as expected')
    t = dict(zip(names, vals))
    for kind, nm in RATE_NAMES.items():
        if t.get(nm) != str(RATE):
            raise Stop('rate of the file is not 3 per second: ' + kind)
    return True


def events(text):
    """(offset in s, name, length in s) of each counted event, in file order. Every row is checked for its form."""
    ln = text.splitlines()
    if not ln or ln[0].strip() != HEADER:
        raise Stop('annotation header not as expected')
    body = [x for x in ln[1:] if x.strip()]
    if not body:
        raise Empty('event list empty')
    ev = []
    for x in body:
        p = [c.strip() for c in x.split(',')]
        if len(p) != 3:
            raise Stop('annotation row without three cells')
        m = TIME.match(p[1])
        if not m or int(m.group(1)) > 23 or int(m.group(2)) > 59 or int(m.group(3)) > 59 or not NUMBER.match(p[2]):
            raise Stop('annotation row not as expected')
        if p[0] in SKIP:
            continue
        if p[0] not in COUNT:
            raise Stop('event name not in the rules: ' + p[0][:24])
        ev.append((float(int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3))), p[0], float(p[2])))
    return ev


def series(text, kind):
    """One value per whole second: the median of its 3 samples first, then the range rule."""
    ln = [v.strip() for v in text.splitlines() if v.strip()]
    if not ln or ln[0] != 'Signal':
        raise Stop('signal file without its first line: ' + kind)
    if any(len(v.split()) != 1 for v in ln[1:]):
        raise Stop('signal file with a line that is not a number: ' + kind)
    try:
        x = np.array([float(v) for v in ln[1:]], dtype=np.float64)
    except ValueError:
        raise Stop('signal file with a line that is not a number: ' + kind)
    if not np.all(np.isfinite(x)):
        raise Stop('signal file with a line that is not a number: ' + kind)
    sec = len(x) // RATE
    x = np.median(x[: sec * RATE].reshape(sec, RATE), axis=1)
    lo, hi = oxiread.RANGE[kind]
    x[(x < lo) | (x > hi)] = np.nan
    return x


def load(ann_text, spo2_text, pulse_text):
    """The index parts (ahiref.index, no staging), the two series and the count of counted events under 10 s."""
    spo2 = series(spo2_text, 'spo2')
    pulse = series(pulse_text, 'pulse')
    ev = events(ann_text)
    n = len(spo2)
    for off, nm, ln in ev:
        if off >= n:
            raise Stop('event outside the recording')
    s = oxiread._pack(spo2, pulse, {'files': 1, 'gaps': 0, 'diff': 0.0})
    r = ahiref.index([e[0] for e in ev], [], float(n), s['valid'])
    r['n_short'] = sum(1 for e in ev if e[2] < SHORT)
    return r, s
