# Note 3: the iSLEEPS reference table

Written 15 December 2026, after the iSLEEPS table and before any estimator was scored against it. The rules of this table
(note 2) were stamped before the table was written. Author: Michal Planicka.

## What ran

One writer (`apnoea/loader/reftable_isl.py`, with the loader `apnoea/loader/isl.py`) read the workbook and the signal file of
every recording of both iSLEEPS releases on 15 December 2026 from 20:13 to 20:18 (UTC). Before it ran, the loader and the
writer passed their known-answer test on synthetic files only (60 checks), and the test was checked with 39 faults put into
the two files one at a time: it failed for each of them. A first try of the writer on 3 workbooks of each release ran before
the full run; it printed pooled counts only.

## Choices of the code that note 2 does not state

They were fixed in the code before the full run. None was changed after a figure was seen.

1. Rule 5: the start of the profile is the time of its first epoch. The offset of an event from it is rounded to 0.001 s.
2. Rule 7: a sheet whose rows below the header all have no cell is an event sheet with no row.
3. Rule 8: "the same counted events" compares the names and the times of day, to 0.01 s. A recording whose workbook stops,
   or whose event list is empty, is not a scoring: the other recording on the same signal is kept.
4. Rule 9: the comparison uses the recordings with 2 h of scored sleep or more for which the tool gives an index.

## Recordings

| release | entered | used | dropped |
|---|---|---|---|
| second | 100 | 94 | 3: no signal file. 1: oximetry channel in another unit. 1: event list empty. 1: same signal and scoring as a kept recording. |
| first | 40 | 2 | 35: in the second release. 1: same signal and scoring as a kept recording. 2: oximetry channel in another unit. |

96 recordings are used. One of them has under 2 h of scored sleep: it has the secondary reference only.

## Severity bands of the used recordings

| reference | recordings | under 5 | 5 to under 15 | 15 to under 30 | 30 and over | median index |
|---|---|---|---|---|---|---|
| primary | 95 | 14 | 17 | 26 | 38 | 22.7 |
| secondary | 96 | 17 | 26 | 32 | 21 | 15.8 |

With the first table (note 1) the primary reference now has 19, 34, 64 and 288 recordings in the four bands.

## Guard 4.2 for iSLEEPS (note 2, rule 9)

On the first release, 36 recordings have an index from this loader and from the index tool of the Tepna project. No recording
differs by more than 0.5 events per hour; the largest difference is 0.18. The sleep time is the same in all 36. The stop
thresholds were "more than 10 % over 0.5" and "any over 2". The guard passes.

## Counts that the rules asked for

- **Own stage cell against the profile (rule 4).** In the used recordings, 19 of 14 961 counted events have an own stage cell
  that differs from the stage of the profile epoch that holds their start.
- **The two releases (rule 8).** 37 first-release recordings have the fingerprint of a second-release signal file. The counted
  events are the same in all 37.
- **One signal twice in a release.** Once in each release; in both cases the two workbooks hold the same counted events.

## Properties seen (pooled)

- iSLEEPS spreads over the four bands. The first two corpora are mostly severe, so the lower bands of the study rest mainly
  on iSLEEPS and UCD.
- The band differs between the primary and the secondary reference in 30 of 95 recordings, and the primary index is the
  higher one in 90. Scored sleep is 72 % of the profile time, and the secondary reference keeps the wake time in its
  denominator. 2.7 % of the counted events start outside scored sleep.
- Clocks: the shift between the profile and the signal file is within 1 s in 11 used recordings, between 1 s and 30 s in 80,
  and over 30 s (under 600 s) in 5.
- 95 % of the profile time has a valid oximetry value. Every used recording has a pulse channel with 2 h or more of values.

## Hashes (SHA-256)

- `apnoea/loader/isl.py`: `d23776eabe07a60ffec74fc73e5a0e90ff939aa81bec85f43d31fc107b24bda7`
- `apnoea/loader/reftable_isl.py`: `d53a9e1a94b85567a0ffe14cde43e81744c036b18e63309015ecdfc2b596d417`
- `apnoea/tests/isl_kat.py`: `1a863697c2cd694d387f6c5f664067bc65f25021cb8feddddc381850c44f4915`
- the table of the run: `d92b1ae69f302d230e01f81d7eba5d8657dae22d41b7411a7dc55e50e30c0bb5`

The run used these three files as they are in this repository, with the files `ahiref.py` and `oxiread.py` of the first table
without their two licence lines.
