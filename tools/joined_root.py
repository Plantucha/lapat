#!/usr/bin/env python3
# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""joined_root.py -- one folder that holds what two tests of the start gates read from one root.

The start gates of the runs were written when this study lived beside the Klimbat stagers. Their tests
(apnoea/tests/gate_kat.py, gate_mut.py) read from ONE root both the stamped texts with the stamp tool and the four
pinned files of the Klimbat oximeter stager. This study does not copy those four files into its repository: it cites
Klimbat v0.4.6. This tool makes a work folder with both: `pre-statements/` of this repository and the four files of a
Klimbat checkout, each checked against its pinned SHA-256 first.

Usage: python3 tools/joined_root.py <this repository> <Klimbat checkout at v0.4.6> <new folder>
Exit 0 and the last line "joined root: ready" when the folder is made; 1 with a reason otherwise."""
import hashlib, os, shutil, sys

PINNED = {
    'examples/my_night.mjs': 'b69dee5d22f1a21b3c23a0e4a7f65b648840e226f684a7d2bc6b951da8d9e507',
    'features/oximeter/stage-lab-oxyblocks.mjs': '76a218694578cfc77e24e8ad8667249baaa2e4d581aa5ca52e2d095b4ec04da2',
    'formulas/stage_ref.mjs': '411b11a7703e466f3d87fab827c571a4256eb03fa4882d5fedd59ea8d49b8323',
    'formulas/oximeter/oxy-two-pass-f4-dis-2026-11-24.json': 'c0e28fd2da9f7a04833257a5d96098d269eaf210e08fc5eaaceef7c653638aaf',
}


def main(a):
    if len(a) != 4:
        print(__doc__.split('\n\n')[-1]); return 1
    here, stager, out = a[1], a[2], a[3]
    if os.path.exists(out):
        print('stop: the folder exists: it must be new'); return 1
    pre = os.path.join(here, 'pre-statements')
    if not os.path.isfile(os.path.join(pre, 'stamp.py')):
        print('stop: no pre-statements/stamp.py in the first folder'); return 1
    for rel, want in PINNED.items():
        p = os.path.join(stager, rel)
        if not os.path.isfile(p):
            print('stop: the Klimbat checkout has no ' + rel); return 1
        if hashlib.sha256(open(p, 'rb').read()).hexdigest() != want:
            print('stop: not the pinned file of Klimbat v0.4.6: ' + rel); return 1
    os.makedirs(out)
    shutil.copytree(pre, os.path.join(out, 'pre-statements'))
    for rel in PINNED:
        os.makedirs(os.path.dirname(os.path.join(out, rel)), exist_ok=True)
        shutil.copyfile(os.path.join(stager, rel), os.path.join(out, rel))
    print('joined root: ready')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
