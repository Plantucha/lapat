# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# small_r2_patch.py -- the repairs of the two small readers (PSG-IPA, APSAA) after the first code review of the loader
# (findings 10 and 11), as exact once-only text changes.
# Usage: python3 -I -B small_r2_patch.py <folder of the first run (loader-small)> <new folder (made here)>
# The other files of the folder are copied as they are.
import os
import shutil
import sys

src_dir, dst_dir = sys.argv[1:3]
os.makedirs(dst_dir)
T = {}


def rep(name, old, new):
    t = T[name]
    if t.count(old) != 1:
        sys.exit('%s: text found %d times: %r' % (name, t.count(old), old[:70]))
    T[name] = t.replace(old, new)


for n in ('ipa.py', 'apsaa.py'):
    T[n] = open(os.path.join(src_dir, n)).read()

# ipa.py: an onset or a length that is not a finite number stops the scoring (before, a counted row with the onset
# "nan" passed the test of the staged time, because every comparison with it is false, and the event was not counted)
rep('ipa.py', "import numpy as np\nimport ahiref, oxiread\n", "import math\nimport numpy as np\nimport ahiref, oxiread\n")
rep('ipa.py', """        except ValueError:
            raise Stop('annotation row not as expected')
        nm = p[4]
""", """        except ValueError:
            raise Stop('annotation row not as expected')
        if not (math.isfinite(on) and math.isfinite(du)):
            raise Stop('annotation row not as expected')
        nm = p[4]
""")

# apsaa.py: the hour of a row is under 24; the signal file has the word Signal alone on its first line and one number
# on each later line
rep('apsaa.py', """        if not m or int(m.group(2)) > 59 or int(m.group(3)) > 59 or not NUMBER.match(p[2]):
""", """        if not m or int(m.group(1)) > 23 or int(m.group(2)) > 59 or int(m.group(3)) > 59 or not NUMBER.match(p[2]):
""")
rep('apsaa.py', """    tok = text.split()
    if not tok or tok[0] != 'Signal':
        raise Stop('signal file without its first line: ' + kind)
    try:
        x = np.array([float(v) for v in tok[1:]], dtype=np.float64)
    except ValueError:
""", """    ln = [v.strip() for v in text.splitlines() if v.strip()]
    if not ln or ln[0] != 'Signal':
        raise Stop('signal file without its first line: ' + kind)
    if any(len(v.split()) != 1 for v in ln[1:]):
        raise Stop('signal file with a line that is not a number: ' + kind)
    try:
        x = np.array([float(v) for v in ln[1:]], dtype=np.float64)
    except ValueError:
""")

for n in sorted(os.listdir(src_dir)):
    if n in T:
        with open(os.path.join(dst_dir, n), 'w') as f:
            f.write(T[n])
        print('changed', n)
    elif os.path.isfile(os.path.join(src_dir, n)):
        shutil.copyfile(os.path.join(src_dir, n), os.path.join(dst_dir, n))
        print('copied ', n)
