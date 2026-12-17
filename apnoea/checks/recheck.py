# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# recheck.py -- does the repaired loader give the tables that exist? Read-only on the first tables. Pooled counts only.
# Usage: python3 -I -B -u recheck.py refs|isl|headers <repaired loader dir> [<new isl table dir>]
import os, re, sys, glob, hmac, hashlib, collections
sys.path.insert(0, sys.argv[2])
import numpy as np
import ahiref, oxiread

ROOT = os.environ['APNOEA_ROOT']
U = os.environ['APNOEA_UCD']
UE = ROOT + '/ucddb-events'
A = os.environ['APNOEA_PSGA']
KEY = open(ROOT + '/.idkey', 'rb').read()
hid = lambda corpus, rid: hmac.new(KEY, (corpus + ':' + rid).encode(), hashlib.sha256).hexdigest()[:12]
FLOOR = 2.0
part = sys.argv[1]


def table(path):
    rows = {}
    with open(path) as f:
        cols = f.readline().rstrip('\n').split('\t')
        for ln in f:
            r = dict(zip(cols, ln.rstrip('\n').split('\t')))
            rows[(r['corpus'], r['hid'])] = r
    return rows


if part == 'refs':
    # The reference part of the first table (UCD, PSG-Audio) again with the repaired reader, on the stored valid seconds.
    tab = table(ROOT + '/ref/reftable.tsv')
    F = ('n_all', 'n_sleep', 'n_valid', 'sleep_h', 'scored_h', 'rec_h', 'valid_h', 'ref_primary', 'ref_secondary')
    for corpus in ('ucd', 'psga'):
        if corpus == 'ucd':
            items = [(os.path.basename(p)[:-4], p) for p in sorted(glob.glob(U + '/ucddb*.rec'))]
        else:
            items = [(os.path.basename(p)[:-4], p) for p in sorted(glob.glob(A + '/APNEA_RML/*.rml'))]
        n = same = diff = nostore = 0; stops = collections.Counter(); fdiff = collections.Counter(); tstop = collections.Counter(); nonused = 0
        for rid, p in items:
            row = tab.get((corpus, hid(corpus, rid)))
            if row is None:
                stops['no table row'] += 1; continue
            if row['drop']:
                nonused += 1
                # a recording that the first run left out: the repaired reference reader alone, with no oximetry
                try:
                    if corpus == 'psga':
                        ahiref.psga(p)
                    tstop['first table: ' + row['drop']] += 1
                except ahiref.Stop as e:
                    tstop['first table: %s | repaired reader stops: %s' % (row['drop'], str(e).split(':')[0])] += 1
                except Exception as e:
                    tstop['first table: %s | repaired reader error: %s' % (row['drop'], type(e).__name__)] += 1
                continue
            sp = '%s/ref/sig/%s-%s.npz' % (ROOT, corpus, row['hid'])
            if not os.path.exists(sp):
                nostore += 1; continue
            valid = np.isfinite(np.load(sp)['spo2'])
            n += 1
            try:
                if corpus == 'ucd':
                    r = ahiref.ucd(p, '%s/%s_stage.txt' % (U, rid), '%s/%s_respevt.txt' % (UE, rid), valid=valid)
                else:
                    r = ahiref.psga(p, valid=valid)
            except ahiref.Stop as e:
                stops[str(e).split(':')[0]] += 1; continue
            new = dict(n_all=str(r['n_all']), n_sleep=str(r['n_sleep']), n_valid=str(r['n_valid']), sleep_h='%.4f' % r['sleep_h'], scored_h='%.4f' % r['scored_h'],
                       rec_h='%.4f' % r['rec_h'], valid_h='%.4f' % r['valid_h'], ref_primary='', ref_secondary='')
            if r['sleep_h'] >= FLOOR:
                new['ref_primary'] = '%.3f' % (r['n_sleep'] / r['sleep_h'])
            if r['rec_h'] >= FLOOR:
                new['ref_secondary'] = '%.3f' % (r['n_valid'] / r['valid_h'])
            d = [k for k in F if new[k] != row[k]]
            if d:
                diff += 1
                for k in d:
                    fdiff[k] += 1
            else:
                same += 1
        print(corpus, 'entered', len(items), '| used rows read again', n, '| every field equal', same, '| a field differs', diff, sorted(fdiff.items()),
              '| new stops on used rows', sorted(stops.items()), '| used rows with no stored series', nostore)
        print('   rows left out by the first table:', nonused, sorted(tstop.items()))

elif part == 'isl':
    new = sys.argv[3]; old = ROOT + '/ref-isl'
    sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
    print('reference table byte for byte equal:', sha(old + '/reftable.tsv') == sha(new + '/reftable.tsv'), '| rows', sum(1 for _ in open(new + '/reftable.tsv')) - 1)
    print('id map byte for byte equal:', sha(old + '/idmap.tsv') == sha(new + '/idmap.tsv'))
    so = sorted(os.listdir(old + '/sig')); sn = sorted(os.listdir(new + '/sig'))
    eq = 0
    if so == sn:
        for f in so:
            a = np.load(old + '/sig/' + f); b = np.load(new + '/sig/' + f)
            if all(a[k].dtype == b[k].dtype and np.array_equal(a[k], b[k], equal_nan=True) for k in ('spo2', 'pulse')):
                eq += 1
    print('series files: same names:', so == sn, '| count', len(sn), '| equal arrays', eq)
    m = {}
    for ln in open(old + '/idmap.tsv'):
        c, rid, h = ln.rstrip('\n').split('\t')
        if c == 'isl1':
            m[rid] = h
    go = sorted((m[l.split('\t')[0]],) + tuple(l.rstrip('\n').split('\t')[1:]) for l in open(old + '/guard-isl1.tsv'))
    gn = sorted(tuple(l.rstrip('\n').split('\t')) for l in open(new + '/guard-isl1.tsv'))
    print('guard file: equal after the names of the first file are replaced by the hashed ids:', go == gn, '| lines', len(gn))
    leak = [f for f in os.listdir(new) if f != 'idmap.tsv' and os.path.isfile(new + '/' + f) and re.search(rb'SN[0-9]', open(new + '/' + f, 'rb').read())]
    print('files of the new folder (but the id map) that hold a record name:', len(leak))

elif part == 'headers':
    # MINOR 5 and 6: channel rates, parts with no data, headers that promise more records than the file holds.
    rate = collections.Counter(); zero = 0; more = 0; nfiles = 0; bad = 0; tz = 0; nr = 0; ver = collections.Counter()
    def look(corpus, path):
        global zero, more, nfiles, bad
        nfiles += 1
        try:
            h = oxiread.header(path)
            raw = open(path, 'rb').read(256)
            ver[(corpus, 'first 8 bytes are "0" and blanks: %s' % (raw[:8].strip() == b'0'))] += 1
            want = int(raw[236:244])
        except Exception:
            bad += 1; return
        if h['nrec'] == 0:
            zero += 1
        if want > h['nrec']:
            more += 1
        for kind in ('spo2', 'pulse'):
            ks = [i for i, l in enumerate(h['lab']) if l == oxiread.LABEL[corpus][kind]]
            for k in ks:
                rate[(corpus, kind, 'samples per second %g' % (h['nsamp'][k] / h['dur']), 'unit "%s"' % h['dim'][k])] += 1
    for p in sorted(glob.glob(U + '/ucddb*.rec')):
        look('ucd', p)
    for p in sorted(glob.glob(A + '/APNEA_RML/*.rml')):
        nr += 1
        d = '%s/APNEA_EDF/%s' % (A, os.path.basename(p)[:-4])
        if os.path.isdir(d):
            for f in sorted(os.listdir(d)):
                if f.lower().endswith('.edf'):
                    look('psga', os.path.join(d, f))
        txt = open(p, errors='replace').read(200000)
        m = re.search(r'<RecordingStart>([^<]*)</RecordingStart>', txt)
        if m and not re.match(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d+)?$', m.group(1).strip()):
            tz += 1
    print('signal files read:', nfiles, '| header not readable:', bad, '| parts with no data record:', zero, '| header promises more records than the file holds:', more)
    for k in sorted(rate):
        print('  ', k, rate[k])
    for k in sorted(ver):
        print('  ', k, ver[k])
    print('scoring files:', nr, '| start stamp with text after the seconds (a zone suffix):', tz)
print('END', part)
