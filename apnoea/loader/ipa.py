# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# ipa.py -- PSG-IPA loader (breathing subset) for the apnoea-severity study: one annotation text of a scorer, and the
# oximetry channel of the signal file. Rules: pre-statements/2026-12-15-apnoea-reference-rules.note-4.md (amendment A5),
# rules 2 to 6. Standard library and numpy only. No free parameter. A name or a form that the rules do not hold raises Stop.
import math
import numpy as np
import ahiref, oxiread


class Stop(ahiref.Stop):
    pass


HEADER = ['Date', 'Time', 'Recording onset', 'Duration', 'Annotation', 'Linked channel']
COUNT = ('Hypopnea', 'Obstructive apnea', 'Central apnea', 'Mixed apnea', 'Central hypopnea')
SKIP = ('RERA', 'EEG arousal', 'Limb movement', 'Lights off', 'Lights on')
STAGE = {'Sleep stage N1': 'S', 'Sleep stage N2': 'S', 'Sleep stage N3': 'S', 'Sleep stage R': 'S', 'Sleep stage W': 'W'}
EPOCH = 30
oxiread.LABEL['ipa'] = {'spo2': 'SaO2'}
oxiread.UNIT['ipa'] = {'spo2': '%'}


def scoring(text):
    """cls: one class per 30 s epoch from onset 0. ev: onset in s of each counted event."""
    ln = text.splitlines()
    if not ln or [c.strip() for c in ln[0].split(',')] != HEADER:
        raise Stop('annotation header not as expected')
    cls = []; ev = []
    for x in ln[1:]:
        if not x.strip():
            continue
        p = [c.strip() for c in x.split(',')]
        if len(p) != 6:
            raise Stop('annotation row without six cells')
        try:
            on = float(p[2]); du = float(p[3])
        except ValueError:
            raise Stop('annotation row not as expected')
        if not (math.isfinite(on) and math.isfinite(du)):
            raise Stop('annotation row not as expected')
        nm = p[4]
        if nm.startswith('Sleep stage'):
            if nm not in STAGE:
                raise Stop('stage name not in the rules: ' + nm[:24])
            if du != EPOCH or on != EPOCH * len(cls):
                raise Stop('stage row not on the 30 s grid')
            cls.append(STAGE[nm])
        elif nm in SKIP:
            continue
        elif nm in COUNT:
            ev.append(on)
        else:
            raise Stop('event name not in the rules: ' + nm[:24])
    if not cls:
        raise Stop('no stage row')
    for t in ev:
        if t < 0 or t >= EPOCH * len(cls):
            raise Stop('event outside the staged time')
    return {'cls': cls, 'ev': ev}


def signal(edf_path):
    """1 Hz oximetry series of the signal file, from its start (rule 5). There is no pulse channel."""
    return oxiread.series(oxiread.header(edf_path), 'ipa', 'spo2')


def fit(x, n_sec):
    """The series cut, or filled with missing values, to the staged time."""
    y = np.full(n_sec, np.nan)
    k = min(n_sec, len(x))
    y[:k] = x[:k]
    return y


def index(w, spo2):
    n = len(w['cls'])
    s = oxiread._pack(fit(spo2, EPOCH * n), None, {'files': 1, 'gaps': 0, 'diff': 0.0})
    ivs = [(float(EPOCH * i), float(EPOCH * (i + 1)), c) for i, c in enumerate(w['cls'])]
    return ahiref.index(w['ev'], ivs, float(EPOCH * n), s['valid']), s
