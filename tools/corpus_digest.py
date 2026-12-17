#!/usr/bin/env python3
# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""corpus_digest.py -- one digest for each open set of the study, over the files that the loaders read.

  python3 -I -B tools/corpus_digest.py selftest
  python3 -I -B tools/corpus_digest.py sources
  python3 -I -B tools/corpus_digest.py <set> <folder or file> [<second folder>] [--list <out file>]

The sets: ucd, psga, isl1, isl2, apsaa, ipa (`sources` prints where each comes from and the layout that is read).
A set is fetched from its makers; this tool fetches nothing. It answers one question: are the files that the
loaders read the same bytes as the ones of the study?

The digest of a set: for each file that the loaders read, one line `<SHA-256 of the file>  <key>`; the lines are
sorted; the digest is the SHA-256 of the lines, each with a line feed after it. The key is the place of the file
in the layout (see `select`), so a renamed or a moved file changes the digest too. The tool prints the count of
the files, their bytes and the digest. It prints no file name. When the digest differs it does not say which
file differs: the repository holds no list of single files. `--list` writes the lines of your copy to a file of
your own; do not publish it where the terms of a set do not allow that.

Status 0: the digest is the pinned one. 1: it differs, or the set has no pinned digest. 2: a stop (usage, a
folder that is not there, no file found, two files with one key). Standard library only.
"""
import hashlib
import os
import re
import sys

# set -> (count of files, digest). None: not pinned.
PINNED = {
    'ucd': (75, 'a0d198bd1b1ab1c6f22425bfbda72d0ea64b3203324082fce9d936bcc1753827'),
    'psga': (2017, 'bff69fc4995b9ee392a82529cb494479be457439b26a9f38fafff68489bce64b'),
    'isl1': (80, 'd45e9a44fff27a397a91b3d146890147195f196090c6765f435da16c4a97311e'),
    'isl2': (197, 'cdfbd1f39063933d1f55b990dd26cd9875800dd2cf94b15c4e5fe0f194dba62a'),
    'apsaa': (1, '69f720ced777dd1ae63da9c2004eaaf4b5671f3abb052f91dd221080a3c8bb40'),
    'ipa': (125, 'a1a240bb728e2d77f5b12074e9006e2693378de04a7205382440bddf7e3c021c'),
}

SOURCES = (
    ('ucd', 'UCD sleep apnoea database', 'doi:10.13026/C26C7D',
     'one or two folders; read: ucddb*.rec, ucddb*_stage.txt, ucddb*_respevt.txt (not in sub-folders)'),
    ('psga', 'PSG-Audio', 'doi:10.11922/sciencedb.00345',
     'the folder that holds APNEA_RML, APNEA_RML_clean and APNEA_EDF; read: APNEA_RML/*.rml, APNEA_RML_clean/*.rml, '
     'and APNEA_EDF/<name>/*.edf for each <name>.rml of APNEA_RML'),
    ('isl1', 'iSLEEPS, first release', 'doi:10.5281/zenodo.14873844',
     'the unpacked folder; read: every SN<digits>.xlsx and SN<digits>.edf at any depth'),
    ('isl2', 'iSLEEPS, second release', 'doi:10.6084/m9.figshare.29253068.v2',
     'the unpacked folder; read: every SN<digits>.xlsx and SN<digits>.edf at any depth'),
    ('apsaa', 'APSAA', 'doi:10.5281/zenodo.14096541', 'the archive file itself, not unpacked'),
    ('ipa', 'PSG-IPA, breathing subset', 'doi:10.13026/esx0-nw71',
     'the folder of the breathing subset; read: PSG/SN<digits>_Respiration.edf and '
     'Annotations/<manual or semiauto>/SN<digits>_Respiration_<the same word>_scorer<digits>.txt'),
)


class Stop(Exception):
    pass


def _files(folder):
    if not os.path.isdir(folder):
        raise Stop('not a folder: %s' % folder)
    return sorted(f for f in os.listdir(folder) if os.path.isfile(os.path.join(folder, f)))


def select(name, paths):
    """The files of set `name` that the loaders read: a list of (key, path)."""
    out = []
    if name == 'ucd':
        if len(paths) not in (1, 2):
            raise Stop('ucd takes one or two folders')
        for d in paths:
            for f in _files(d):
                if re.match(r'^ucddb.*\.rec$', f) or re.match(r'^ucddb.*_(stage|respevt)\.txt$', f):
                    out.append((f, os.path.join(d, f)))
    elif name == 'psga':
        if len(paths) != 1:
            raise Stop('psga takes one folder')
        root = paths[0]
        rml = os.path.join(root, 'APNEA_RML')
        for f in _files(rml):
            if f.endswith('.rml'):
                out.append(('APNEA_RML/' + f, os.path.join(rml, f)))
                d = os.path.join(root, 'APNEA_EDF', f[:-4])
                if os.path.isdir(d):
                    for g in _files(d):
                        if g.lower().endswith('.edf'):
                            out.append(('APNEA_EDF/%s/%s' % (f[:-4], g), os.path.join(d, g)))
        clean = os.path.join(root, 'APNEA_RML_clean')
        for f in _files(clean):
            if f.endswith('.rml'):
                out.append(('APNEA_RML_clean/' + f, os.path.join(clean, f)))
    elif name in ('isl1', 'isl2'):
        if len(paths) != 1:
            raise Stop('%s takes one folder' % name)
        if not os.path.isdir(paths[0]):
            raise Stop('not a folder: %s' % paths[0])
        for d, _, fs in os.walk(paths[0]):
            for f in fs:
                if re.match(r'^SN[0-9]+\.(xlsx|edf)$', f):
                    out.append((f, os.path.join(d, f)))
    elif name == 'apsaa':
        if len(paths) != 1 or not os.path.isfile(paths[0]):
            raise Stop('apsaa takes the archive file')
        out.append(('archive', paths[0]))
    elif name == 'ipa':
        if len(paths) != 1:
            raise Stop('ipa takes one folder')
        root = paths[0]
        for f in _files(os.path.join(root, 'PSG')):
            if re.match(r'^SN[0-9]+_Respiration\.edf$', f):
                out.append(('PSG/' + f, os.path.join(root, 'PSG', f)))
        for kind in ('manual', 'semiauto'):
            d = os.path.join(root, 'Annotations', kind)
            for f in _files(d):
                if re.match(r'^SN[0-9]+_Respiration_%s_scorer[0-9]+\.txt$' % kind, f):
                    out.append(('Annotations/%s/%s' % (kind, f), os.path.join(d, f)))
    else:
        raise Stop('no set of the name %r' % name)
    if not out:
        raise Stop('no file of the set %s is in the given place' % name)
    keys = [k for k, _ in out]
    if len(set(keys)) != len(keys):
        raise Stop('two files have one key in the set %s' % name)
    return sorted(out)


def file_sha(path):
    h = hashlib.sha256()
    n = 0
    with open(path, 'rb') as f:
        while True:
            b = f.read(1 << 22)
            if not b:
                break
            h.update(b)
            n += len(b)
    return h.hexdigest(), n


def digest(pairs, progress=None):
    """pairs: (key, path). Returns (count, bytes, digest, lines)."""
    lines = []
    total = 0
    for i, (key, path) in enumerate(pairs):
        sha, n = file_sha(path)
        total += n
        lines.append('%s  %s' % (sha, key))
        if progress is not None:
            progress(i + 1, len(pairs), total)
    lines.sort()
    h = hashlib.sha256()
    for ln in lines:
        h.update((ln + '\n').encode('utf-8'))
    return len(lines), total, h.hexdigest(), lines


def verdict(name, count, dig, pinned=None):
    """(status, words) of a digest against the pinned one."""
    pin = (PINNED if pinned is None else pinned).get(name)
    if pin is None:
        return 1, 'the set %s has no pinned digest' % name
    if (count, dig) == tuple(pin):
        return 0, 'the same as the pinned digest of the study'
    return 1, 'DIFFERS from the pinned digest of the study (pinned: %d files, %s)' % (pin[0], pin[1])


def run(argv, out=print, pinned=None, progress=None):
    args = list(argv)
    listing = None
    if '--list' in args:
        i = args.index('--list')
        if i + 1 >= len(args):
            raise Stop('--list needs a file name')
        listing = args[i + 1]
        del args[i:i + 2]
        if os.path.exists(listing):
            raise Stop('the list file exists: %s' % listing)
    if len(args) < 2:
        raise Stop('usage: corpus_digest.py <set> <folder or file> [<second folder>] [--list <out file>]')
    name, paths = args[0], args[1:]
    pairs = select(name, paths)
    count, total, dig, lines = digest(pairs, progress)
    if listing is not None:
        with open(listing, 'w', encoding='utf-8') as f:
            f.write(''.join(ln + '\n' for ln in lines))
    out('set %s: %d files, %d bytes' % (name, count, total))
    out('digest %s' % dig)
    status, words = verdict(name, count, dig, pinned)
    out(words)
    return status


def selftest():
    import shutil
    import tempfile
    fails = []
    checks = [0]

    def ck(label, cond):
        checks[0] += 1
        if not cond:
            fails.append(label)

    def put(root, rel, data):
        p = os.path.join(root, *rel.replace('#', '9').split('/'))    # the digit is put in here
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'wb') as f:
            f.write(data)
        return p

    def own(keys_and_bytes):
        """The digest by code of its own: no function of the tool."""
        rows = sorted('%s  %s' % (hashlib.sha256(b).hexdigest(), k) for k, b in ((k.replace('#', '9'), b) for k, b in keys_and_bytes))
        return hashlib.sha256(('\n'.join(rows) + '\n').encode()).hexdigest()

    def go(args, pinned=None):
        said = []
        try:
            return run(args, out=said.append, pinned=pinned), said
        except Stop as e:
            return 2, ['stop: %s' % e]

    t = tempfile.mkdtemp(prefix='corpus-digest-')
    try:
        # ucd: two folders, files that are not read, one key twice
        a, b = os.path.join(t, 'u1'), os.path.join(t, 'u2')
        put(a, 'ucddb-made-up-a.rec', b'rec 900')
        put(a, 'ucddb-made-up-a_stage.txt', b'stage 900')
        put(a, 'ucddb-made-up-a_lifecard.edf', b'not read')
        put(a, 'SubjectDetails.xls', b'not read')
        put(a, 'deeper/ucddb-made-up-b.rec', b'not read: a sub-folder')
        put(b, 'ucddb-made-up-a_respevt.txt', b'events 900')
        want = own([('ucddb-made-up-a.rec', b'rec 900'), ('ucddb-made-up-a_stage.txt', b'stage 900'), ('ucddb-made-up-a_respevt.txt', b'events 900')])
        rc, said = go(['ucd', a, b], pinned={'ucd': None})
        ck('ucd: three files are read of the six, and the digest is the one of own code', said[:2] == ['set ucd: 3 files, 26 bytes', 'digest ' + want])
        ck('ucd: with no pinned digest the status is 1', rc == 1 and said[2] == 'the set ucd has no pinned digest')
        ck('ucd: the order of the two folders does not change the digest', go(['ucd', b, a])[1][1] == 'digest ' + want)
        rc, said = go(['ucd', a, b], pinned={'ucd': (3, want)})
        ck('pinned: the same digest gives status 0', rc == 0 and said[2] == 'the same as the pinned digest of the study')
        rc, said = go(['ucd', a, b], pinned={'ucd': (4, want)})
        ck('pinned: another count gives status 1', rc == 1 and said[2].startswith('DIFFERS'))
        put(b, 'ucddb-made-up-a_respevt.txt', b'events 901')
        rc, said = go(['ucd', a, b], pinned={'ucd': (3, want)})
        ck('pinned: one changed byte gives status 1 and DIFFERS', rc == 1 and said[2].startswith('DIFFERS') and said[1] != 'digest ' + want)
        put(b, 'ucddb-made-up-a_respevt.txt', b'events 900')
        os.rename(os.path.join(a, 'ucddb-made-up-a_stage.txt'), os.path.join(a, 'ucddb-made-up-c_stage.txt'))
        ck('a renamed file changes the digest', go(['ucd', a, b])[1][1] != 'digest ' + want and go(['ucd', a, b])[1][0] == 'set ucd: 3 files, 26 bytes')
        os.rename(os.path.join(a, 'ucddb-made-up-c_stage.txt'), os.path.join(a, 'ucddb-made-up-a_stage.txt'))
        os.remove(os.path.join(b, 'ucddb-made-up-a_respevt.txt'))
        rc, said = go(['ucd', a, b])
        ck('a missing file changes the count and the digest', said[0] == 'set ucd: 2 files, 16 bytes' and said[1] != 'digest ' + want)
        put(b, 'ucddb-made-up-a.rec', b'rec 900')
        ck('one key in two folders is a stop', go(['ucd', a, b]) == (2, ['stop: two files have one key in the set ucd']))
        ck('three folders are a stop', go(['ucd', a, b, a])[0] == 2)
        ck('a folder that is not there is a stop', go(['ucd', os.path.join(t, 'none')])[0] == 2)
        os.mkdir(os.path.join(t, 'empty'))
        ck('a folder with no file of the set is a stop', go(['ucd', os.path.join(t, 'empty')]) == (2, ['stop: no file of the set ucd is in the given place']))

        # psga
        p = os.path.join(t, 'p')
        put(p, 'APNEA_RML/made-up-1.rml', b'<rml 1/>')
        put(p, 'APNEA_RML/notes.txt', b'not read')
        put(p, 'APNEA_RML_clean/made-up-1.rml', b'<rml 1 clean/>')
        put(p, 'APNEA_EDF/made-up-1/made-up-1[001].edf', b'edf 1')
        put(p, 'APNEA_EDF/made-up-1/made-up-1[002].EDF', b'edf 2')
        put(p, 'APNEA_EDF/made-up-1/readme.txt', b'not read')
        put(p, 'APNEA_EDF/made-up-2/made-up-2[001].edf', b'not read: no rml of this name')
        want = own([('APNEA_RML/made-up-1.rml', b'<rml 1/>'), ('APNEA_RML_clean/made-up-1.rml', b'<rml 1 clean/>'),
                    ('APNEA_EDF/made-up-1/made-up-1[001].edf', b'edf 1'), ('APNEA_EDF/made-up-1/made-up-1[002].EDF', b'edf 2')])
        rc, said = go(['psga', p])
        ck('psga: four files are read of the seven, and the digest is the one of own code', said[:2] == ['set psga: 4 files, 32 bytes', 'digest ' + want])
        shutil.move(os.path.join(p, 'APNEA_RML_clean', 'made-up-1.rml'), os.path.join(p, 'APNEA_RML', 'made-up-3.rml'))
        ck('psga: a file moved to another folder changes the digest', go(['psga', p])[1][1] != 'digest ' + want)
        ck('psga: with no folder APNEA_RML it is a stop', go(['psga', t])[0] == 2)

        # the two releases of iSLEEPS
        s = os.path.join(t, 's')
        put(s, 'part1/SN#00.xlsx', b'book 900')
        put(s, 'part1/SN#00.edf', b'signal 900')
        put(s, 'part2/deep/SN#01.edf', b'signal 901')
        put(s, 'part2/SN#01_report.pdf', b'not read')
        put(s, 'part2/sn#02.edf', b'not read: small letters')
        want = own([('SN#00.xlsx', b'book 900'), ('SN#00.edf', b'signal 900'), ('SN#01.edf', b'signal 901')])
        for name in ('isl1', 'isl2'):
            ck('%s: three files are read of the five at any depth, and the digest is the one of own code' % name,
               go([name, s])[1][:2] == ['set %s: 3 files, 28 bytes' % name, 'digest ' + want])
        put(s, 'part3/SN#00.edf', b'signal 900')
        ck('isl1: one name in two folders is a stop', go(['isl1', s]) == (2, ['stop: two files have one key in the set isl1']))

        # apsaa: the archive file
        z = put(t, 'z/any-name.zip', b'archive bytes')
        want = own([('archive', b'archive bytes')])
        ck('apsaa: the digest is over the file itself, and its name does not enter', go(['apsaa', z])[1][:2] == ['set apsaa: 1 files, 13 bytes', 'digest ' + want])
        ck('apsaa: a folder is a stop', go(['apsaa', t])[0] == 2)

        # ipa
        i = os.path.join(t, 'i')
        put(i, 'PSG/SN#00_Respiration.edf', b'edf')
        put(i, 'PSG/SN#00_Arousal.edf', b'not read')
        put(i, 'Annotations/manual/SN#00_Respiration_manual_scorer1.txt', b'm1')
        put(i, 'Annotations/manual/SN#00_Respiration_semiauto_scorer1.txt', b'not read: the other word')
        put(i, 'Annotations/semiauto/SN#00_Respiration_semiauto_scorer12.txt', b's12')
        want = own([('PSG/SN#00_Respiration.edf', b'edf'), ('Annotations/manual/SN#00_Respiration_manual_scorer1.txt', b'm1'),
                    ('Annotations/semiauto/SN#00_Respiration_semiauto_scorer12.txt', b's12')])
        ck('ipa: three files are read of the five, and the digest is the one of own code', go(['ipa', i])[1][:2] == ['set ipa: 3 files, 8 bytes', 'digest ' + want])

        # the list file, the names, the usage
        lf = os.path.join(t, 'list.txt')
        rc, said = go(['ipa', i, '--list', lf])
        rows = open(lf, encoding='utf-8').read().split('\n')
        ck('--list writes one line for each file, sorted, and the digest of these lines is the printed one',
           len(rows) == 4 and rows[3] == '' and rows[:3] == sorted(rows[:3])
           and said[1] == 'digest ' + hashlib.sha256('\n'.join(rows).encode()).hexdigest())
        ck('no file name is printed', not any('SN#00'.replace('#', '9') in ln or 'Respiration' in ln for ln in said))
        ck('--list does not write over a file', go(['ipa', i, '--list', lf])[0] == 2)
        ck('--list with no name is a stop', go(['ipa', i, '--list'])[0] == 2)
        ck('a name that is no set is a stop', go(['none', i])[0] == 2)
        ck('a set with no place is a stop', go(['ipa'])[0] == 2)
        ck('each set has a source line and a place in the pinned table', sorted(x[0] for x in SOURCES) == sorted(PINNED))
        ck('a pinned entry is a count and 64 hex digits, or it is not pinned',
           all(v is None or (isinstance(v[0], int) and re.match(r'^[0-9a-f]{64}$', v[1])) for v in PINNED.values()))
    finally:
        shutil.rmtree(t)
    print('corpus_digest selftest: checks %d, failed %d' % (checks[0], len(fails)))
    for f in fails:
        print('  FAILED: ' + f)
    return 1 if fails else 0


def main(argv):
    if argv[1:] == ['selftest']:
        return selftest()
    if argv[1:] == ['sources']:
        for name, title, doi, layout in SOURCES:
            pin = PINNED[name]
            print('%s: %s, %s' % (name, title, doi))
            print('    give: %s' % layout)
            print('    pinned: %s' % ('none' if pin is None else '%d files, %s' % pin))
        return 0
    try:
        def progress(i, n, total):
            if i % 50 == 0 or i == n:
                print('  %d of %d files, %d bytes' % (i, n, total), file=sys.stderr, flush=True)
        return run(argv[1:], progress=progress)
    except Stop as e:
        print('stop: %s' % e)
        return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
