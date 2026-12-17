# Lapat: apnoea severity from a 1 Hz oximeter

This folder holds the code of the Lapat study: how the reference apnoea-hypopnoea index and the
1 Hz oximetry input are read from open sleep corpora, and the estimators with the program of the fit-side run. The result
text of the fit side is `pre-statements/2026-12-15-lapat-apnoea-severity-prestatement.result.md`. The result text of
the one blind read is `pre-statements/2026-12-16-lapat-blind-read-prestatement.result.md`.

The rules are a stamped text: `pre-statements/2026-12-15-apnoea-reference-rules.md`. Its note 1 gives the pooled outcome of
the reference table of the first two corpora. In the comments of the code the same text is named
`apnoea-severity-loader-rules-2026-12-15.md`.

| file | what it does |
|---|---|
| `loader/ahiref.py` | events and sleep time of one recording: both reference indices (standard library only) |
| `loader/oxiread.py` | the oximetry and pulse-rate series, one value per second (needs numpy) |
| `loader/reftable.py` | the one writer of the reference table; prints pooled counts only |
| `loader/isl.py` | the iSLEEPS loader: workbook (sleep profile, flow events) and signal file |
| `loader/reftable_isl.py` | the one writer of the iSLEEPS reference table, with its duplicate rules |
| `loader/apsaa.py` | the APSAA loader: annotation, oximetry and pulse text of a recording |
| `loader/reftable_apsaa.py` | the one writer of the APSAA reference table (test-only corpus, no sleep staging) |
| `loader/ipa.py` | the PSG-IPA loader (breathing subset): one scorer's annotation text and the oximetry channel |
| `loader/reftable_ipa.py` | the one writer of the PSG-IPA table and of the measures of the spread between scorers |
| `loader/psga_clean.py` | the sensitivity read of the PSG-Audio reference on the makers' cleaned annotation files |
| `tests/ahiref_kat.py` | known-answer test of `ahiref.py` on synthetic files |
| `tests/oxiread_kat.py` | known-answer test of `oxiread.py` on synthetic files |
| `tests/isl_kat.py` | known-answer test of `isl.py` and of `reftable_isl.py` on synthetic files |
| `tests/apsaa_ipa_kat.py` | known-answer test of the APSAA and PSG-IPA loaders and writers on synthetic files |
| `tests/psga_clean_kat.py` | known-answer test of `psga_clean.py` on synthetic files |
| `tests/r2_kat.py` | known-answer checks of the repairs of note 8 in `ahiref.py`, on synthetic files |
| `tests/small_r2_kat.py` | known-answer checks of the repairs of note 10 in `ipa.py` and `apsaa.py`, on made-up text |
| `checks/ldiag.py` | pooled counts on the data for the three faults that a code review found (note 8) |
| `checks/recheck.py` | the check that the repaired loader gives the tables that exist (note 8, A8.4 and A8.5) |
| `checks/note9_counts.py`, `checks/note9_counts2.py` | the extra pooled counts of note 9 |
| `checks/small_r2_patch.py` | the repairs of note 10 as a list of exact text changes |
| `checks/small_r2_counts.py` | the pooled counts of note 10 on PSG-IPA (staged time against the signal series) |
| `checks/ucd_check.py` | the one check of the UCD reference against the subject table of the makers (note 11); its report holds pooled figures and some figures of single recordings (the largest difference of a pair for each quantity that it compares, the lowest and the highest age), and it names no recording |
| `estimator/est.py` | the dip detector (a port of the detector of the Tepna application) and the terms of a recording. Two of its guards never act in this study: the floor of 0.01 hours under a rate (a rate needs 60 measured seconds), and the test for an empty pulse list in the gate (the series are prepared first). They come with the port; the stamped texts fix the file |
| `estimator/fit.py` | the arms, the fit, the fitted object and its reader |
| `estimator/score.py` | the measures and the bootstrap |
| `estimator/sarm.py`, `estimator/sarm.mjs` | the sleep-time terms; the wrapper that gets estimated sleep hours from the oximeter formula of Klimbat 0.4.6 |
| `estimator/run_fit.py` | the fit-side run, with its start gates (stamped text, pinned tables, one run only) |
| `estimator/refit.py` | a repeat of the final fit from tables that you made yourself: compares the coefficients with the frozen formula files; with its self-test |
| `estimator/est_eq.py`, `est_eq2.py`, `est_ref.mjs`, `est_diag.py` | the equality check of the port against the detector that it ports. It needs the source of the Tepna application at the commit that the stamped text names (`git clone https://github.com/Plantucha/Tepna tepna`, then `git -C tepna checkout 68f1f6ff6`), and the stored series of the open sets; `est_eq.py` holds the SHA-256 of the five files that it reads |
| `estimator/est_pn.mjs`, `est_pn_cmp.py`, `sarm_sum.py` | pooled side checks: the whole-night routine against the port's parts; counts of the sleep-hours run |
| `estimator/logs/equality-run.log` | the log of the last equality check (pooled counts; the folder names of the machine are masked) |
| `tests/est_kat.py`, `tests/est_mut.py` | known-answer test of `est.py`; faults put into `est.py`, each must be caught |
| `tests/fs_kat.py`, `tests/fs_mut.py` | the same pair for `fit.py` and `score.py` |
| `tests/sarm_kat.py`, `tests/sarm_mut.py` | the same pair for `sarm.py` |
| `tests/sarm_node_kat.py`, `tests/sarm_node_mut.py` | the same pair for `sarm.mjs` (needs Node.js) |
| `tests/gate_kat.py`, `tests/gate_mut.py`, `tests/gate_kat2.py`, `tests/gate_mut2.py` | the start gates of `run_fit.py` against the stamp tool of this repository; faults in the gates |
| `objects/` | the six frozen formula files of the fit-side run |
| `blind/run_blind.py` | the runner of the one blind read, with its start gates |
| `tests/blind_kat.py`, `tests/blind_mut.py` | known-answer test of the runner on made-up rows; faults put into the runner, each must be caught |

## Run

    python3 -I -B apnoea/tests/ahiref_kat.py apnoea/loader
    python3 -I -B apnoea/tests/oxiread_kat.py apnoea/loader
    python3 -I -B apnoea/tests/isl_kat.py apnoea/loader
    python3 -I -B apnoea/tests/apsaa_ipa_kat.py apnoea/loader
    python3 -I -B apnoea/tests/psga_clean_kat.py apnoea/loader
    python3 -I -B apnoea/tests/r2_kat.py apnoea/loader
    python3 -I -B apnoea/tests/small_r2_kat.py apnoea/loader

The table writer needs the corpora, which are not in this repository. Three environment variables name the folders:
`APNOEA_ROOT` (work folder; holds the key of the hashed ids and the UCD event files), `APNOEA_UCD` and `APNOEA_PSGA`.

    python3 -I -B -u apnoea/loader/reftable.py apnoea/loader <out folder> [limit per corpus]

The iSLEEPS rules are note 2 of the stamped text, and note 3 gives the pooled outcome of the iSLEEPS table. Its writer
needs `APNOEA_ROOT`, `APNOEA_ISL1` and `APNOEA_ISL2` (the folders of the first and of the second release):

    python3 -I -B -u apnoea/loader/reftable_isl.py apnoea/loader <out folder> [limit per release]

The APSAA and PSG-IPA rules are note 4 of the stamped text, and note 5 gives the pooled outcome of their tables. The
writers need `APNOEA_ROOT` and `APNOEA_APSAA` (the archive file) or `APNOEA_IPA` (the folder of the breathing subset):

    python3 -I -B -u apnoea/loader/reftable_apsaa.py apnoea/loader <out folder> [limit]
    python3 -I -B -u apnoea/loader/reftable_ipa.py apnoea/loader <out folder> [limit]

The read on the cleaned PSG-Audio annotation files is note 6 (rule) and note 7 (outcome). It needs `APNOEA_ROOT` and
`APNOEA_PSGA` (the folder that holds `APNEA_RML_clean`) and the out folder of the first table:

    python3 -I -B -u apnoea/loader/psga_clean.py apnoea/loader <folder of the first table> <out folder> [limit]

### Repeat the fit from the open sets

`estimator/run_fit.py real` is the record of the one fit-side run. It starts only on the reference tables with the
pinned checksums, and those tables hold ids that are hashed with a key that is not published, so a second person
cannot make the same bytes. `estimator/refit.py` is for that person:

1. Get the three corpora of the fit side; [`ATTRIBUTION.md`](../ATTRIBUTION.md) gives the record of each.
   `tools/corpus_digest.py <set> <folder>` tells whether your copy of a set has the bytes of the study.
2. Make a work folder with a file `.idkey` that holds random bytes of your own, and with a folder `ucddb-events`
   that holds the 25 event files of the UCD corpus (the files whose names end in `_respevt.txt`). Set the
   environment variables above.
3. Write the two tables: `loader/reftable.py` with the out folder `<work folder>/ref`, and
   `loader/reftable_isl.py` with the out folder `<work folder>/ref-isl`.
4. Run the repeat:

       python3 -I -B apnoea/estimator/refit.py repeat <work folder> apnoea/objects [<sleep-hours file>]

It fits each arm again and compares the coefficients and the counts of recordings with the frozen formula files.
It checks no stamp, writes no file and prints pooled lines only. On the work folder of the study it reads 406
recordings (iSLEEPS 96, PSG-Audio 285, UCD 25) and reports every arm equal, on 95, 285 and 25 recordings. One of the
96 iSLEEPS recordings enters no fit, so the fit has 405 recordings, the figure of the paper. Without
a sleep-hours file the sleep-time arm A2b-S is not compared. For that file, `estimator/est_eq.py gen-stored <new
folder>` (with `APNOEA_ROOT` set) writes the stored series as input files, and `estimator/sarm.mjs` writes the
sleep-hours file from a list of their paths.

Note 8 gives the repairs of the loader after an outside code review, and note 9 corrects seven statements of note 8.
`loader/ahiref.py`, `loader/reftable_isl.py` and `tests/isl_kat.py` are the repaired files. The reference tables did not
change. The hashes in the notes are of the files as they ran. For `loader/reftable_isl.py` and `tests/isl_kat.py` that is
the file as it is here. For `loader/ahiref.py` and `tests/r2_kat.py` it is the file without its first two lines. The
programs in `checks/` ran with the folder names of the machine written in them; the files here read `APNOEA_ROOT`,
`APNOEA_UCD`, `APNOEA_PSGA`, `APNOEA_ISL1` and `APNOEA_ISL2` in their place, and `ldiag.py` finds the loader beside it.
They need the corpora and the table folders of the work folder (`ref`, `ref-isl`, `ref-isl-r2`), and they print pooled
counts only.

Note 10 gives the repairs of the two small readers after the same review. `loader/ipa.py` and `loader/apsaa.py` are
the repaired files; the readers of the first run are not in this repository. The tables of the two sets did
not change. The hashes in note 10 are of the files as they ran: for the two readers that is the file as it is here;
for `tests/small_r2_kat.py`, `checks/small_r2_patch.py` and `checks/small_r2_counts.py` it is the file without its
first two lines.
`checks/small_r2_counts.py` needs `APNOEA_IPA` and prints pooled counts only.

## Estimators

The estimator rules are a second stamped text: `pre-statements/2026-12-15-lapat-apnoea-severity-prestatement.md`. The
tests read no recording and no reference. Run them from the root of the repository; a work folder must be new.
Four tests read the stamp tool and the four pinned files of the Klimbat oximeter stager from one root, and two
run that stager. This repository does not hold the stager: `<Klimbat>` below is a checkout of Klimbat v0.4.6, and
`<joined root>` is the folder that `python3 tools/joined_root.py . <Klimbat> <joined root>` makes:

    python3 -I -B apnoea/tests/est_kat.py apnoea/estimator/est.py
    python3 -I -B apnoea/tests/fs_kat.py apnoea/estimator/fit.py apnoea/estimator/score.py
    python3 -I -B apnoea/tests/sarm_kat.py apnoea/estimator/sarm.py apnoea/estimator/fit.py
    python3 -I -B apnoea/estimator/run_fit.py synthetic <work folder>
    python3 -I -B apnoea/tests/gate_kat.py apnoea/estimator <joined root> <work folder>
    python3 -I -B apnoea/tests/gate_kat2.py apnoea/estimator <joined root> <work folder>
    python3 -I -B -u apnoea/tests/sarm_node_kat.py apnoea/estimator/sarm.mjs <Klimbat> <work folder>
    python3 -I -B apnoea/tests/est_mut.py apnoea/estimator/est.py apnoea/tests/est_kat.py <work folder>
    python3 -I -B apnoea/tests/fs_mut.py apnoea/estimator/fit.py apnoea/estimator/score.py apnoea/tests/fs_kat.py <work folder>
    python3 -I -B apnoea/tests/sarm_mut.py apnoea/estimator/sarm.py apnoea/estimator/fit.py apnoea/tests/sarm_kat.py <work folder>
    python3 -I -B -u apnoea/tests/gate_mut.py apnoea/estimator <joined root> apnoea/tests/gate_kat.py <work folder>
    python3 -I -B -u apnoea/tests/gate_mut2.py apnoea/estimator <joined root> apnoea/tests/gate_kat2.py <work folder>
    python3 -I -B -u apnoea/tests/sarm_node_mut.py apnoea/estimator/sarm.mjs <Klimbat> apnoea/tests/sarm_node_kat.py <work folder>

The fit-side run (`run_fit.py real`) needs the reference tables and the 1 Hz series of the work folder, which are not
here. It ran once, after the stamp of the text above, and it does not start a second time on the same work folder.

The files of `estimator/` and the test files ran without their two licence lines: a hash of one of them in the stamped
text, or in the tables of the run, is the hash of the file without these two lines. `est_eq.py` ran with the folder name
of the machine in one line; here it reads `APNOEA_ROOT`. The equality check also needs the five source files of the
detector at the commit that section 0 of the stamped text names; they are not in this repository.

The table, the 1 Hz series, the key and the id map are not in this repository: they hold data of single recordings.

## Blind read

`blind/run_blind.py` is the runner of the one blind read (section 8 of the study text). It takes a table of
recordings made by the scoring session, computes the terms from the stored one-hertz series, applies the frozen
objects of `objects/` and writes the two primary tests, the recommendation and the descriptive tables. A table of
the output holds no line of one recording and no figure of a group with fewer than 10 recordings. The runner starts
only when a stamped pre-statement of the read names the hashes of the code files and of the frozen objects, and it
runs once. `tests/blind_kat.py` is its known-answer test and `tests/blind_mut.py` its fault list; both use made-up
rows only. The pre-statement of the read is
`pre-statements/2026-12-16-lapat-blind-read-prestatement.md`. The read ran once, on 16 December 2026, by a scoring
session that fitted nothing. Its result text holds the pooled tables of the run unchanged:
`pre-statements/2026-12-16-lapat-blind-read-prestatement.result.md`.

    python3 -I -B apnoea/tests/blind_kat.py apnoea/blind
    python3 -I -B apnoea/tests/blind_mut.py apnoea/blind apnoea/estimator apnoea/tests/blind_kat.py

Three limits of the runner, which the stamped texts fix as it is:

- Two self-checks of its synthetic mode cannot fail for the fault that they name. The check that the
  recommendation follows from the printed limits calls the same function as the runner. The check that the
  primary intervals are wider than 95 % ones also passes when the two levels are equal. The known-answer test
  covers both points with code of its own: it has the recommendation for five made-up cases and reads the level of
  the primary tests from the tables. The fault list holds a fault for each point (the primary tests at the 95 %
  level; a bias condition that always holds), and the known-answer test finds both.
- A group with fewer than 10 recordings gets no measure, but counts of it are printed: the head line gives the
  count of the recordings that enter, the table of the recordings left out before any estimate gives a count for
  each cohort and reason, and the columns "left out" give counts. The size of a small group can follow from
  these counts. In the read of 16 December 2026 no group had fewer than 10 recordings.
- The runner does not hold the `series` path of a table line inside the folder of the table: it reads an absolute
  path, and a path with `..`. Only the session that runs the read writes that table. Do not run the runner on a
  table that somebody else wrote.
- The limits of agreement are computed over recordings: two visits of one person enter as two recordings.

`objects/` holds the six objects of the fit-side run, as that run wrote them; the result text of the fit side lists
their hashes. The blind read uses five of them (it has no arm with a sleep-time term).
