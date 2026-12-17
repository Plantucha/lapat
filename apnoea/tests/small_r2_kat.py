# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# small_r2_kat.py -- known-answer checks of the repairs of the two small readers (ipa.py, apsaa.py), on made-up text only.
# Usage: python3 -I -B small_r2_kat.py <loader dir> [first]
# With the word "first" the same cases run against the files of the first run: the output then shows which cases those
# files let pass (the status is 0 when every case that is marked NEW is let pass by them, and no other case fails).
import sys
sys.path.insert(0, sys.argv[1])
FIRST = len(sys.argv) > 2 and sys.argv[2] == 'first'
import numpy as np
import ahiref, apsaa, ipa

N = [0]; BAD = []; PASSED_NEW = []


def ck(cond, name, new=False):
    """new: a case that only the repaired files stop."""
    N[0] += 1
    if FIRST and new:
        if not cond:
            PASSED_NEW.append(name)
        else:
            BAD.append('the first files stop this too: ' + name)
        return
    if not cond:
        BAD.append(name)


def stops(fn, part):
    try:
        fn()
    except ahiref.Stop as e:
        return part in str(e)
    except Exception:
        return False
    return False


# ---- PSG-IPA scoring text: 240 epochs (2 h), all sleep
HEAD = 'Date, Time, Recording onset, Duration, Annotation, Linked channel\n'
STAGES = ''.join('01.01.01, 22.00.00, %d, 30, Sleep stage N2, \n' % (30 * i) for i in range(240))


def ev(onset, length='12.5', name='Hypopnea'):
    return '01.01.01, 22.00.00, %s, %s, %s, Resp nasal\n' % (onset, length, name)


w = ipa.scoring(HEAD + STAGES + ev('100') + ev('200.5'))
ck(w['ev'] == [100.0, 200.5] and len(w['cls']) == 240, 'ipa: a plain text gives its two events and 240 epochs')
ck(stops(lambda: ipa.scoring(HEAD + STAGES + ev('7200')), 'outside the staged time'), 'ipa: an event at the end of the staged time stops')
ck(stops(lambda: ipa.scoring(HEAD + STAGES + ev('nan')), 'row not as expected'), 'ipa: a counted row with the onset nan stops', new=True)
ck(stops(lambda: ipa.scoring(HEAD + STAGES + ev('NaN', name='RERA')), 'row not as expected'), 'ipa: a skipped row with the onset NaN stops', new=True)
ck(stops(lambda: ipa.scoring(HEAD + STAGES + ev('100', length='nan')), 'row not as expected'), 'ipa: a counted row with the length nan stops', new=True)
ck(stops(lambda: ipa.scoring(HEAD + STAGES + ev('100', length='inf')), 'row not as expected'), 'ipa: a counted row with the length inf stops', new=True)
ck(stops(lambda: ipa.scoring(HEAD + STAGES + ev('-inf', name='Limb movement')), 'row not as expected'), 'ipa: a skipped row with the onset -inf stops', new=True)
ck(stops(lambda: ipa.scoring(HEAD + STAGES + ev('abc')), 'row not as expected'), 'ipa: an onset that is no number stops')
# the count of the index with the plain text: 2 events in 2 h of sleep
r, s = ipa.index(w, np.full(7200, 96.0))
ck(r['n_sleep'] == 2 and abs(r['sleep_h'] - 2.0) < 1e-9, 'ipa: the index parts of the plain text')

# ---- APSAA annotation text
AH = 'Event_Name,Start_Time,Duration\n'
e = apsaa.events(AH + 'Hypopnea,00:01:40,12\nSnore,23:59:59,3\nObstructive Apnea,23:59:59,10.5\n')
ck(e == [(100.0, 'Hypopnea', 12.0), (86399.0, 'Obstructive Apnea', 10.5)], 'apsaa: a plain text gives its two counted events; hour 23 is read')
ck(stops(lambda: apsaa.events(AH + 'Hypopnea,24:00:00,12\n'), 'row not as expected'), 'apsaa: a counted row with hour 24 stops', new=True)
ck(stops(lambda: apsaa.events(AH + 'Hypopnea,00:01:40,12\nSnore,99:00:00,3\n'), 'row not as expected'), 'apsaa: a skipped row with hour 99 stops', new=True)
ck(stops(lambda: apsaa.events(AH + 'Hypopnea,00:60:00,12\n'), 'row not as expected'), 'apsaa: minute 60 stops')
ck(stops(lambda: apsaa.events(AH + 'Hypopnea,0:01:40,12\n'), 'row not as expected'), 'apsaa: a one-digit hour stops')

# ---- APSAA signal text
x = apsaa.series('Signal\n95\n96\n97\n\n90\n90\n91\n', 'spo2')
ck(x.tolist() == [96.0, 90.0], 'apsaa: a plain signal text gives the median of each 3 values')
ck(stops(lambda: apsaa.series('Signal 95\n96\n97\n', 'spo2'), 'without its first line'), 'apsaa: a value on the first line stops', new=True)
ck(stops(lambda: apsaa.series('Signal\n95 96\n97\n', 'spo2'), 'not a number'), 'apsaa: two values on one line stop', new=True)
ck(stops(lambda: apsaa.series('Signal\n95\nx\n97\n', 'spo2'), 'not a number'), 'apsaa: a line that is no number stops')
ck(stops(lambda: apsaa.series('Signal\n95\nnan\n97\n', 'spo2'), 'not a number'), 'apsaa: a line that says nan stops')
ck(stops(lambda: apsaa.series('95\n96\n97\n', 'spo2'), 'without its first line'), 'apsaa: a text without the first line stops')

if FIRST:
    print('small_r2_kat on the files of the first run: %d cases; let pass by those files (the faults of the review): %d' % (N[0], len(PASSED_NEW)))
    for b in PASSED_NEW:
        print('  let pass:', b)
else:
    print('small_r2_kat: %d checks pass, %d fail' % (N[0] - len(BAD), len(BAD)))
for b in BAD:
    print('  FAILED:', b)
sys.exit(1 if BAD or (FIRST and len(PASSED_NEW) != 9) else 0)
