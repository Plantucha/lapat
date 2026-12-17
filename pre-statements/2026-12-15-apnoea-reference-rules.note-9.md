# Note 9: seven statements of note 8 that said more than its checks showed, and the counts that settle them

Written 15 December 2026, after the second outside review of the loader and before any estimator was scored. Author: Michal Planicka.

A second outside review read the repaired loader, its tests, note 8 and the pooled count files. It found no fault that
changes a reference figure or a kept recording. It found seven statements of note 8 that the code or the count files do not
fully support. Each was checked against the code and is true. This note corrects each statement and gives the count where
a count was missing. No rule changes, no loader file changes, and the reference tables stand:
first table `8322574d5613496d2fd8906e712f3248dba6554fada051bc01daa9849c2016a2`, iSLEEPS table
`d92b1ae69f302d230e01f81d7eba5d8657dae22d41b7411a7dc55e50e30c0bb5`.

## A9.1 Two recordings with one hashed id (corrects A8.3)

Note 8 said that two recordings with one hashed id stop the run before a file is written. That is wrong. The iSLEEPS
writer makes this test after it has written the series files of the used recordings, and before it writes the reference
table, the id map and the helper file. A run that stops there leaves a folder with series files and no table; such a
folder is not used. A second test of the same kind later in the writer can never act. No known-answer check plants two
recordings with one hashed id.

Data. In each of the three table folders every row has its own hashed id, and the id map has as many lines, names and
hashed ids as the table has rows: 312 in the first table, 140 in the iSLEEPS table, 140 in the iSLEEPS table that the
repaired writer wrote again.

## A9.2 Which written files are searched for a record name (corrects A8.3)

Note 8 said that the test of the writer opens every written file. That is wrong. The test, and the check of A8.4, open
the files that lie directly in the output folder (the id map excepted) and compare only the names of the series files.
They do not open a series file to search it.

The search was made for this note. In the folder of the first table (314 files, of these 310 series files) and in the
folder of the iSLEEPS table written again (101 files, of these 96 series files), every file but the id map was searched
for each record name of the id map. For a series file the search covered the file name, the names of its members, the
header text of each stored array, the unpacked bytes of each stored array, and the packed bytes of the file. For another
file it covered the name and all bytes.

| folder | outcome |
|---|---|
| first table | no record name in any file |
| iSLEEPS table written again | no record name in a file name, a member name, a header text, the unpacked bytes of an array, or a file that is not a series file. The packed bytes of 3 series files hold the three bytes of a record name of three characters (9 of the 100 names have three characters); the unpacked contents of those files do not. Packed bytes are compressed numbers, so this is a chance match and no name is stored. |

Every series file of both folders holds exactly two members, and both are arrays of floating-point numbers.

The folder of the first iSLEEPS run is kept as the record of that run. It holds the first helper file with 38 record
names, as A8.3 says, and one further file with 40 record names that another program wrote there, not the writer. Both
stay on the machine with the id map.

## A9.3 Limits of the PSG-Audio time base (adds to A8.6)

A8.6 named no limit for PSG-Audio. There are two.

- The start stamp of the scoring file is read up to its seconds and their fraction. Text after that is not read, so a time
  zone written there would not be seen.
- The start of the scoring file and the start of the first signal file may differ by up to 600 s; the series is then moved
  by the difference, rounded to whole seconds. A larger difference stops the recording. A wrong clock of under 600 s would
  be taken as a true shift.

Data. No scoring file has text after the seconds of its start stamp (A8.5). The difference is 0.0 s in all 286 rows of the
first table that hold a value, which is what note 1 found. Neither limit acts on this data.

## A9.4 The 2 PSG-Audio rows that the first table leaves out (corrects A8.4)

Note 8 said that these 2 rows are left out for the same reasons. The check of A8.4 did not test that: it printed the
reasons of the first table. The test was made for this note. The unchanged signal reader and the repaired reference
reader, in the steps of the writer, give the same reason as the first table for both rows: signal files overlap (1), under
2 h of valid oximetry (1).

## A9.5 What supports the data sentence of A8.1 (corrects A8.1)

The count program named in note 8 tests less than the sentence says. For PSG-Audio it counts a counted event at or after
the end of the session, not one before the start, and its line on recordings "hit by either" leaves out a first stage
change before the start (that count was printed on its own line and is 0). For UCD it counts sleep time past the end, not
other stage time past the end. The sentence stands on this:

- PSG-Audio, scoring files. The repaired reference reader stops on a stage change or a counted event outside the session,
  on either side. It read all 287 scoring files with no such stop (285 used rows and the 2 rows left out).
- PSG-Audio, cleaned files. Counted for this note: of 194 cleaned files the repaired reader reads 191 with no stop; the
  other 3 are the files that cannot be read (no session length).
- UCD. In all 25 recordings the stage file is shorter than the recording (by 1 to 30 s), so no stage time of any kind lies
  past the end.

An event of a kind that is not counted is not tested against the session, as the rule says.

## A9.6 "Every field equal" (corrects A8.4)

The check of A8.4 for UCD and PSG-Audio compares nine fields: the three event counts, the four hour figures of the
reference reader (sleep, scored, recording, valid oximetry) and the two indices. It compares them as the table writes
them, with 4 decimals for hours and 3 for an index, and on the valid seconds of the stored series. So it shows that the
repaired reference reader gives the table as written. A difference below those decimals would not be seen, and the table
does not hold it.

It does not compare the valid pulse hours, the file count, the gap count, the clock shift or the drop text. These come
from the signal reader and from the writer of the first table. Both files are byte for byte those of the first run, so
these columns were not read again. For the drop text see A9.4.

## A9.7 The unit of the PSG-Audio pulse channel (explains A8.5)

A8.5 said that each channel has the unit of the rules. For the PSG-Audio pulse channel the rule is amendment A2, point 1,
of the stamped rules: `PulseRate` has no unit text. The reader wants an empty unit text for this channel and stops on
another. All 1536 parts have an empty unit text there. The statement of A8.5 is right; the rule that it rests on was not
named.

## A9.8 What stays as it is

- The UCD event list must have exactly three header rows; another count stops the recording.
- A recording that stops keeps only the first part of the stop text in the table, not the detail after it.
- No known-answer check plants a pulse channel with another unit, a whole sampling rate other than those of this data, or
  two recordings with one hashed id.
- The first review also had minor findings on the readers of PSG-IPA and APSAA. Neither set is in the fit. Those findings
  are not settled here; they are settled before a figure of either set is reported.

## A9.9 The counts of this note

Two small programs made the counts of A9.1 to A9.5. They read the tables, the id maps, the stored series and the scoring
files, print pooled counts only, and write nothing but their output. The loader files had the same hashes before and after
the run.

| file | SHA-256 |
|---|---|
| first count program | `aa6dbaaddb8fb2ff0cc3848f2dc1d2a0435dcb28d1a0cf0e90a4914588be7e16` |
| its output | `59a8e5c0909c678cef767d88553bca63d244c7203dfe7128a4d57bc0265c8ead` |
| second count program (where a name match lies) | `c2c6186f6a9f8e96fee9fce3a9be0ac8f196400a870769755cd7c585dd8056c5` |
| its output | `3d1eb8ce35895c80a3e1e2c5b3fde29bf27d988ddd09a162129a52ec7a379f43` |
