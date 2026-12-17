# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# r2_kat.py -- known-answer checks for the repairs after the loader review (task 834), on synthetic files written here.
# Every expected figure is worked by hand in the comments. Usage: python3 -I -B r2_kat.py <loader dir>
# On the first loader (before the repair) the checks marked NEW must fail: that shows that they can fail.
import os, sys, shutil, tempfile
sys.path.insert(0, sys.argv[1])
import ahiref

N = [0]; BAD = []


def ck(cond, name):
    N[0] += 1
    if not cond:
        BAD.append(name); print('FAIL', name)


def stops(fn, text, name):
    try:
        fn()
    except ahiref.Stop as e:
        ck(text in str(e), name + ' (text: ' + str(e)[:50] + ')'); return
    except Exception as e:
        ck(False, name + ' (other error ' + type(e).__name__ + ')'); return
    ck(False, name + ' (no stop)')


T = tempfile.mkdtemp(prefix='r2kat-')
try:
    # ---- the overlap guard of the index (review: no test took it away) ----------------------------------------------------
    stops(lambda: ahiref.index([5.0], [(0.0, 30.0, 'S'), (20.0, 50.0, 'S')], 50.0), 'overlap', 'overlapping stage intervals stop')
    r = ahiref.index([5.0, 35.0], [(0.0, 30.0, 'S'), (30.0, 60.0, 'W')], 60.0)
    ck(r['n_sleep'] == 1 and abs(r['sleep_h'] - 30 / 3600.0) < 1e-12, 'intervals that touch do not stop')

    # ---- UCD: stage file longer than the recording --------------------------------------------------------------------------
    def ucd_files(tag, nrec, codes, events):
        h = bytearray(b' ' * 256)
        h[176:184] = b'23.00.00'; h[236:244] = str(nrec).encode().ljust(8); h[244:252] = b'1'.ljust(8)
        open('%s/%s.rec' % (T, tag), 'wb').write(bytes(h))
        open('%s/%s_stage.txt' % (T, tag), 'w').write('\n'.join(codes) + '\n')
        open('%s/%s_respevt.txt' % (T, tag), 'w').write('Time Type\nline two\nline three\n' + ''.join('%s %s 10\n' % e for e in events))
        return ['%s/%s%s' % (T, tag, s) for s in ('.rec', '_stage.txt', '_respevt.txt')]

    # Recording of 3570 s, 120 epochs of stage 2 (3600 s of stage time, 30 s more than the recording; the limit of the
    # stamped rule is 60 s, so the run goes on). Sleep time is the recording, 3570 s = 0.991667 h, NOT 1 h.
    # One event at 23:10:00 (600 s). Index 1 / 0.991667.
    a = ucd_files('a', 3570, ['2'] * 120, [('23:10:00', 'HYP-O')])
    r = ahiref.ucd(*a)
    ck(r['n_sleep'] == 1 and abs(r['sleep_h'] - 3570 / 3600.0) < 1e-9, 'NEW ucd: sleep time is cut at the end of the recording (got %.6f h)' % r['sleep_h'])
    ck(abs(r['scored_h'] - 3570 / 3600.0) < 1e-9 and abs(r['rec_h'] - 3570 / 3600.0) < 1e-9, 'NEW ucd: scored time is cut too')
    # Recording of 3545 s, 120 epochs: 55 s more. Epoch 119 starts at 3540 (5 s kept), so sleep 3545 s.
    r = ahiref.ucd(*ucd_files('b', 3545, ['2'] * 120, [('23:10:00', 'HYP-O')]))
    ck(abs(r['sleep_h'] - 3545 / 3600.0) < 1e-9, 'NEW ucd: an epoch that holds the end is cut to the end')
    # Recording of 3600 s, 119 epochs (stage time shorter): nothing is cut; sleep 3570 s.
    r = ahiref.ucd(*ucd_files('c', 3600, ['2'] * 119, [('23:10:00', 'HYP-O')]))
    ck(abs(r['sleep_h'] - 3570 / 3600.0) < 1e-9 and r['n_sleep'] == 1, 'ucd: a shorter stage file is as before')
    # Recording of 3600 s, 120 epochs, half wake: sleep 1800 s; the event at 23:40:00 (2400 s) is in wake.
    r = ahiref.ucd(*ucd_files('d', 3600, ['2'] * 60 + ['0'] * 60, [('23:10:00', 'APNEA-O'), ('23:40:00', 'APNEA-C')]))
    ck(r['n_all'] == 2 and r['n_sleep'] == 1 and abs(r['sleep_h'] - 0.5) < 1e-12, 'ucd: exact length is as before')
    stops(lambda: ahiref.ucd(*ucd_files('e', 3500, ['2'] * 120, [])), 'stage count', 'ucd: 100 s more than the recording still stops')

    # ---- PSG-Audio: stage changes and events against the session end ----------------------------------------------------------
    def rml(tag, durn, stages, events):
        x = ('<P><Acquisition><Sessions><Session><Duration>%s</Duration></Session></Sessions></Acquisition><ScoringData><StagingData>'
             '<UserStaging><NeuroAdultAASMStaging>%s</NeuroAdultAASMStaging></UserStaging></StagingData><Events>%s</Events></ScoringData></P>'
             % (durn, ''.join('<Stage Start="%s" Type="%s"/>' % s for s in stages),
                ''.join('<Event Family="%s" Type="%s" Start="%s" Duration="10"/>' % e for e in events)))
        p = '%s/%s.rml' % (T, tag)
        open(p, 'w').write(x)
        return p

    # Session of 3600 s: wake 0..600, N2 600..3000, wake to the end. Sleep 2400 s. Events at 700 (sleep), 3100 (wake);
    # a cardiac-family row and a RERA are not counted. Index 1 / (2400 / 3600) = 1.5.
    ok = rml('ok', 3600, [(0, 'Wake'), (600, 'NonREM2'), (3000, 'Wake')],
             [('Respiratory', 'Hypopnea', 700), ('Respiratory', 'ObstructiveApnea', 3100), ('Cardiac', 'Tachycardia', 800), ('Respiratory', 'RERA', 900)])
    r = ahiref.psga(ok)
    ck(r['n_all'] == 2 and r['n_sleep'] == 1 and abs(r['sleep_h'] - 2400 / 3600.0) < 1e-12, 'psga: standard case')
    stops(lambda: ahiref.psga(rml('s1', 3600, [(0, 'Wake'), (600, 'NonREM2'), (4000, 'Wake')], [('Respiratory', 'Hypopnea', 700)])),
          'stage change outside the session', 'NEW psga: a stage change after the session end stops')
    stops(lambda: ahiref.psga(rml('s2', 3600, [(0, 'Wake'), (600, 'NonREM2'), (3600, 'Wake')], [('Respiratory', 'Hypopnea', 700)])),
          'stage change outside the session', 'NEW psga: a stage change at the session end stops')
    stops(lambda: ahiref.psga(rml('s3', 3600, [(-30, 'Wake'), (600, 'NonREM2')], [('Respiratory', 'Hypopnea', 700)])),
          'stage change outside the session', 'NEW psga: a stage change before the session start stops')
    stops(lambda: ahiref.psga(rml('e1', 3600, [(0, 'Wake'), (600, 'NonREM2')], [('Respiratory', 'Hypopnea', 3600)])),
          'event outside the session', 'NEW psga: a counted event at the session end stops')
    stops(lambda: ahiref.psga(rml('e2', 3600, [(0, 'Wake'), (600, 'NonREM2')], [('Respiratory', 'Hypopnea', -1)])),
          'event outside the session', 'NEW psga: a counted event before the session start stops')
    r = ahiref.psga(rml('e3', 3600, [(0, 'Wake'), (600, 'NonREM2')], [('Respiratory', 'RERA', 5000), ('Respiratory', 'Hypopnea', 3599.5)]))
    ck(r['n_all'] == 1 and r['n_sleep'] == 1 and abs(r['sleep_h'] - 3000 / 3600.0) < 1e-12, 'psga: an uncounted row outside the session is skipped; last second counts')
finally:
    shutil.rmtree(T, ignore_errors=True)
new_bad = [b for b in BAD if b.startswith('NEW')]
print('r2_kat: %d checks, %d failed (%d of them marked NEW)' % (N[0], len(BAD), len(new_bad)))
sys.exit(1 if BAD else 0)
