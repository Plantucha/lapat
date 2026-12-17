# Note 10: the readers of PSG-IPA and APSAA after the first review

Written 15 December 2026, before any estimator was scored and before any figure of PSG-IPA or APSAA was reported. Author: Michal Planicka.

Note 9 (A9.8) left open the minor findings of the first outside review on the readers of PSG-IPA and APSAA. Each was
checked against the code and is true. This note repairs the two readers, names one choice of the PSG-IPA reader that no
rule named, and shows that the tables of both sets stand: APSAA table
`56c290e87547de98567229637468f0becaa04446c61ba2b919b8f1e5b9ed73c0`, PSG-IPA table
`94551cfd7579d97128364fd3b256ae513178defd378ed32aea02c2ad723bc652`, PSG-IPA measures of the spread between scorers
`9ddcf30420df9652a5c5d99882dfdce859f4af31c4cde6096c0b295c7ddaa1c3`. Neither set is in the fit.

## A10.1 PSG-IPA: an onset or a length that is not a number (repairs the reader of A5)

The reader took the onset and the length of a row as any text that the language reads as a number. The text `nan` is read
so, and every comparison with it is false. A counted event with that onset passed the test of A5.4 (an event outside the
staged time stops the scoring). The count that follows then failed with an error of the language, and the writer dropped
the scoring with the broad reason "error" and the name of the error. So the scoring was not counted wrongly, but the
stop was not the stop of the rule, and a skipped row with such an onset was not seen at all.

Repair. A row whose onset or length is not a finite number stops the scoring ("annotation row not as expected"), for a
stage row, a counted row and a skipped row alike.

Data. None of the 120 scorings has such a row: all 120 are read with no stop, as before.

## A10.2 PSG-IPA: which time the hours are of (no change; a choice said aloud)

A5.5 says that the oximetry series is cut or filled to the staged time. The code also takes the staged time (30 s times
the number of stage rows of the scoring) as the length of the recording. So for a PSG-IPA scoring the recording hours,
and the hours of valid oximetry under the secondary index, are hours inside the staged time, not hours of the whole
signal file. No rule said so. It stays as it is: an event outside the staged time stops the scoring (A5.4), so no
counted event lies in the time that is cut off.

Data. In all 120 scorings the staged time is shorter than the signal series, by 1 to 28 s (median 4 s); the series is
never filled. In each of the 5 recordings all scorings have the same staged time, so the scorers of one recording have
the same hours of recording.

## A10.3 APSAA: the hour of a start time (adds to A4.3)

The reader tested that the minutes and the seconds of a start time are under 60. It did not test the hour. A row that is
not counted could carry any two-digit hour and was skipped. A counted row was still stopped by the end of the oximetry
series (A4.3).

Repair and added rule. An hour over 23 stops the recording, for a counted row and for a row that is not counted.

## A10.4 APSAA: the form of a signal file (brings the reader to A4.5)

A4.5 says that the first line of a signal file is `Signal` and that each further line is one number. The reader was
looser: it split the whole text at white space, so a number on the first line, or two numbers on one line, were read
as values.

Repair. The first line that is not empty must be the word `Signal` alone, and each further line that is not empty must
hold one number. Another form stops the recording.

## A10.5 The check on the data

The two writers ran again with the repaired readers, into new folders.

| outcome | APSAA | PSG-IPA |
|---|---|---|
| table | the same bytes as the first table | the same bytes as the first table |
| measures of the spread between scorers | none for this set | the same bytes |
| stored series | 32, the same values | 5, the same values |
| pooled lines of the writer | 32 recordings entered, 32 used, no drop; 8707 counted events, none shorter than 10 s | 60 manual and 60 corrected scorings entered, all used, no drop; 5 recordings |

The run was made twice. The first run had the reference reader of the first tables beside the repaired readers of this
note; its log is the run log of the check folder, and the program files had the same hashes before and after it. The
second run had the repaired reference reader of note 8 in its place; it kept the two logs of the writers and no run
log of its own. An evidence file was made for it afterwards, with no new run on the data: it names each program file of
the second run by its hash, and it compares what the second run wrote with the first tables and with the first run.
The three files are the same bytes in all three places, and the stored series (32 and 5) have the same values.

Known-answer checks, on made-up text only. A new test file has 20 checks; all pass with the repaired readers. Nine of
its cases are the faults of A10.1, A10.3 and A10.4: the readers of the first run let all nine pass, and the repaired
readers stop each. The test file of note 4 (169 checks) passes with the repaired readers, with either reference
reader: the run log has it for the first run, and the evidence file has it for the program files of the second run.

## A10.6 What stays as it is

- A scoring or a recording that stops keeps only the first part of the stop text in its table (as A9.8 says for the
  other sets). No row of the two tables has a drop, so no stop text stands in them.
- APSAA has no clock time and no date in the files that are read; the start time of an event is an offset, as A4.3
  says. PSG-IPA has an onset in seconds from the start of the recording; its date and time cells are not read.

## A10.7 Files

| file | SHA-256 |
|---|---|
| PSG-IPA reader, repaired | `0913951317337ba48e81aa3415fd4137475e8784bee227fac14084350ba75969` |
| APSAA reader, repaired | `2d5fae57339e6243bdb4b1089632258c036ca9f57e48d4a9fa8a95b840054872` |
| PSG-IPA reader of the first run | `f92323df6d899c7c73606ac2042f668e05265e6e34aa4e6a3663f1683e55740c` |
| APSAA reader of the first run | `7c929a1d66035e388494859563997a7a003df1a8d4f359b6fa6fe29f1ddc9050` |
| the repairs as a list of text changes | `9c8f13fe8f87029b6769f8ce6d2ff896092eed8f36c1062aa5c76c4da5efd924` |
| new test file | `ba6bad53476ccd29eb7e6afe6db22e93b42e26d87ded4308e01c404d07798f6b` |
| count program of A10.2 | `9eba91e71be588c6dc3fff463482a71d379126346aed2e6b675bcdb52a1fe92c` |
| its output | `3b4b4318da50128113cc088d282ab6e24678e419bfe27b2197355ef7ed9114d0` |
| run log of the first run | `1783ac0ccd8ada087e451a6bcc3536d76ed111919f212fc97cee80e3c4f2f338` |
| reference reader of the second run (the repaired one of note 8) | `77747f9eb6171fb952133cad8b378449094984e3e0a1b08bfe1a2fe676175915` |
| evidence file of the second run | `dc8e533c62979b43036c6b99d731fc1bfab8819e9f64e4664b5f45ac1c3a6e56` |

The two readers of the first run are the files that note 5 names with these SHA-256 values. The audit lists of
the first tables of the two sets hold the same two values.

The other files of the two writers (signal reader, the two writers, the test file of note 4) are byte for byte those of
the first run.
