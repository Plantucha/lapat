# Lapat: pre-statement of the blind read. Apnoea severity from one-hertz oximetry

Written 16 December 2026, after the reviews of section 12 and before any estimator of the study was scored on a
blind set.
Author: Michal Planicka.

This text fixes what section 8 of the stamped study text (`2026-12-15-lapat-apnoea-severity-prestatement.md`) leaves
to it. Where this text and the study text differ, that is a fault of this text: the study text holds. There is one
stated exception: no blind open set enters (section 2). The read runs once, after this text is stamped.

## 0. What was read before this text

- The author (the session that wrote the code and this text) has read the fit-side result of the study on the open
  sets, which is stamped. The author has read no index of a restricted cohort for this study and no estimate of this
  study on a blind set.
- Two earlier reads of the project set an oximetry dip count beside a scored index. Both read SHHS only, and their
  pooled figures are public and known to the author and to the scoring session:
  1. a read of the 4 % dip rate of the shipped detector on SHHS visit 1, against an index of all scored events with
     no desaturation rule and no arousal rule (September 2026);
  2. the Tepna refit on SHHS visits 1 and 2 (October 2026), which set the 3 % and the 4 % dip rate and the two
     shipped estimates beside four harmonised indices. Two of the four are the primary and the secondary reference
     of this read.
- **So SHHS is not blind for the plain 3 % count (arm A1-3) against the primary reference, and not for the 4 % rate
  against the secondary.** No fitted arm of this study was fitted or chosen on SHHS, and no earlier read holds a
  figure of a fitted arm. MESA, CFS and MrOS have no earlier read of a dip count beside an index. Section 7 has a
  block for this: the primary tests with each stratum left out in turn.
- A third earlier read (December 2026) put the recordings of the five restricted cohorts into bands of a 3 % index
  with no arousal rule and printed the count of recordings in each band. It printed no dip count.
- The scoring session has read: the pooled figures of the two SHHS reads; the band counts of the third read; and,
  to write the facts of this text, the data dictionaries, the header row of each dataset file, counts of empty and
  coded cells in the index and age columns, and the oximetry channel labels and rates in the headers of about 40
  signal files of each visit. For the two open clinic sets of section 2 it has read the licence files and the file
  headers, and the saturation column of one file of one set to see its form. It has compared the key columns of the
  visits of the cohorts. It has read no index value of those two sets, no event column and no scorer file. It has
  read no estimate of this study and no dip count of a recording beside a
  reference.
- The runner has read no recording. Its checks ran on made-up rows only.

## 1. Who runs it, and with what

1. The scoring session runs the read, once. The author does not run it and does not open the table, the series
   files or the per-recording output.
2. Code: a clean checkout of the release repository at the commit that holds this stamped text. The runner is
   `apnoea/blind/run_blind.py`, mode `real`; it calls `apnoea/estimator/est.py`, `fit.py` and `score.py`.
3. Objects: the five files of rule 6.4 of the study text with no sleep-time term, in `apnoea/objects/`:
   `A2a.json`, `A2b.json`, `A2a-g.json`, `A2b-g.json`, `A2c.json`. `A2b-S.json` is not used (section 8: no arm with
   a sleep-time term on the blind side).
4. The hashes of section 9 are the files of that commit. The runner starts only when the stamp of this text
   verifies, this text names the SHA-256 of the four code files as they are on disk, each in one line with the name of
   the file, and each object file is the file pinned in the code, is named here in one line with its hash, holds
   its own hash and is of its arm. It writes a marker before it uses a
   reference, and it does not start where the marker is. Its status is 0 when it is done, 2 for a stop before the
   marker and 3 for a stop after it.

## 2. Sets

The restricted cohorts that enter:

| stratum | cohort | dataset file (index, age, sex) | signal files | persons under 18 |
|---|---|---|---|---|
| `shhs` | `shhs1` | `shhs-harmonized-dataset-0.21.0.csv`, rows of visit 1 | 5,136 | none stored |
| `shhs` | `shhs2` | the same file, rows of visit 2 | 2,651 | none stored |
| `mesa` | `mesa` | `mesa-sleep-harmonized-dataset-0.8.0.csv` | 2,056 | none stored |
| `cfs` | `cfs` | `cfs-visit5-harmonized-dataset-0.7.0.csv` | 730 | yes: left out by rule 6.1 and counted |
| `mros` | `mros1` | `mros-visit1-harmonized-0.6.0.csv` | 2,907 | none stored |
| `mros` | `mros2` | `mros-visit2-dataset-0.6.0.csv` (this visit has no harmonised file) | 1,026 | none stored |

The count of recordings that enter is left to the read.

**No blind open set enters.** This is a difference from section 8, point 1, of the study text, which names the
restricted cohorts and the blind open sets. It is fixed here, before any read, for these reasons. The study has two
open clinic sets that the author never loads. The scoring session read their file headers and licence files for
this text:

- one set stores no apnoea index, its saturation channel has a stored rate of 12.5 Hz, and the copy at hand holds
  no licence file;
- the other set stores an index whose hypopnoea rule the set does not state, so it is equal to neither reference of
  section 3, and its saturation has a stored rate of 100 Hz, with values resampled from the oximeter.

So neither set gives a reference of section 3 together with a one-hertz series of section 4. The blind side of this
read holds the four restricted studies of the table above, in six cohorts, and nothing else.

Rules:

- A stratum (column `stratum`) is one study. It is the cohort of rule 8.4 of the study text: the unit inside which
  persons are drawn again. The column `cohort` is only the group of a descriptive table (a visit of that study) and
  is never a stratum. Two visits of one study are two cohorts of one stratum, so a person with two visits is drawn
  with both recordings. One cohort is in one stratum only. Where a study has one visit, the two names are the same.
- A stratum holds one whole study: every recording of that study that is in the table has that stratum, and no
  study is in two strata. The runner cannot see this. It knows names only, and it stops only on a cohort that is
  in two strata. The scoring session has stated it for the table above.
- Both names are small letters, digits and hyphens, and start with a letter or a digit. The name of an open set of
  the fit side is not used for a stratum or a cohort, and no cohort has the name `pooled`. The runner stops on such
  a name before the marker.
- A person key is unique within its stratum. The same key in two strata is two persons. In `shhs` and in `mros` the
  key of a person is the same in both visits. The scoring session has compared the key columns: every key of a
  second visit is also a key of the first visit, in
  the same column (`nsrrid`).
- **In the stratum `cfs` the column `person` holds the family key** (`familyi` of the cohort's dataset file). The
  members of a family are not independent, so the unit that is drawn in `cfs` is the family: a family is drawn with
  all its recordings. CFS has one visit, so no person is in the table twice.
- There is no set of children only. The children of CFS are left out by rule 6.1 and counted.
- The family cohort has non-commercial terms. It enters the per-cohort tables and the pooled tests as the other
  cohorts do. No data of it are shipped; the published tables hold figures only.

## 3. Reference

- Primary: the cohort's index under the 3 %-or-arousal rule, events an hour of sleep. Secondary: the index under the
  4 % rule.

| cohort | primary | secondary | file |
|---|---|---|---|
| `shhs1`, `shhs2`, `mesa`, `cfs`, `mros1` | `nsrr_ahi_hp3r_aasm15` | `nsrr_ahi_hp4u_aasm15` | the harmonised file of section 2 |
| `mros2` | `poahi3a` | `poahi4` | `mros-visit2-dataset-0.6.0.csv` |

- `mros2` has no harmonised column. `poahi3a` counts all apnoeas and the hypopnoeas with a flow reduction over 30 %
  and a desaturation of 3 % or an arousal, for each hour of sleep. `poahi4` counts hypopnoeas with a desaturation
  of 4 %, with or without an arousal. Both are the cohort's own variables. They are not computed again under the
  flow rule of 2015, so they are the nearest stored equals and not the same definition. The per-cohort tables show
  `mros2` apart.
- MrOS stores the letter `M` for an absent value. The table has an empty cell for it. No other value that is not a
  number occurs in an index column of the six cohorts.
- A recording with no value in a column has an empty cell. It is counted as "no reference" in each table of that
  reference and enters no test of it.
- The reference cell is the stored number, written in plain decimal digits. No rounding and no change of unit. A
  cell over 1000 is a fault of the table: the runner stops on it before the marker.

## 4. Input series

- One series file for each recording: the saturation in percent and the pulse in beats a minute, one value a second,
  from the start of the recording to its end, with the not-a-number value where the signal has none.

| cohort | saturation channel | pulse channel | status channel | stored rate |
|---|---|---|---|---|
| `shhs1` | `SaO2` | `H.R.` | `OX stat` (absent in some files) | 1 Hz |
| `shhs2` | `SaO2` | `PR` | `OX STAT` | 1 Hz |
| `mesa` | `SpO2` | `HR` | `OxStatus` | 1 Hz |
| `cfs` | `SpO2` or `SaO2` (the label differs between files) | `PULSE` | `OX STATUS` | 1 Hz |
| `mros1` | `SaO2` | `HR` | none | 1 Hz |
| `mros2` | `SpO2` | `HR` | none | 1 Hz |

- Every saturation and pulse channel that the scoring session read has a stored rate of 1 Hz, so no change of rate
  occurs. A file whose oximetry channel is not at 1 Hz is a fault: the mode `check` reports it, and the recording
  enters as "no stored series". The pulse wave that some cohorts store at a higher rate is not used.
- The reader is the shipped Tepna reader of these cohorts (`nsrr-adapter.js`), the one that the shipped detector and
  the Tepna refit read through. It gives the saturation and the pulse as whole numbers, it carries an absent sample
  as absent and never as 0, and where a file has a status channel of the oximeter it takes a sample as absent when
  that channel marks it. The scoring session writes the series files from that reader.
- Two differences from the fit side follow, and both are stated here and not corrected: the open sets of the fit
  side have no status channel, and their pulse was not in whole beats in every set. The first can lower the count of
  measured seconds of a recording; the second touches only the arm with the pulse term (A2c), which is descriptive.
- The runner applies the whole-percent rule of the study text to each series, as on the fit side, and computes the
  terms of section 4.1 of the study text with the release code. No term comes from another source.
- A recording with no pulse series has an empty pulse array. An arm that needs a pulse term then has no estimate for
  it, and the tables count that as "no estimate".

## 5. The table

The scoring session makes one tab-separated table, one line for each recording, with this header:
`stratum`, `cohort`, `person`, `rec`, `age`, `sex`, `ref_primary`, `ref_secondary`, `series`.

- `age`: years at the recording, plain decimal digits, or empty where no age is stored. The column is `nsrr_age` in
  the harmonised files and `vs2age1` in the file of `mros2`. SHHS, MESA and MrOS store whole years and top-code the
  age: every age over 89 is stored as 90, and the table writes 90. In those cohorts 90 means "90 or older". CFS
  stores a decimal age with no top-code.
- `sex`: `F`, `M` or empty. `female` becomes `F`, `male` becomes `M`, `not reported` (it occurs in SHHS) becomes
  empty. MrOS holds men only.
- `series`: the path of the series file, from the folder of the table.
- A recording with no stored series still has its line; the path then names a file that does not exist. A row of a
  dataset file with no recording of that visit has no line.
- The mode `check` of the runner reads the form of the table and of each series file and uses no reference value
  and no series value for that. The scoring session runs it until it reports no fault, before the read. That is not
  a read: it prints line numbers and reasons only.

## 6. Who enters

Left out before any estimate, by the first reason that holds, and counted for each cohort:

1. under 18 years (an age of exactly 18 enters);
2. no stored series;
3. under 2 h of measured oximetry (7,200 measured seconds after the whole-percent rule; exactly 7,200 enters).

A recording with no stored age is kept and is counted for each cohort. It is in no age group. Every cohort stores an
age column; some rows of SHHS have an empty age, and those recordings are kept this way. The one cohort with persons
under 18 (CFS) stores an age for its recordings, so no cohort needs a rule of its own.

The floor of 2 h is the floor of the fit side (study text, section 2). No recording is left out for any other
reason: not for its reference, not for its estimate, not for its quality score.

## 7. Primary tests and the recommendation

As section 8, points 4 and 5, of the study text, with these details:

- Q1 and Q2 are pooled only. There is no primary test for one cohort.
- The cohort of rule 8.4 is the column `stratum` (section 2); the unit that is drawn is the person within its
  stratum, and in `cfs` the family.
- The answers of Q1 and Q2 and the recommendation are words and are printed in every case. The interval of a test
  with fewer than 10 recordings and the bias figures of a top band with fewer than 10 recordings are not printed,
  and a count under 10 is printed as "under 10".
- A person with no recording that enters a test is not a subject of that test.
- 2,000 resamples, seed 20261215, the limits at the 1.25th and the 98.75th percentile.
- The order of the strata (by name), of the persons (by key) and of the recordings (by name) is fixed, so the read
  gives the same figures on each machine.
- The bias condition and the rule of the recommendation are the functions of `score.py` that the fit-side tests
  cover; the runner does not hold a second copy of them.
- **One stratum left out.** After the two tests, the runner prints them once more for each stratum, on the
  recordings of all strata but that one, with the same bootstrap, the same level and the same rule for small
  counts, and with the word of the bias condition. This block is descriptive. The recommendation is made from the
  pooled tests only and does not read it. Its purpose: SHHS is the largest stratum and is not blind for arm A1-3
  (section 0), so the line with `shhs` left out shows the two tests on the strata that no earlier read touched. The
  block has a line for every stratum, so no stratum is named in the code. The word of the bias condition is printed
  in each line, also where a count of that line is under 10, as in the pooled block. A stratum with no recording
  that enters has no line.

## 8. Descriptive tables

For each cohort and pooled, all ten arms (five with no fit, five fitted), against the primary reference:

- the measures of section 7 of the study text, each with a 95 % interval from the same bootstrap by person;
- each arm against the plain 3 % count (A1-3) on the same recordings;
- pooled splits as point figures: band of the reference; share of measured seconds (95 % and over, under 95 %);
  sex; age group (18 to 39, 40 to 64, 65 and over);
- the same arms against the secondary reference, as point figures, with no refit.

Each table states how many recordings entered and how many were left out, by reason. A group with fewer than 10
recordings gets no figure, and its count is printed as "under 10". The counts of recordings left out are printed
as they are. The limits of agreement are point figures with no interval. The published file `tables.md` holds no
line of one
recording; the per-recording file stays with the scoring session.

Nothing of this section changes the recommendation.

## 9. Files of the read (SHA-256)

Filled by a script from the commit, at the freeze, after the review of the code. Each line of the table holds the
name of exactly one file and exactly one hash, and no other line of this text holds one of these hashes. The runner
takes a hash for a file from any line that holds the hash and the name of the file, so a line with two names or two
hashes would bind a hash to the wrong file: there is no such line.

| file | SHA-256 |
|---|---|
| `apnoea/blind/run_blind.py` | 28022acf3ffe273fb7ce5e0110560ff533e53ec0140fff94d67228ee878e7ec3 |
| `apnoea/estimator/est.py` | 60b089d34f7fa8641ce77a9ca6fc3549ea99b8d44d2c5a578ea0488701b308dd |
| `apnoea/estimator/fit.py` | 73cf5709a8f867126c5978cbe70c1f20dc86034745ebc7277f596157a2b8e978 |
| `apnoea/estimator/score.py` | 46e1b070e337afd6c0c8f55aae235ecc7dd9e80d9fc3c5a9cd628ae58961f485 |
| `apnoea/objects/A2a.json` | dbdeaf170c54ceaa795c15c83b107c4fcb55bd3fac61626e96eeb04c01f3b923 |
| `apnoea/objects/A2b.json` | c376104d90bc576e489f6f160d8d2fba699345cdad7eabd25963287eaac6139f |
| `apnoea/objects/A2a-g.json` | d451cd17dd0dfaf6b61be3438adee0d5a833b679d939192b3918b2c543acdff0 |
| `apnoea/objects/A2b-g.json` | 6810742ec17f6000a9ce80a16891aa1b4471eb72d1c57534cd1ca4773cf55c1b |
| `apnoea/objects/A2c.json` | 3e2e9267e723bed94b06ef4ddf4988d98ec8a2215f79acfdc1994ba6ac33605f |

The stamp tool `pre-statements/stamp.py` is pinned in the runner by its own hash.

## 10. If the run stops

- A stop before the marker (a gate, the form of the table or of a series file) is not a read. The fault is repaired
  and the run is started again. A change of a code file or of this text needs a new stamped note first.
- A stop after the marker (status 3; the runner then prints the kind of the error only, with no text of it and no
  path): the scoring session checks that the out folder holds no table. If it holds none, the
  cause is named in a stamped note, a fault of the code is repaired with a review of the change only, and the run
  starts once more. If a table was written, the read is done as far as it went: that table is reported, and a second
  run is reported beside it, never in its place.
- The author is told the cause in words, with no figure.
- One case is not caught by the runner: an error of the file system at the moment when the marker is written. Its
  text can hold a path of the machine of the scoring session. The scoring session does not pass that text on and
  says in words what happened. Whether the marker file is there decides which of the first two points holds.

## 11. What is reported

- Both primary answers with their intervals, the bias figures, and what the rule recommends, whatever they are.
- The block with one stratum left out, whole.
- Every table of `tables.md`, with the counts of recordings left out.
- The result text is stamped before a paper or a model card uses a figure of it.
- The constant of this study and the constants of Tepna are compared by the coordinator before a release (study
  text, 8.8). They are: the shipped constant 1.1 on the 4 % dip rate (arm A0 of this study), and the fit of the same
  form for each index definition in the record of the Tepna refit of October 2026
  (`analysis/published-numbers/ahi-refit-2026-10-13.json` of the Tepna repository).

## 12. Review

The outside reviewer has the code of the runner (code and made-up-row outputs only). Its first answer was no-go, and
the findings were answered in the code. Its second answer was go, with small findings: one is answered by a further
test of the stop on a faulty series file, the others by the wording of sections 2, 9 and 10 of this text. After that
answer the runner changed in one place, the block of section 7 with one stratum left out; that change has its own
review. Its answer was go, with small findings: two gaps of the tests of the new block, closed by two further checks
and two
further planted faults, and two points of wording that section 7 now states. The scoring session gave the facts of
sections 0 and 2 to 6 and reviewed this text; its answers are in it, and after
its last review it found nothing wrong on its side.
