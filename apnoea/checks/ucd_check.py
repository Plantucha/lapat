# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""ucd_check.py -- one check of the UCD reference of the study against the subject table of the makers (note 11).

  python3 -I -B ucd_check.py selftest
  python  -I -B ucd_check.py real <subject table .xls> <reference table .tsv> <id map .tsv>

The real mode needs the package xlrd. It prints pooled figures only: no recording is named, and the joined rows are not
written. Its out file is `ucd_check_result.txt` in the folder of the subject table: the path is not an argument, and the
mode does not start where that file is. Status 0: done; 2: a stop, nothing written. The makers' index is not used as a
reference in any place.
"""
import os
import sys

ROWS = 25                              # data rows of the subject table, and UCD recordings of the reference table
AGREE_AT_LEAST = 23                    # pairs of variant a within WITHIN (the limit itself counts as within)
WITHIN = 1.0
BANDS = (5.0, 15.0, 30.0)
HEAD = {'id': 'Study Number', 'ahi': 'PSG AHI', 'age': 'Age', 'sex': 'Gender', 'dur': 'Study Duration (hr)',
        'eff': 'Sleep Efficiency (%)'}
SHEET_HEAD = ['S/No', 'Study Number', 'Height (cm)', 'Weight (kg)', 'Gender', 'PSG Start Time', 'PSG AHI', 'BMI', 'Age',
              'Epworth Sleepiness Score', 'Study Duration (hr)', 'Sleep Efficiency (%)', '', 'No of data blocks in EDF']
OUT_NAME = 'ucd_check_result.txt'
NUMBER_CELLS = ('ahi', 'age', 'dur', 'eff')
TEXT_CELLS = ('id', 'sex')
REF_COLUMNS = ('corpus', 'hid', 'n_all', 'n_sleep', 'sleep_h', 'rec_h', 'ref_primary', 'drop')
VARIANTS = (('a', 'events in sleep, an hour of sleep (the primary reference)'),
            ('b', 'all events, an hour of recording'),
            ('c', 'all events, an hour of sleep'))


class Stop(Exception):
    """An input does not have the stated form. The text names no cell value."""


def median(v):
    s = sorted(v)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


def ranks(v):
    order = sorted(range(len(v)), key=lambda k: v[k])
    r = [0.0] * len(v)
    k = 0
    while k < len(order):
        j = k
        while j + 1 < len(order) and v[order[j + 1]] == v[order[k]]:
            j += 1
        for m in range(k, j + 1):
            r[order[m]] = (k + j) / 2.0 + 1.0
        k = j + 1
    return r


def spearman(x, y):
    if len(x) < 3:
        return None
    a, b = ranks(x), ranks(y)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    saa = sum((u - ma) ** 2 for u in a)
    sbb = sum((u - mb) ** 2 for u in b)
    if saa == 0 or sbb == 0:
        return None
    return sum((u - ma) * (w - mb) for u, w in zip(a, b)) / (saa * sbb) ** 0.5


def band(v):
    return sum(1 for b in BANDS if v >= b)


def figures(pairs):
    """pairs: (figure of the study, figure of the makers). The difference is study minus makers."""
    d = [s - m for s, m in pairs]
    a = [abs(u) for u in d]
    return {'n': len(pairs), 'median_d': median(d), 'min_d': min(d), 'max_d': max(d), 'median_abs': median(a),
            'within_half': sum(1 for u in a if u <= 0.5), 'within_1': sum(1 for u in a if u <= WITHIN),
            'over_5': sum(1 for u in a if u > 5.0), 'spearman': spearman([p[0] for p in pairs], [p[1] for p in pairs]),
            'band_differs': sum(1 for s, m in pairs if band(s) != band(m))}


def variant(row, name):
    """The index of one row of the reference table under a variant; None where it has no value."""
    if name == 'a':
        return float(row['ref_primary']) if row['ref_primary'] != '' else None
    hours = float(row['rec_h']) if name == 'b' else float(row['sleep_h'])
    return float(row['n_all']) / hours if hours > 0 else None


def join(subjects, ref_rows, idmap):
    """subjects: dicts with the keys of HEAD. ref_rows: rows of the reference table of corpus ucd. idmap: (corpus, name,
    hid). A row and a recording are joined if the study number, in small letters and with no space at an end, is the
    name of the recording as the id map has it; the name of the recording is not changed. A study number, a name of the
    id map or a recording of the reference table that comes twice stops the run."""
    names = [name for corpus, name, hid in idmap if corpus == 'ucd']
    if len(set(names)) != len(names):
        raise Stop('a recording name comes twice in the id map')
    hid_of = {name: hid for corpus, name, hid in idmap if corpus == 'ucd'}
    keys = [str(s['id']).strip(' ').lower() for s in subjects]
    if len(set(keys)) != len(keys):
        raise Stop('a study number comes twice')
    row_of = {r['hid']: r for r in ref_rows}
    if len(row_of) != len(ref_rows):
        raise Stop('a recording comes twice in the reference table')
    joined, no_partner = [], 0
    for s, key in zip(subjects, keys):
        hid = hid_of.get(key)
        if hid is None or hid not in row_of:
            no_partner += 1
            continue
        joined.append((s, row_of[hid]))
    return joined, no_partner, len(ref_rows) - len(joined)


def report(joined, no_partner, no_row):
    """(lines, outcome). The outcome is the rule A11.5 of the note."""
    L = ['rows of the subject table with no recording: %d' % no_partner,
         'recordings with no row of the subject table: %d' % no_row,
         'joined: %d' % len(joined)]
    within = {}
    for name, words in VARIANTS:
        pairs = [(variant(r, name), float(s['ahi'])) for s, r in joined if variant(r, name) is not None]
        within[name] = (sum(1 for a, b in pairs if abs(a - b) <= WITHIN), len(pairs))
        if not pairs:
            L.append('variant %s (%s): no pair' % (name, words))
            continue
        f = figures(pairs)
        rho = 'no value' if f['spearman'] is None else '%.3f' % f['spearman']
        L.append('variant %s (%s): n %d; study minus makers: median %.2f, least %.2f, most %.2f; median absolute %.2f; '
                 'within 0.5: %d; within 1.0: %d; over 5.0: %d; rank correlation %s; band differs: %d'
                 % (name, words, f['n'], f['median_d'], f['min_d'], f['max_d'], f['median_abs'], f['within_half'],
                    f['within_1'], f['over_5'], rho, f['band_differs']))
    wb, wc = within['b'][0], within['c'][0]
    L.append('nearer of the variants b and c, by the count within 1.0: %s (b %d, c %d)'
             % ('b' if wb > wc else ('c' if wc > wb else 'b and c are equal'), wb, wc))
    if joined:
        implied = [float(s['ahi']) * float(s['dur']) * float(s['eff']) / 100.0 for s, r in joined]
        for key, words in (('n_sleep', 'events in sleep'), ('n_all', 'all events')):
            d = [float(r[key]) - m for (s, r), m in zip(joined, implied)]
            L.append('%s of the study minus (makers index times duration times efficiency): median %.1f, median absolute %.1f'
                     % (words, median(d), median([abs(u) for u in d])))
        sl = [abs(float(r['sleep_h']) - float(s['dur']) * float(s['eff']) / 100.0) for s, r in joined]
        rc = [abs(float(r['rec_h']) - float(s['dur'])) for s, r in joined]
        L.append('hours of sleep, study against duration times efficiency: median absolute difference %.2f, most %.2f, over 0.25 h: %d'
                 % (median(sl), max(sl), sum(1 for u in sl if u > 0.25)))
        L.append('hours of recording, study against the duration cell: median absolute difference %.2f, most %.2f, over 0.25 h: %d'
                 % (median(rc), max(rc), sum(1 for u in rc if u > 0.25)))
        ages = [float(s['age']) for s, r in joined]
        L.append('age of the joined rows: %g to %g' % (min(ages), max(ages)))
        sexes = {}
        for s, r in joined:
            sexes[str(s['sex'])] = sexes.get(str(s['sex']), 0) + 1
        L.append('sex cells of the joined rows: %s' % ', '.join('%r %d' % kv for kv in sorted(sexes.items())))
    else:
        L.append('counted events, hours, age and sex cells: no joined row, so no figure')
    agrees = (len(joined) == ROWS and no_partner == 0 and no_row == 0 and within['a'][1] == ROWS
              and within['a'][0] >= AGREE_AT_LEAST)
    L.append('outcome by the rule of the note: %s' % ('AGREES' if agrees else 'DOES NOT AGREE'))
    return L, agrees


def read_subjects(sh):
    """sh: a sheet (nrows, ncols, cell_value, cell_type; type 1 is text, type 2 is a number)."""
    heads = [str(sh.cell_value(0, c)).strip() for c in range(sh.ncols)] if sh.nrows > 0 else []
    if heads != SHEET_HEAD:
        raise Stop('the header row is not the stated one')
    col = {key: heads.index(name) for key, name in HEAD.items()}
    if sh.nrows - 1 != ROWS:
        raise Stop('the sheet does not have %d data rows' % ROWS)
    out = []
    for r in range(1, sh.nrows):
        for key in NUMBER_CELLS:
            if sh.cell_type(r, col[key]) != 2:
                raise Stop('a cell of %r is not a number (line %d)' % (HEAD[key], r + 1))
        for key in TEXT_CELLS:
            if sh.cell_type(r, col[key]) != 1:
                raise Stop('a cell of %r is not text (line %d)' % (HEAD[key], r + 1))
        out.append({key: sh.cell_value(r, c) for key, c in col.items()})
    return out


def read_tsv(path, columns=None, cells=None):
    """Rows of a tab-separated file. With `columns`: the first line is a header that must hold them; rows are dicts.
    With `cells`: no header, each line has that many cells; rows are tuples. An empty last line is allowed; a carriage
    return, an empty line elsewhere or a line with another count of cells stops the run."""
    with open(path, newline='') as f:
        text = f.read()
    if '\r' in text:
        raise Stop('a carriage return in %s' % os.path.basename(path))
    lines = text.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    if columns is not None:
        if not lines:
            raise Stop('no header in %s' % os.path.basename(path))
        head = lines.pop(0).split('\t')
        if any(head.count(c) != 1 for c in columns):
            raise Stop('a column is not there once in %s' % os.path.basename(path))
        cells = len(head)
    rows = []
    for k, ln in enumerate(lines):
        got = ln.split('\t')
        if len(got) != cells:
            raise Stop('a line of %s does not have %d cells' % (os.path.basename(path), cells))
        rows.append(dict(zip(head, got)) if columns is not None else tuple(got))
    return rows


def real(sheet, ref_path, idmap_path, out):
    if os.path.exists(out):
        print('stop: the out file is there (the check runs once)')
        return 2
    try:
        subjects = read_subjects(sheet)
        ref_rows = [r for r in read_tsv(ref_path, columns=REF_COLUMNS) if r['corpus'] == 'ucd' and r['drop'] == '']
        if len(ref_rows) != ROWS:
            raise Stop('the reference table does not have %d kept UCD recordings' % ROWS)
        joined, no_partner, no_row = join(subjects, ref_rows, read_tsv(idmap_path, cells=3))
        try:
            L, agrees = report(joined, no_partner, no_row)
        except (ValueError, KeyError):
            raise Stop('a cell of the reference table is not a number')
    except Stop as e:
        print('stop: %s' % e)
        return 2
    L.insert(0, 'rows of the subject table: %d; recordings of the reference table (UCD, kept): %d' % (len(subjects), len(ref_rows)))
    with open(out, 'x') as f:
        f.write('\n'.join(L) + '\n')
    print('\n'.join(L))
    return 0


# ---- self-test on made-up rows ----

class FakeSheet:
    """A sheet made of rows of cells; a str cell is text (type 1), a float cell is a number (type 2), None is empty."""

    def __init__(self, rows):
        self.rows = rows
        self.nrows = len(rows)
        self.ncols = max(len(r) for r in rows) if rows else 0

    def cell_value(self, r, c):
        v = self.rows[r][c] if c < len(self.rows[r]) else None
        return '' if v is None else v

    def cell_type(self, r, c):
        v = self.rows[r][c] if c < len(self.rows[r]) else None
        return 0 if v is None else (1 if isinstance(v, str) else 2)


def made_sheet(n=ROWS, ahi=lambda k: float(k)):
    rows = [[None if h == '' else h for h in SHEET_HEAD]]
    for k in range(n):
        rows.append([float(k + 1), 'MADEUP%02d' % k, 170.0, 80.0, 'M' if k % 5 else 'F', '22:00:00', ahi(k), 27.5, 40.0 + k,
                     ' 9 ', 8.0, 62.5, None, 900.0])
    return rows


def made_ref(n=ROWS, shift=lambda k: 0.4):
    """Reference rows: 5 h of sleep, 8 h of recording; the primary reference is k plus a shift."""
    head = ['corpus', 'hid', 'n_all', 'n_sleep', 'n_valid', 'sleep_h', 'scored_h', 'rec_h', 'ref_primary', 'ref_secondary', 'drop']
    rows = [['ucd', 'hid%02dzz' % k, '%d' % (8 * k), '%d' % (5 * k), '0', '5.0000', '5.0000', '8.0000', '%.3f' % (k + shift(k)), '', '']
            for k in range(n)]
    rows.append(['psga', 'hidpsga', '10', '10', '0', '5.0000', '5.0000', '8.0000', '2.000', '', ''])
    rows.append(['psga', 'hiddrop', '', '', '', '', '', '', '', '', 'no signal folder'])
    return head, rows


def selftest():
    import contextlib
    import io
    import shutil
    import tempfile
    bad = []
    count = [0]
    outputs = []

    def ck(name, cond):
        count[0] += 1
        print('%s: %s' % ('ok  ' if cond else 'FAIL', name))
        if not cond:
            bad.append(name)

    def stops(call, words):
        try:
            call()
        except Stop as e:
            return str(e).startswith(words)
        return False

    ck('median of an even count', median([4, 1, 3, 2]) == 2.5)
    ck('ranks with equal values', ranks([10, 20, 10, 30]) == [1.5, 3.0, 1.5, 4.0])
    ck('rank correlation of a rising pair is 1', abs(spearman([1, 2, 3, 4], [2, 3, 5, 9]) - 1.0) < 1e-12)
    ck('rank correlation by hand', abs(spearman([1, 2, 3, 4], [1, 3, 2, 4]) - 0.8) < 1e-12)
    ck('rank correlation of two pairs has no value', spearman([1, 2], [1, 2]) is None)
    ck('rank correlation of a constant side has no value', spearman([1, 2, 3], [5, 5, 5]) is None)
    ck('bands', [band(v) for v in (4.99, 5, 14.99, 15, 29.99, 30)] == [0, 1, 1, 2, 2, 3])
    f = figures([(10.4, 10.0), (20.0, 21.0), (36.0, 30.0), (4.5, 5.0)])     # d: 0.4, -1.0, 6.0, -0.5
    ck('figures: differences', abs(f['median_d'] - (-0.05)) < 1e-9 and f['min_d'] == -1.0 and f['max_d'] == 6.0)
    ck('figures: counts; a difference of exactly 1.0 and of exactly 0.5 is within', (f['within_half'], f['within_1'], f['over_5'], f['band_differs']) == (2, 3, 1, 1))
    ck('figures: median absolute', abs(f['median_abs'] - 0.75) < 1e-9)
    # the join
    ref = [{'hid': 'h%d' % k, 'ref_primary': '%.3f' % (10.0 + k), 'n_all': str(100 + 10 * k), 'n_sleep': str(50 + 5 * k),
            'rec_h': '8.0000', 'sleep_h': '5.0000'} for k in range(4)]
    ref[3]['ref_primary'] = ''
    idmap = [('ucd', 'name%d' % k, 'h%d' % k) for k in range(4)] + [('psga', 'name0', 'h1')]
    subj = [{'id': ' NAME%d ' % k, 'ahi': 10.0 + k, 'age': 30.0 + k, 'sex': 'M', 'dur': 8.0, 'eff': 62.5} for k in range(3)]
    subj.append({'id': 'OTHER', 'ahi': 1.0, 'age': 50.0, 'sex': 'F', 'dur': 8.0, 'eff': 50.0})
    joined, no_partner, no_row = join(subj, ref, idmap)
    ck('join: three joined, one row with no recording, one recording with no row', (len(joined), no_partner, no_row) == (3, 1, 1))
    ck('join: the same name in another corpus is not taken (it stands last in the id map and points at another recording)',
       [r['hid'] for s, r in joined] == ['h0', 'h1', 'h2'])
    ck('join: a study number twice stops', stops(lambda: join(subj[:1] * 2, ref, idmap), 'a study number comes twice'))
    ck('join: study numbers that differ only in the letter case stop',
       stops(lambda: join([subj[0], dict(subj[0], id='name0')], ref, idmap), 'a study number comes twice'))
    ck('join: a recording name twice in the id map stops', stops(lambda: join(subj, ref, idmap + [('ucd', 'name1', 'h3')]), 'a recording name comes twice'))
    ck('join: a recording twice in the reference table stops', stops(lambda: join(subj, ref + [ref[0]], idmap), 'a recording comes twice'))
    up = [('ucd', 'NAME0', 'h0')] + idmap[1:]
    ck('join: the name of the recording is not changed: a name in capital letters in the id map is not joined', join(subj, ref, up)[:2][1] == 2)
    ck('join: a tab at the end of a study number is not taken away', join([dict(subj[0], id='name0\t')], ref, idmap)[1] == 1)
    ck('variant b is all events an hour of recording', variant(ref[1], 'b') == 110 / 8.0)
    ck('variant c is all events an hour of sleep', variant(ref[1], 'c') == 110 / 5.0)
    ck('variant a with no primary reference has no value', variant(ref[3], 'a') is None)
    L, agrees = report(joined, no_partner, no_row)
    outputs.append('\n'.join(L))
    ck('report: three rows do not agree', agrees is False)
    ck('report: variant a line', any(ln.startswith('variant a') and 'n 3;' in ln and 'median 0.00' in ln and 'within 0.5: 3' in ln for ln in L))
    ck('report: variant b line', any(ln.startswith('variant b') and 'median 2.75' in ln for ln in L))   # 12.5-10, 13.75-11, 15-12
    ck('report: hours of sleep agree', any(ln.startswith('hours of sleep') and 'most 0.00' in ln for ln in L))
    ck('report: age line', any(ln == 'age of the joined rows: 30 to 32' for ln in L))
    ck('report: the sex cells are counted as they are', any(ln == "sex cells of the joined rows: 'M' 3" for ln in L))
    # implied events: makers 10, 11, 12 an hour times 5 h = 50, 55, 60; the study has 50, 55, 60 in sleep and 100, 110, 120 in all
    ck('report: events in sleep against the implied count', any(ln.startswith('events in sleep of the study minus') and 'median 0.0, median absolute 0.0' in ln for ln in L))
    ck('report: all events against the implied count', any(ln.startswith('all events of the study minus') and 'median 55.0, median absolute 55.0' in ln for ln in L))
    ck('report: nearer of b and c (b: 0 within, c: 0 within)', any(ln == 'nearer of the variants b and c, by the count within 1.0: b and c are equal (b 0, c 0)' for ln in L))
    ck('report: variant c line', any(ln.startswith('variant c') and 'n 3;' in ln and 'median 11.00' in ln for ln in L))   # 20-10, 22-11, 24-12
    ck('report: hours of recording agree', any(ln.startswith('hours of recording') and 'most 0.00, over 0.25 h: 0' in ln for ln in L))
    L0, agrees0 = report([], 4, 4)
    outputs.append('\n'.join(L0))
    ck('report: no joined row: one line says so, each variant has no pair, the line of b and c and the outcome are there',
       agrees0 is False and L0.count('counted events, hours, age and sex cells: no joined row, so no figure') == 1
       and sum(1 for ln in L0 if ln.endswith(': no pair')) == 3
       and 'nearer of the variants b and c, by the count within 1.0: b and c are equal (b 0, c 0)' in L0
       and L0[-1] == 'outcome by the rule of the note: DOES NOT AGREE' and len(L0) == 9)
    ck('report: with a joined row the line of no joined row is not there', not any('no joined row' in ln for ln in L))

    # the whole real mode on made-up files: a fake sheet and two temporary files
    d = tempfile.mkdtemp()

    def files(head, rows, idrows, crlf=False):
        count[0] += 1
        rp, ip = os.path.join(d, 'ref%d.tsv' % count[0]), os.path.join(d, 'idmap%d.tsv' % count[0])
        end = '\r\n' if crlf else '\n'
        with open(rp, 'w', newline='') as fh:
            fh.write(end.join('\t'.join(r) for r in [head] + rows) + end)
        with open(ip, 'w', newline='') as fh:
            fh.write(''.join('\t'.join(r) + '\n' for r in idrows))
        return rp, ip

    def go(sheet_rows, head, rows, idrows, out=None, crlf=False):
        rp, ip = files(head, rows, idrows, crlf)
        out = os.path.join(d, 'out%d.txt' % count[0]) if out is None else out
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = real(FakeSheet(sheet_rows), rp, ip, out)
        text = buf.getvalue()
        outputs.append(text)
        if os.path.exists(out):
            outputs.append(open(out).read())
        return rc, text, out

    head, rows = made_ref()
    ids = [['ucd', 'madeup%02d' % k, 'hid%02dzz' % k] for k in range(ROWS)] + [['psga', 'madeup00', 'hidpsga']]
    rc, text, out = go(made_sheet(), head, rows, ids)
    ck('real: 25 made-up rows, each 0.4 over the makers: status 0 and AGREES', rc == 0 and text.strip().endswith('outcome by the rule of the note: AGREES'))
    ck('real: the out file is the printed text', open(out).read() == text)
    ck('real: the first line counts the rows and the kept UCD recordings', text.startswith('rows of the subject table: 25; recordings of the reference table (UCD, kept): 25\n'))
    ck('real: variant a of the made-up rows', 'variant a (events in sleep, an hour of sleep (the primary reference)): n 25; study minus makers: median 0.40, least 0.40, most 0.40' in text
       and 'within 0.5: 25; within 1.0: 25; over 5.0: 0; rank correlation 1.000; band differs: 0' in text)
    # variant b: 8k/8 = k, exactly the makers figure: 25 within; variant c: 8k/5 = 1.6k: within 1.0 for k = 0 and 1 only
    ck('real: nearer of b and c on the made-up rows', 'nearer of the variants b and c, by the count within 1.0: b (b 25, c 2)' in text)
    ck('real: the sex cells', "sex cells of the joined rows: 'F' 5, 'M' 20" in text)
    before = open(out).read()
    rc2, text2, _ = go(made_sheet(), head, rows, ids, out=out)
    ck('real: a second run on the same out file stops with status 2 and leaves the file', rc2 == 2 and text2.startswith('stop: the out file is there') and open(out).read() == before)
    head_s, rows_s = made_ref(shift=lambda k: 1.2 if k < 2 else 1.0)
    ck('rule: 23 of 25 within 1.0 agrees (23 are at exactly 1.0)', go(made_sheet(), head_s, rows_s, ids)[1].strip().endswith('AGREES')
       and 'within 1.0: 23' in outputs[-1])
    head_s, rows_s = made_ref(shift=lambda k: 1.2 if k < 3 else 1.0)
    ck('rule: 22 of 25 within 1.0 does not agree', go(made_sheet(), head_s, rows_s, ids)[1].strip().endswith('DOES NOT AGREE'))
    head_s, rows_s = made_ref()
    rows_s[4][8] = ''
    ck('rule: a recording with no primary reference does not agree', go(made_sheet(), head_s, rows_s, ids)[1].strip().endswith('DOES NOT AGREE'))
    ids_s = [list(r) for r in ids]
    ids_s[7][1] = 'elsewhere'
    got = go(made_sheet(), head, rows, ids_s)
    ck('rule: one row with no recording does not agree', got[0] == 0 and got[1].strip().endswith('DOES NOT AGREE') and 'rows of the subject table with no recording: 1' in got[1])

    def stopped(got, words):
        return got[0] == 2 and got[1].startswith('stop: ' + words) and not os.path.exists(got[2])

    ck('stop: a reference table with carriage returns', stopped(go(made_sheet(), head, rows, ids, crlf=True), 'a carriage return'))
    ck('stop: a short line in the reference table', stopped(go(made_sheet(), head, rows[:3] + [rows[3][:-1]] + rows[4:], ids), 'a line of'))
    ck('stop: a reference table without a needed column', stopped(go(made_sheet(), ['x' if c == 'n_all' else c for c in head], rows, ids), 'a column is not there once'))
    ck('stop: 24 kept UCD recordings', stopped(go(made_sheet(), head, rows[1:], ids), 'the reference table does not have 25'))
    ck('stop: an id map line with two cells', stopped(go(made_sheet(), head, rows, ids[:5] + [ids[5][:2]] + ids[6:]), 'a line of'))
    ck('stop: a cell of the reference table that is not a number', stopped(go(made_sheet(), head, [rows[0][:5] + ['five'] + rows[0][6:]] + rows[1:], ids), 'a cell of the reference table is not a number'))
    ck('stop: 26 data rows in the sheet', stopped(go(made_sheet(26), head, rows, ids), 'the sheet does not have 25 data rows'))
    ck('stop: an empty row after the 25', stopped(go(made_sheet() + [[None] * 14], head, rows, ids), 'the sheet does not have 25 data rows'))
    ck('stop: 24 data rows in the sheet', stopped(go(made_sheet(24), head, rows, ids), 'the sheet does not have 25 data rows'))
    ck('stop: a needed column twice in the reference table',
       stopped(go(made_sheet(), head + ['n_all'], [r + ['1'] for r in rows], ids), 'a column is not there once'))
    for key in NUMBER_CELLS:
        sheet = made_sheet()
        sheet[3][SHEET_HEAD.index(HEAD[key])] = '41'
        ck('stop: a text cell in the column %s' % HEAD[key], stopped(go(sheet, head, rows, ids), 'a cell of %r is not a number (line 4)' % HEAD[key]))
        sheet = made_sheet()
        sheet[25][SHEET_HEAD.index(HEAD[key])] = None
        ck('stop: an empty cell in the last row of the column %s' % HEAD[key], stopped(go(sheet, head, rows, ids), 'a cell of %r is not a number (line 26)' % HEAD[key]))
    for key in TEXT_CELLS:
        sheet = made_sheet()
        sheet[3][SHEET_HEAD.index(HEAD[key])] = 7.0
        ck('stop: a number cell in the column %s' % HEAD[key], stopped(go(sheet, head, rows, ids), 'a cell of %r is not text (line 4)' % HEAD[key]))
    sheet = made_sheet()
    sheet[0][6] = 'AHI'
    ck('stop: a header that is not the stated one', stopped(go(sheet, head, rows, ids), 'the header row is not the stated one'))
    sheet = made_sheet()
    sheet[0][12] = 'Age'
    ck('stop: a header in the place of the empty header', stopped(go(sheet, head, rows, ids), 'the header row is not the stated one'))
    sheet = made_sheet()
    sheet[0][3] = 'Weight'
    ck('stop: a header of a column that is not used is not the stated one', stopped(go(sheet, head, rows, ids), 'the header row is not the stated one'))
    sheet = [r + [1.0] for r in made_sheet()]
    sheet[0][14] = 'One more'
    ck('stop: a column after the 14', stopped(go(sheet, head, rows, ids), 'the header row is not the stated one'))
    sheet = [r[:13] for r in made_sheet()]
    ck('stop: 13 columns', stopped(go(sheet, head, rows, ids), 'the header row is not the stated one'))
    sheet = made_sheet()
    sheet[0][1] = ' Study Number '
    ck('a header cell with space characters at its ends is the stated one', go(sheet, head, rows, ids)[0] == 0)
    ck('stop: an empty sheet', stopped(go([], head, rows, ids), 'the header row is not the stated one'))
    # the command: the out file is not an argument
    ck('the out file is in the folder of the subject table', out_path(os.path.join(d, 'sub', 'table.xls')) == os.path.join(d, 'sub', OUT_NAME))
    os.mkdir(os.path.join(d, 'sub'))
    rp, ip = files(head, rows, ids)
    opened = []

    def cmd(args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = main(['ucd_check.py'] + args, open_sheet=lambda p: (opened.append(p), FakeSheet(made_sheet()))[1])
        return rc, buf.getvalue()

    table = os.path.join(d, 'sub', 'table.xls')
    rc, text = cmd(['real', table, rp, ip])
    outputs.append(text)
    fixed = os.path.join(d, 'sub', OUT_NAME)
    ck('command: a run writes the out file beside the subject table', rc == 0 and text.strip().endswith('AGREES') and os.path.exists(fixed)
       and open(fixed).read() == text and opened == [table])
    rc, text = cmd(['real', table, rp, ip])
    ck('command: a second run on the same table stops before the table is opened', rc == 2 and text.startswith('stop: the out file is there') and opened == [table])
    rc, text = cmd(['real', table, rp, ip, os.path.join(d, 'elsewhere.txt')])
    ck('command: an out path as an argument is not taken', rc == 2 and opened == [table] and not os.path.exists(os.path.join(d, 'elsewhere.txt')))
    everything = '\n'.join(outputs).lower()
    ck('no output and no out file holds a made-up name, study number or key',
       len(outputs) > 20 and not any(w in everything for w in ('madeup', 'hid', 'name0', 'name1', 'name2', 'other', 'elsewhere')) and "'h0'" not in everything)
    shutil.rmtree(d)
    print('ucd_check selftest: %d not passed' % len(bad))
    return 1 if bad else 0


def out_path(subject_path):
    return os.path.join(os.path.dirname(os.path.abspath(subject_path)), OUT_NAME)


def open_xls(path):
    import xlrd
    return xlrd.open_workbook(path).sheet_by_index(0)


def main(argv, open_sheet=open_xls):
    if len(argv) == 2 and argv[1] == 'selftest':
        return selftest()
    if len(argv) != 5 or argv[1] != 'real':
        print(__doc__)
        return 2
    out = out_path(argv[2])
    if os.path.exists(out):
        print('stop: the out file is there (the check runs once)')
        return 2
    return real(open_sheet(argv[2]), argv[3], argv[4], out)


if __name__ == '__main__':
    sys.exit(main(sys.argv))
