# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# ahiref.py -- reference-index loader for the apnoea-severity study (events and sleep time only).
# Rules: apnoea-severity-loader-rules-2026-12-15.md, sections 1 and 3, with amendment A1 of 2026-12-15.
# Standard library only. No free parameter. A name that the rules table does not hold raises Stop.
import re
import xml.etree.ElementTree as ET


class Stop(Exception):
    pass


UCD_COUNT = ('APNEA-O', 'APNEA-C', 'APNEA-M', 'HYP-O', 'HYP-C', 'HYP-M')
UCD_SKIP = ('PB', 'POSSIBLE')
UCD_STAGE = {'0': 'W', '1': 'S', '2': 'S', '3': 'S', '4': 'S', '5': 'S', '6': 'U', '7': 'U', '8': 'U'}
RML_COUNT = ('ObstructiveApnea', 'CentralApnea', 'MixedApnea', 'Hypopnea', 'ObstructiveHypopnea')
RML_SKIP = ('PeriodicRespiration', 'RERA')
RML_STAGE = {'Wake': 'W', 'NonREM1': 'S', 'NonREM2': 'S', 'NonREM3': 'S', 'REM': 'S', 'NotScored': 'U'}
TIME = re.compile(r'(\d\d):(\d\d):(\d\d)$')


def index(events, ivs, rec_sec, valid=None):
    """events: start seconds of the counted events. ivs: (a, b, cls) with cls S, W or U, not overlapping.
    valid: one truth value per second of valid oximetry, or None (absent, never zero)."""
    ivs = sorted(ivs)
    for (a, b, c), (a2, b2, c2) in zip(ivs, ivs[1:]):
        if a2 < b - 1e-9:
            raise Stop('staging intervals overlap')
    n_sleep = 0
    for t in events:
        for a, b, c in ivs:
            if a <= t < b:
                if c == 'S':
                    n_sleep += 1
                break
    sleep = sum(b - a for a, b, c in ivs if c == 'S')
    out = {'n_all': len(events), 'n_sleep': n_sleep, 'sleep_h': sleep / 3600.0, 'rec_h': rec_sec / 3600.0,
           'scored_h': sum(b - a for a, b, c in ivs if c != 'U') / 3600.0, 'n_valid': None, 'valid_h': None}
    if valid is not None:
        nv = 0
        for t in events:
            k = int(t)
            if 0 <= k < len(valid) and valid[k]:
                nv += 1
        out['n_valid'] = nv
        out['valid_h'] = sum(1 for v in valid if v) / 3600.0
    return out


def ucd(rec_path, stage_path, evt_path, valid=None):
    with open(rec_path, 'rb') as f:
        h = f.read(256)
    if len(h) < 256:
        raise Stop('signal header too short')
    m = re.match(r'(\d\d)\.(\d\d)\.(\d\d)$', h[176:184].decode('ascii', 'replace'))
    if not m:
        raise Stop('no start time in the signal header')
    start = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3))
    total = int(h[236:244]) * float(h[244:252])
    codes = open(stage_path, errors='replace').read().split()
    if abs(len(codes) * 30 - total) > 60:
        raise Stop('stage count and recording length differ')
    ivs = []
    for i, c in enumerate(codes):
        if c not in UCD_STAGE:
            raise Stop('stage code not in the rules table: ' + c[:8])
        if 30.0 * i < total:
            ivs.append((30.0 * i, min(30.0 * (i + 1), total), UCD_STAGE[c]))
    events = []
    head = 0
    for ln in open(evt_path, errors='replace').read().splitlines():
        ln = ln.replace('\x1a', '').strip()
        if not ln:
            continue
        p = ln.split()
        m = TIME.match(p[0])
        if not m:
            head += 1
            if head > 3:
                raise Stop('row that is neither header nor event')
            continue
        if len(p) < 2:
            raise Stop('event row without a type')
        ty = p[1]
        if ty in UCD_SKIP:
            continue
        if ty not in UCD_COUNT:
            raise Stop('event type not in the rules table: ' + ty[:16])
        sod = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3))
        off = (sod - start) % 86400
        if off >= total:
            raise Stop('event outside the recording')
        events.append(float(off))
    if head != 3:
        raise Stop('event list header not as expected')
    return index(events, ivs, total, valid)


def _strip(t):
    return t.split('}')[-1]


def psga(rml_path, valid=None):
    root = ET.parse(rml_path).getroot()
    durn = None
    changes = None
    evroot = None

    def walk(e, path):
        nonlocal durn, changes, evroot
        t = _strip(e.tag)
        pp = path + '/' + t
        if pp.endswith('/Acquisition/Sessions/Session') and durn is None:
            for c in e:
                if _strip(c.tag) == 'Duration':
                    durn = float(c.text)
        elif pp.endswith('/ScoringData/StagingData/UserStaging/NeuroAdultAASMStaging') and changes is None:
            changes = [(float(s.get('Start')), s.get('Type')) for s in e if _strip(s.tag) == 'Stage']
        elif pp.endswith('/ScoringData/Events') and evroot is None:
            evroot = e
        for c in e:
            walk(c, pp)

    walk(root, '')
    if durn is None:
        raise Stop('no session duration')
    if not changes:
        raise Stop('no user staging')
    if evroot is None:
        raise Stop('no event list')
    changes.sort()
    ivs = []
    if changes[0][0] > 0:
        ivs.append((0.0, changes[0][0], 'U'))
    for i, (s, ty) in enumerate(changes):
        if ty not in RML_STAGE:
            raise Stop('stage type not in the rules table: ' + str(ty)[:16])
        if s < 0 or s >= durn:
            raise Stop('stage change outside the session')
        e = changes[i + 1][0] if i + 1 < len(changes) else durn
        if e > s:
            ivs.append((s, e, RML_STAGE[ty]))
    events = []
    for ev in evroot:
        if _strip(ev.tag) != 'Event' or ev.get('Family') != 'Respiratory':
            continue
        ty = ev.get('Type')
        if ty in RML_SKIP:
            continue
        if ty not in RML_COUNT:
            raise Stop('event type not in the rules table: ' + str(ty)[:24])
        t = float(ev.get('Start'))
        if t < 0 or t >= durn:
            raise Stop('event outside the session')
        events.append(t)
    return index(events, ivs, durn, valid)
