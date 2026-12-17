# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# isl.py -- iSLEEPS loader for the apnoea-severity study: workbook (sleep profile and flow events) and signal file.
# Rules: pre-statements/2026-12-15-apnoea-reference-rules.note-2.md (amendment A3), rules 2 to 7.
# Standard library and numpy only. No free parameter. A name or a form that the rules do not hold raises Stop.
import re, zipfile, hashlib
import xml.etree.ElementTree as ET
import numpy as np
import ahiref, oxiread


class Stop(ahiref.Stop):
    pass


class Empty(Exception):
    """The event sheet has its header and no row (rule 7): the recording is dropped, it is not an index of zero."""


NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
RNS = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
PNS = '{http://schemas.openxmlformats.org/package/2006/relationships}'
COUNT = ('Obstructive Apnea', 'Central Apnea', 'Mixed Apnea', 'Hypopnea', 'Obstructive Hypopnea', 'Central Hypopnea')
SKIP = ('RERA', 'Body event')
STAGE = {'N1': 'S', 'N2': 'S', 'N3': 'S', 'N4': 'S', 'REM': 'S', 'Wake': 'W', 'A': 'U', 'Artefact': 'U', 'Movement': 'U'}
EPOCH = 30
oxiread.LABEL['isl'] = {'spo2': 'SPO2', 'pulse': 'Pulse'}
oxiread.UNIT['isl'] = {'spo2': '%', 'pulse': 'bpm'}


def _book(path):
    z = zipfile.ZipFile(path)
    ss = []
    if 'xl/sharedStrings.xml' in z.namelist():
        for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(NS + 'si'):
            ss.append(''.join(t.text or '' for t in si.iter(NS + 't')))
    rel = {r.get('Id'): r.get('Target') for r in ET.fromstring(z.read('xl/_rels/workbook.xml.rels')).iter(PNS + 'Relationship')}
    sheets = {}
    for s in ET.fromstring(z.read('xl/workbook.xml')).iter(NS + 'sheet'):
        t = rel[s.get(RNS + 'id')]
        sheets[s.get('name')] = t[1:] if t.startswith('/') else 'xl/' + t
    return z, ss, sheets


def _rows(z, ss, part):
    """One dict per row: column letter -> ('s', text) for a string cell, (type, text) for another cell with a value."""
    out = []
    for row in ET.fromstring(z.read(part)).iter(NS + 'row'):
        cells = {}
        for c in row.iter(NS + 'c'):
            col = re.match(r'[A-Z]+', c.get('r')).group(0)
            t = c.get('t'); v = c.find(NS + 'v')
            if t == 's' and v is not None:
                cells[col] = ('s', ss[int(v.text)])
            elif t == 'inlineStr':
                cells[col] = ('s', ''.join(x.text or '' for x in c.iter(NS + 't')))
            elif v is not None:
                cells[col] = (t or 'n', v.text)
        out.append(cells)
    return out


def _num(cell):
    if cell is None or cell[0] == 's':
        return None
    try:
        return float(cell[1])
    except ValueError:
        return None


def _profile(R):
    hi = next((i for i, r in enumerate(R) if 'A' in r and r['A'][0] == 's' and r['A'][1].strip() == 'Time'), None)
    if hi is None:
        raise Stop('profile without a header')
    head = {r['A'][1].strip(): r.get('B') for r in R[:hi] if 'A' in r and r['A'][0] == 's'}
    rate = head.get('Rate [s]')
    try:
        rate = None if rate is None else float(rate[1])
    except ValueError:
        rate = None
    if rate != EPOCH:
        raise Stop('profile epoch is not 30 s')
    ts = []; names = []
    for r in R[hi + 1:]:
        t = _num(r.get('A'))
        if t is None or 'B' not in r or r['B'][0] != 's':
            raise Stop('profile row not as expected')
        nm = r['B'][1].strip()
        if nm not in STAGE:
            raise Stop('stage name not in the rules table: ' + nm[:16])
        ts.append(t); names.append(nm)
    if not ts:
        raise Stop('profile without an epoch')
    for a, b in zip(ts, ts[1:]):
        if round((b - a) * 86400.0) != EPOCH:
            raise Stop('profile step is not 30 s')
    return ts[0], names


def _flow(R, t0, n_ep):
    hi = next((i for i, r in enumerate(R) if any(c[0] == 's' and c[1].strip() == 'Event name' for c in r.values())), None)
    if hi is None:
        raise Stop('event sheet without a header')
    H = {v[1].strip(): k for k, v in R[hi].items() if v[0] == 's'}
    if 'Time start' not in H:
        raise Stop('event sheet without a start column')
    cs, cn, cg = H['Time start'], H['Event name'], H.get('Sleep stage')
    body = [r for r in R[hi + 1:] if r]
    if not body:
        raise Empty('event list empty')
    ev = []
    for r in body:
        if cn not in r or r[cn][0] != 's':
            raise Stop('event row without a name')
        nm = r[cn][1].strip()
        if nm in SKIP:
            continue
        if nm not in COUNT:
            raise Stop('event name not in the rules table: ' + nm[:24])
        ser = _num(r.get(cs))
        if ser is None:
            raise Stop('event row without a start time')
        off = round((ser - t0) * 86400.0, 3)
        if off < 0 or off >= n_ep * EPOCH:
            raise Stop('event outside the profile')
        cell = r[cg][1].strip() if cg is not None and cg in r and r[cg][0] == 's' else None
        ev.append((off, nm, cell, ser))
    return ev


def workbook(path):
    """t0: day serial of the first epoch. cls / names: one per 30 s epoch. ev: (seconds from t0, name, own stage cell or
    None, day serial) of each counted event. cell_n / cell_diff: counted events with an own stage cell, and how many of
    these cells differ from the stage of the profile epoch that holds the event start (reported, not used)."""
    z, ss, sheets = _book(path)
    if 'Sleep profile' not in sheets:
        raise Stop('no profile sheet')
    if 'Flow Events' not in sheets:
        raise Stop('no event sheet')
    t0, names = _profile(_rows(z, ss, sheets['Sleep profile']))
    ev = _flow(_rows(z, ss, sheets['Flow Events']), t0, len(names))
    with_cell = [e for e in ev if e[2] is not None]
    diff = sum(1 for e in with_cell if e[2] != names[int(e[0] // EPOCH)])
    return {'t0': t0, 'cls': [STAGE[n] for n in names], 'names': names, 'ev': ev, 'cell_n': len(with_cell), 'cell_diff': diff}


def key(w):
    """The counted events of a workbook as names and times of day (to 0.01 s), for the comparisons of rule 8."""
    return tuple(sorted((e[1], round((e[3] % 1.0) * 86400.0, 2)) for e in w['ev']))


def signal(edf_path, t0, n_sec):
    """1 Hz series on the time axis of the profile (rule 5): second k is k seconds after the first epoch."""
    h = oxiread.header(edf_path)
    s = h['start']
    diff = (((t0 % 1.0) * 86400.0 - (s.hour * 3600 + s.minute * 60 + s.second) + 43200.0) % 86400.0) - 43200.0
    if abs(diff) > oxiread.CLOCK_MAX:
        raise Stop('clock of profile and signal differ')
    shift = int(round(diff))
    out = {}
    for kind in ('spo2', 'pulse'):
        x = oxiread.series(h, 'isl', kind)
        if x is None:
            out[kind] = None
            continue
        y = np.full(n_sec, np.nan)
        lo = max(0, -shift); hi = min(n_sec, len(x) - shift)
        if hi > lo:
            y[lo:hi] = x[lo + shift: hi + shift]
        out[kind] = y
    return oxiread._pack(out['spo2'], out['pulse'], {'files': 1, 'gaps': 0, 'diff': diff})


def index(w, valid=None):
    n = len(w['cls'])
    ivs = [(float(EPOCH * i), float(EPOCH * (i + 1)), c) for i, c in enumerate(w['cls'])]
    return ahiref.index([e[0] for e in w['ev']], ivs, float(EPOCH * n), valid)


def fingerprint(edf_path):
    """Start stamp, record count and SHA-256 of the first 256 kB of data (rule 8)."""
    with open(edf_path, 'rb') as f:
        h = f.read(256)
        if len(h) < 256:
            raise Stop('signal header too short')
        try:
            ns = int(h[252:256]); nrec = int(h[236:244])
        except ValueError:
            raise Stop('signal header not readable')
        f.read(ns * 256)
        data = f.read(262144)
    return (h[168:184].decode('latin-1'), nrec, hashlib.sha256(data).hexdigest())
