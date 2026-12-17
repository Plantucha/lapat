# Note 1: the reference table of the first two corpora

Written 15 December 2026, after the table and before any estimator was scored against it. The table was written before the
stamps of the pre-statement (see the order stated there). Author: Michal Planicka.

## What ran

One writer (`apnoea/loader/reftable.py`) read the events, the stages and the oximetry of every recording of UCD and of the
newest PSG-Audio release, on 15 December 2026 from 17:18 to 19:31 (UTC). Before it ran, the event reader passed its
known-answer test (15 checks) and the signal reader passed its own (21 checks), both on synthetic files only.

## Recordings

| corpus | entered | used | dropped |
|---|---|---|---|
| UCD | 25 | 25 | 0 |
| PSG-Audio | 287 | 285 | 1: its signal files overlap. 1: under 2 h of valid oximetry. |

## Severity bands of the used recordings

| corpus | reference | under 5 | 5 to under 15 | 15 to under 30 | 30 and over | median index |
|---|---|---|---|---|---|---|
| UCD | primary | 2 | 10 | 6 | 7 | 15.1 |
| UCD | secondary | 5 | 9 | 6 | 5 | |
| PSG-Audio | primary | 3 | 7 | 32 | 243 | 58.7 |
| PSG-Audio | secondary | 3 | 9 | 40 | 233 | |

Every used recording has both references.

## Guard 4.2 (amendment A2, rule 5)

The band differs between the primary and the secondary reference in 12 of 285 used PSG-Audio recordings (4.2 %). The makers
report 8 of 212 (3.8 %). The stop threshold was "over 11.3 %". The guard passes.

## Properties seen (pooled)

- PSG-Audio is mostly severe: 243 of 285 used recordings (85 %) are in the highest band by the primary reference. The lower
  bands of the study will rest mainly on other corpora.
- UCD: the band differs between the two references in 7 of 25 recordings. 7.3 % of the UCD events start outside scored sleep
  (PSG-Audio: 0.1 %), and the secondary reference keeps wake time in its denominator.
- PSG-Audio: the primary index is the higher one in 274 of 285 recordings.
- Clocks: in every PSG-Audio recording the scoring file and the first signal file start in the same second. No shift was
  applied. One recording has a gap between its signal files.
- The median share of the recording time with a valid oximetry value is 99.6 % in UCD.

## The code as run

SHA-256 of the files as run. The files in `apnoea/loader` are these files with two licence lines added at the top:

- `ahiref.py`: 592fa08fe0217bf60bd7928d9119020fe1b00574728c952c2e943d7b0b24f119
- `oxiread.py`: a8d42ea1698a399879b9bcf85d2fefe713b08fad2adabf483d9b30d18079e1c9
- `reftable.py`: e6532be1f32ef8cc83c8503086c5a54fe551b71de03690c98ac4eb939a359d54. The file in `apnoea/loader` also differs
  in three lines: it reads the three folder names from the environment. On 3 recordings of each corpus it wrote the same
  table, byte for byte.

## Not done

No estimator was scored. The table holds data of single recordings and is not in this repository.
