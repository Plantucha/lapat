# Note 8: repairs of the loader after an outside code review, and what they change in the reference tables

Written 15 December 2026, after the reference tables were written and before any estimator was scored. Author: Michal Planicka.

An outside review of the loader code against the stamped rules found three faults that could change a reference figure
or a kept recording on some input. Each was checked against the code and is true of the code. Each was then checked
against the data, and none acts on a recording of this study. The reference tables therefore stand as they are. This note
fixes the rules for the repaired code, states the checks, and names limits that stay.

## A8.1 Stage time is cut at the end of the recording (UCD, PSG-Audio)

- UCD. The stamped rule accepts a stage file whose length differs from the recording by up to 60 s. The first code summed
  every stage epoch, so a stage file up to 60 s longer than the recording would have added sleep time past its end. Rule
  now: a stage epoch is cut at the end of the recording, and an epoch that starts at or after the end is left out. The
  60 s limit stays.
- PSG-Audio. A stage change before the start or at or after the end of the session stops the recording. A counted event
  that starts before the start or at or after the end of the session stops the recording. The first code did not test
  this.
- Data. In all 25 UCD recordings the stage file is shorter than the recording (by 1 to 30 s), so no sleep time lies past
  the end. In all 287 PSG-Audio scoring files (and in the 191 cleaned files that can be read) no stage change and no
  counted event lies outside the session.

## A8.2 Only a valid scoring enters the duplicate rules (iSLEEPS)

Rule 8 of note 2 and choice 3 of note 3 say that a recording whose workbook stops or whose event list is empty is not a
scoring. The first code also had to treat a recording whose signal stops as "not a scoring", and it did not: such a
recording could be the kept one of a group on one signal, and it counted as the second-release copy of a first-release
recording. Rule now: a recording enters a duplicate group, and stands for its signal in the second release, only if it
gave an index (workbook and signal both read). A first-release recording is dropped as "in the second release" only if
the second release holds such a recording on that signal.

Data. No group on one signal holds a recording that failed for a reason of its own, and each of the 35 first-release
recordings dropped as "in the second release" has a used second-release recording on its signal.

## A8.3 Files that hold a record name

Amendment A2.6 names the id map as the one file that holds record names and stays on the machine. The iSLEEPS writer also
wrote a helper file for guard 9 with the record name in its first column. That file never left the machine. Rule now: the
helper file holds the hashed id, and the id map is the only written file with a record name; the test of the writer opens
every written file to check this. A signal file with no fingerprint is counted and printed (count in this data: 0). Two
recordings with one hashed id stop the run before a file is written.

## A8.4 The check that the tables stand

The repaired files were written to a new folder; the first files are kept as the record of the first run.

| check | outcome |
|---|---|
| iSLEEPS table written again by the repaired writer | reference table and id map equal byte for byte (140 rows); 96 of 96 stored series equal; helper file equal after names are replaced by hashed ids |
| UCD: reference part read again by the repaired reader on the stored valid seconds | every field equal in 25 of 25 used rows |
| PSG-Audio: the same | every field equal in 285 of 285 used rows; the 2 rows that the first table left out are left out for the same reasons |
| new known-answer checks | 15 for the reference reader, of which 8 fail on the first reader, as they must; the writer test has 68 checks, of which 8 fail on the first writer |

SHA-256 of the reference tables, unchanged: first table `8322574d5613496d2fd8906e712f3248dba6554fada051bc01daa9849c2016a2`,
iSLEEPS table `d92b1ae69f302d230e01f81d7eba5d8657dae22d41b7411a7dc55e50e30c0bb5`.

SHA-256 of the repaired files: reference reader `77747f9eb6171fb952133cad8b378449094984e3e0a1b08bfe1a2fe676175915`,
iSLEEPS writer `127b7229667b7a84e91d6b83fae752891f4df2817030c3bd91829488fada4168`, writer test
`8a1e84ec8dda762e9930ad8caea67a4d73992f5d1e002dde1e7d7d478d11f299`, new reader checks
`28fed22cfad474e03a6f75930a5f5d1ef2bebe2d01c073c2ff7b29cf96e234a0`. The repaired files replace the first ones in the
repository only after a second review.

## A8.5 Signal files: what the reader accepts, checked on the data

The oximetry reader accepts any whole sampling rate of one per second or more, drops a file part with no data record
without a count, and reads a file that is shorter than its header says up to the last whole record. The reader is not
changed, because a change would mean a new read of every signal file with no effect on this data:

- 1561 signal files (25 UCD, 1536 PSG-Audio parts): every header is readable, no part has zero data records, and no
  header promises more records than the file holds.
- Oximetry and pulse are sampled 8 times per second in all 25 UCD files and once per second in all 1536 PSG-Audio parts,
  each with the unit of the rules.
- No PSG-Audio scoring file has text after the seconds of its start stamp (no zone suffix).

## A8.6 Limits of the time bases, stated

- UCD: event clock times are placed by time of day against the start time of the signal header. A scoring clock that is
  wrong by a whole number of hours would not be seen.
- iSLEEPS: times are compared by time of day (note 2, rule 5); dates are not used.
- PSG-IPA: the scoring files are taken to start at the start of the signal file; their date and time columns are not read.
  The secondary reference of PSG-IPA divides by the staged time, as rule A5.5 implies.
- APSAA: annotation times are offsets from the recording start; there is no clock to compare.

## A8.7 The read on the cleaned files (notes 6 and 7): two limits that were only in the code

The read of note 7 counted two indices as the same when they differ by less than 0.0005 events per hour (the tables hold
3 decimals), and it left out a recording whose valid oximetry hours differ by more than 0.0002 h between the stored series
and the first table. Both figures were in the code of the run named in note 6 by its hash, but not in the text of note 6.
They are stated here after the read; neither was chosen after a result was seen. The counts of events of note 7 are sums
over the 189 used recordings, each of which has both references.
