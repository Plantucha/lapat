# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# note9_counts2.py -- where do the record-name matches of count 5 sit? Read-only. Counts only, no name is printed.
# Usage: python3 -I -B -u note9_counts2.py
import os, re, zipfile, collections

ROOT = os.environ['APNOEA_ROOT']
for name in ('ref', 'ref-isl', 'ref-isl-r2'):
    root = '%s/%s' % (ROOT, name)
    names = sorted(set(ln.split('\t')[1].encode() for ln in open(root + '/idmap.tsv')), key=len)
    lens = collections.Counter(len(n) for n in names)
    hit = collections.Counter(); nfile = 0
    for dp, dn, fn in os.walk(root):
        for f in fn:
            path = os.path.join(dp, f)
            if path == root + '/idmap.tsv':
                continue
            nfile += 1
            if f.endswith('.npz'):
                with zipfile.ZipFile(path) as z:
                    parts = [('series: file name', f.encode()), ('series: packed bytes', open(path, 'rb').read())]
                    for m in z.namelist():
                        raw = z.read(m)
                        hl = 10 + int.from_bytes(raw[8:10], 'little')
                        parts += [('series: member name', m.encode()), ('series: array header text', raw[:hl]), ('series: array bytes', raw[hl:])]
            else:
                parts = [('other file: name', f.encode()), ('other file: bytes', open(path, 'rb').read())]
            for where, b in parts:
                ls = sorted(set(len(n) for n in names if n in b))
                if ls:
                    hit[(where, 'name lengths ' + ','.join(str(x) for x in ls))] += 1
            if not f.endswith('.npz'):
                # a text file: a name as a whole field (between tabs, quotes, commas, line ends)
                b = open(path, 'rb').read()
                tok = set(re.split(rb'[\t\n\r",:{}\[\] ]+', b))
                k = sum(1 for n in names if n in tok)
                hit[('other file: names found as a whole field', f if f in ('reftable.tsv', 'guard-isl1.tsv') else 'other')] += k
    print(name, '| names', len(names), '| name lengths', sorted(lens.items()), '| files searched', nfile)
    for k in sorted(hit):
        print('   ', k, hit[k])
print('END')
