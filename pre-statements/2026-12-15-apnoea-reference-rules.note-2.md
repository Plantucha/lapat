# Note 2: amendment A3, the iSLEEPS rules in full

Written 15 December 2026, before this work computed any index of an iSLEEPS recording and before any estimator was scored.
Author: Michal Planicka.

What was read for it: pooled counts of names and forms only, over both releases: folder forms, sheet names, header cells,
event names, stage names, cell forms, signal headers, clock differences, data fingerprints, and the pooled range of the age
column of the subject table. No event count of a recording and no index.

## What the counts showed

- **Files.** First release: 40 workbooks, each with a signal file. Second release: 100 workbooks, 97 with a signal file, and one
  subject table. Two lock files of a spreadsheet program in the first release are not workbooks.
- **One cohort.** A data fingerprint (start stamp, record count, SHA-256 of the first 256 kB of data) is shared by 37 of the 40
  first-release signal files with a second-release file. Each release holds one fingerprint twice. The union is 99 fingerprints.
- **Ages** in the subject table of the second release: 22 to 78 (100 rows). All adults.
- **Event names** (rows of both releases, pooled; most recordings are in both): `Hypopnea` 16743, `Obstructive Apnea` 2536,
  `Central Apnea` 1297, `RERA` 290, `Mixed Apnea` 99, `Body event` 7, `Central Hypopnea` 6, `Obstructive Hypopnea` 4. The sheets
  also hold 179 rows with no cell.
- **Stage names** in the `Sleep profile` sheet: `N1`, `N2`, `N3`, `REM`, `Wake`, `A`, `Artefact`, `Movement`. Some files list `N4`
  as a possible name; no epoch carries it. Every profile has 30 s epochs with no gap in its time column.
- **Channels.** `SPO2` (unit %, 4 per second) and `Pulse` (unit bpm, 4 per second) in 38 of 40 and 96 of 97 signal files. The
  other 3 files carry these names with the unit uV at 256 per second.
- **Clocks.** The dates of the workbook and of the signal file differ in every recording. The times of day differ by less than
  600 s in every recording: in most the profile starts up to 30 s before the signal file.
- **One workbook** of the second release has an event sheet with its header and no row.

## Rules

1. **A recording** is a workbook and the signal file of the same name. A workbook with no signal file is dropped ("no signal
   file"). Lock files and the subject table are not recordings.
2. **Events counted:** `Obstructive Apnea`, `Central Apnea`, `Mixed Apnea`, `Hypopnea`, `Obstructive Hypopnea`,
   `Central Hypopnea`. Not counted: `RERA`, `Body event`. A row with no cell is skipped. Any other name stops the recording.
3. **Stages.** `N1`, `N2`, `N3`, `N4` and `REM` are sleep. `Wake` is wake. `A`, `Artefact` and `Movement` are unscored under
   rule 1.3. Any other name stops the recording. An epoch length other than 30 s, or a step other than 30 s in the time column,
   stops the recording.
4. **An event is placed by its start time** in the epoch of the profile that holds it. The stage cell of the event row is not
   used for the index (one workbook per release has no such column). The pooled count of events whose own stage cell differs
   from the stage of the profile is reported. An event that starts outside the time of the profile stops the recording.
5. **Time axis.** The 1 Hz series is put on the time axis of the profile. The shift is (time of day of the profile start minus
   time of day of the signal start), taken modulo 24 h into the half day around zero and rounded to a whole second. The dates
   are not used. A shift of more than 600 s stops the recording. A second of the profile with no signal is missing.
6. **Channels.** `SPO2` with unit % and `Pulse` with unit bpm. Another unit stops the recording, as rule 2.3 says.
7. **An event sheet with no row** is not a valid zero in this corpus: the recording is dropped ("event list empty"). The sheet
   is an export of the scoring program, and an empty export cannot be told from a night that was not scored. This narrows
   rule 1.4 for iSLEEPS only. Rejected: counting it as an index of zero.
8. **Duplicates.** The second release is the base. Two recordings of one release with the same fingerprint: if their counted
   events are the same (names and times), the one with the lower number is kept; if not, both are dropped ("one signal, two
   scorings"). A first-release recording is added only if no second-release signal file has its fingerprint. For the
   first-release recordings that are in the second release, the pooled count of recordings whose counted events differ between
   the two releases is reported.
9. **Guard 4.2 for iSLEEPS, in numbers.** The index tool of the Tepna project places an event by the stage cell of its own row;
   this loader places it by time. On the first release, among the recordings where both give an index: if more than 10 % differ
   by more than 0.5 events per hour, or if any recording differs by more than 2 events per hour, the work stops until the cause
   is found.
10. **Table.** The iSLEEPS rows go in their own table with the same columns as the first table. One writer, as in rule 4.6.
