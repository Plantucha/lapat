# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# oxiread.py -- 1 Hz oximetry and pulse-rate reader for the apnoea-severity study.
# Rules: apnoea-severity-loader-rules-2026-12-15.md, section 2. One value per second from the recording start (the median of
# the samples of that second), out-of-range is missing, nothing is interpolated. No free parameter.
import os, re, datetime as dt
import xml.etree.ElementTree as ET
import numpy as np


class Stop(Exception):
    pass


RANGE = {'spo2': (50.0, 100.0), 'pulse': (20.0, 250.0)}
LABEL = {'ucd': {'spo2': 'SpO2', 'pulse': 'Pulse'}, 'psga': {'spo2': 'SpO2', 'pulse': 'PulseRate'}}
UNIT = {'ucd': {'spo2': '%', 'pulse': '1/min'}, 'psga': {'spo2': '%', 'pulse': ''}}
CLOCK_MAX = 600.0


def header(path):
    size = os.path.getsize(path)
    with open(path, 'rb') as f:
        h = f.read(256)
        if len(h) < 256:
            raise Stop('signal header too short')
        try:
            ns = int(h[252:256]); nrec = int(h[236:244]); dur = float(h[244:252]); hl = int(h[184:192])
            d = h[168:176].decode('ascii'); t = h[176:184].decode('ascii')
            yy = int(d[6:8])
            start = dt.datetime(1900 + yy if yy >= 85 else 2000 + yy, int(d[3:5]), int(d[0:2]), int(t[0:2]), int(t[3:5]), int(t[6:8]))
        except Exception:
            raise Stop('signal header not readable')
        if ns <= 0 or dur <= 0 or hl != 256 * (ns + 1):
            raise Stop('signal header not readable')
        H = f.read(ns * 256)
    if len(H) < ns * 256:
        raise Stop('signal header too short')
    g = lambda o, w: [H[o + i * w: o + (i + 1) * w].decode('latin-1').strip() for i in range(ns)]
    o = ns * 96
    try:
        fl = lambda k: [float(x) for x in g(o + ns * 8 * (k + 1), 8)]
        pmin, pmax, dmin, dmax = fl(0), fl(1), fl(2), fl(3)
        nsamp = [int(x) for x in g(o + ns * 40 + ns * 80, 8)]
    except Exception:
        raise Stop('signal header not readable')
    rec = sum(nsamp)
    have = (size - hl) // (2 * rec)
    return dict(path=path, start=start, nrec=have if nrec < 0 else min(nrec, have), dur=dur, hl=hl, lab=g(0, 16), dim=g(o, 8),
                pmin=pmin, pmax=pmax, dmin=dmin, dmax=dmax, nsamp=nsamp, rec=rec)


def series(h, corpus, kind):
    """One value per second of this file for the channel of this kind; None if the pulse channel is absent."""
    label = LABEL[corpus][kind]
    ks = [i for i, l in enumerate(h['lab']) if l == label]
    if not ks:
        if kind == 'spo2':
            raise Stop('no oximetry channel')
        return None
    if len(ks) > 1:
        raise Stop('channel name twice: ' + kind)
    k = ks[0]
    if h['dim'][k] != UNIT[corpus][kind]:
        raise Stop('channel with another unit: ' + kind)
    per = h['nsamp'][k] / h['dur']
    sec = h['nrec'] * h['dur']
    if per < 1 or per != int(per) or sec != int(sec):
        raise Stop('channel with another rate: ' + kind)
    per = int(per); sec = int(sec)
    if h['dmax'][k] == h['dmin'][k]:
        raise Stop('channel without a digital scale: ' + kind)
    if sec == 0:
        return np.zeros(0)
    off = sum(h['nsamp'][:k])
    mm = np.memmap(h['path'], dtype='<i2', mode='r', offset=h['hl'], shape=(h['nrec'], h['rec']))
    x = np.array(mm[:, off: off + h['nsamp'][k]]).reshape(-1).astype(np.float64)
    del mm
    x = (x - h['dmin'][k]) * (h['pmax'][k] - h['pmin'][k]) / (h['dmax'][k] - h['dmin'][k]) + h['pmin'][k]
    x = np.median(x[: sec * per].reshape(sec, per), axis=1)
    lo, hi = RANGE[kind]
    x[(x < lo) | (x > hi)] = np.nan
    return x


def _pack(spo2, pulse, extra):
    out = {'spo2': spo2, 'pulse': pulse, 'valid': np.isfinite(spo2), 'sec': len(spo2)}
    out.update(extra)
    return out


def ucd(rec_path):
    h = header(rec_path)
    return _pack(series(h, 'ucd', 'spo2'), series(h, 'ucd', 'pulse'), {'files': 1, 'gaps': 0, 'diff': 0.0})


def rml_session(path):
    start = durn = None
    for e in ET.parse(path).getroot().iter():
        if e.tag.split('}')[-1] == 'Session':
            for c in e:
                t = c.tag.split('}')[-1]
                if t == 'RecordingStart' and start is None:
                    m = re.match(r'(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d):(\d\d)(\.\d+)?', (c.text or '').strip())
                    if not m:
                        raise Stop('scoring start time not readable')
                    start = dt.datetime(*[int(v) for v in m.groups()[:6]]) + dt.timedelta(seconds=float(m.group(7) or 0))
                elif t == 'Duration' and durn is None:
                    durn = float(c.text)
            break
    if start is None or durn is None:
        raise Stop('no session start or duration')
    return start, durn


def psga(edf_paths, rml_path):
    """Series on the time axis of the scoring file: second k is k seconds after its RecordingStart."""
    start, durn = rml_session(rml_path)
    hs = [header(p) for p in edf_paths]
    hs = sorted([h for h in hs if h['nrec'] > 0], key=lambda h: h['start'])
    if not hs:
        raise Stop('no signal file with data')
    base = hs[0]['start']
    diff = (start - base).total_seconds()
    if abs(diff) > CLOCK_MAX:
        raise Stop('clock of scoring and signal differ')
    n = int(np.ceil(durn - 1e-9))
    shift = int(round(diff))
    out = {'spo2': np.full(n, np.nan), 'pulse': np.full(n, np.nan)}
    have_pulse = True
    end = None; gaps = 0
    for h in hs:
        p = (h['start'] - base).total_seconds()
        if end is not None:
            if p < end - 1e-6:
                raise Stop('signal files overlap')
            if p > end + 1e-6:
                gaps += 1
        end = p + h['nrec'] * h['dur']
        for kind in ('spo2', 'pulse'):
            x = series(h, 'psga', kind)
            if x is None:
                have_pulse = False
                continue
            a = int(round(p)) - shift
            lo = max(0, a); hi = min(n, a + len(x))
            if hi > lo:
                out[kind][lo:hi] = x[lo - a: hi - a]
    return _pack(out['spo2'], out['pulse'] if have_pulse else None, {'files': len(hs), 'gaps': gaps, 'diff': diff})
