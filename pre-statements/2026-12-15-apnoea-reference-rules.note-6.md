# Note 6: amendment A6, a sensitivity read of the PSG-Audio reference on the makers' cleaned annotation files

Written 15 December 2026, before this work computed any index from a cleaned annotation file and before any estimator was
scored. Author: Michal Planicka.

The makers of PSG-Audio give a second set of annotation files, which they call clean, for a part of the recordings. The
first reference table (note 1) was made from the first set, as the rules state. This note fixes how the cleaned set is
read and what the read can change.

What was read for it: pooled counts only, with no name and no figure of one recording.

## What the counts showed

- The cleaned set has 194 files. Each has the name of a file of the first set (287 files).
- 32 of the 194 are the same bytes as the first file. The other 162 are smaller.
- In all 162, the list of counted breathing events of the cleaned file is a part of the list of the first file: events were
  taken out, none was added or moved. Pooled over the 194 files, the counted events go from 45491 to 42947 (2544 fewer,
  5.6 %): 1346 hypopnoeas, 931 obstructive, 183 mixed and 84 central apnoeas.
- Events of the other families (arousals, heart events, limb movements, desaturations) are fewer by 1 to 3 % in the same
  files. This fits the removal of whole time spans.
- The stage elements differ in 3 files, and 3 cleaned files lack their acquisition part.

## A6. The read

1. **The reference does not change.** The reference of the study stays the first set (rules 1 to 4, amendments A1 and A2).
   This read is a sensitivity read. No recording is added to or taken out of the reference table because of it.
2. **One reader.** `apnoea/loader/psga_clean.py` runs the loader of the first table (`ahiref.psga`, not changed) on each
   cleaned file. The valid-oximetry seconds are those of the series that the first table run stored for the recording. The
   session length, the staging and the events are those of the cleaned file. The floors of rule 4 apply.
3. **Left out, each under one counted reason:** a recording that is not in the first table or was dropped there; a cleaned
   file on which the loader stops or that cannot be parsed; a cleaned file whose session length differs from that of the
   first file by more than 1 s (the stored series would not fit its time axis); a stored series that is absent or whose
   valid time is not that of the first table.
4. **Pairs.** For each reference (primary, secondary), a pair is a recording that has the index in the first table and
   from the cleaned file.
5. **Measures, pooled over the pairs:** the number of pairs; the pairs whose index differs; the pairs whose severity band
   differs, and how many are lower and how many higher with the cleaned file; the median and the highest absolute
   difference; the median of the ratio (cleaned over first, where the first index is above zero); the band counts and the
   median index of both sets; the share of counted events that the cleaned files lack; the number of recordings whose
   sleep time differs.
6. **What the read can change, fixed now.** If the band of the primary reference differs in more than 11.3 % of the pairs
   (the limit of guard 4.2), every estimator table of the study that holds PSG-Audio is also given against the cleaned
   reference on these recordings, as a stated sensitivity arm. If it is 11.3 % or less, the paper gives the measures of
   point 5 in one paragraph and no second table. In both cases the fit uses the first set.
7. **One run.** The read runs once on all 194 files, after a first try on 5 files of which only the count lines are read.
   The reader passed its known-answer test on synthetic files (74 checks) and a check with 43 faults put in one at a time
   (all 43 failed the test) before this note was stamped.

## Hashes (SHA-256)

- `apnoea/loader/psga_clean.py`: `578e30cdcb1377a0864794678f74e00f6fab1084b36e302822864544fe90f4c1`
- `apnoea/tests/psga_clean_kat.py`: `b0cd3d3625eabb6414e7c684cd7917b475af31ff1244550e736f4781085a6cc9`
