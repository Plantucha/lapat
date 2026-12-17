# Note 4: amendments A4 and A5, the rules for APSAA and for PSG-IPA

Written 15 December 2026, before this work computed any index of a recording of these two corpora and before any estimator
was scored. Author: Michal Planicka.

APSAA is the Audio-Polygraphy Dataset for Sleep Apnea Analysis. PSG-IPA is the PSG Inter-scorer and Intra-scorer
Performance Assessment set; only its breathing subset is read here.

What was read for it: the makers' description files; pooled counts of names and forms only: file-name forms, header lines,
the number of recordings that hold each event name, time and number formats, row forms, signal headers, the pooled value
range of the oximetry and pulse files, the sample rate against the audio length, and whether the stage rows of one recording
are the same in the files of all scorers. The first lines of one annotation file of each form were seen. No event count of a
recording and no index.

## What the counts showed

**APSAA.** 32 recordings, each a folder with one audio file, seven signal files and one annotation file. Every annotation file
has the header `Event_Name,Start_Time,Duration`. Event names: `Hypopnea`, `Obstructive Apnea`, `Desaturation` and `Snore` in
all 32 recordings, `No Effort` in 28, `Mixed Apnea` in 26, `Central Apnea` in 24. Every start time has the form `hh:mm:ss`;
the rows of a file are in time order and no row lies after the end of the audio, so the time is an offset from the recording
start. The oximetry and pulse files hold one whole number per line, 3 per second (the makers' rate table; the same against
the audio length in all 32). The value 0 fills at most 7 % of an oximetry file and 10 % of a pulse file. The recordings are
6.1 to 8.1 h long. There is no sleep staging.

**PSG-IPA, breathing subset.** 5 recordings. Each has 12 manual scorings (scorers 1 to 12), 12 scorings where the same
scorers corrected an automatic scoring, and one automatic scoring. Every annotation row has six cells: date, time, onset in
seconds from the recording start, length, name, linked channel. Names in the files of the scorers: the stage names
`Sleep stage W`, `N1`, `N2`, `N3`, `R`; `Hypopnea`, `Obstructive apnea`, `Central apnea`, `Mixed apnea`, `Central hypopnea`,
`RERA`, `EEG arousal`, `Limb movement`, `Lights off`, `Lights on`. Stage rows are 30 s long, start at onset 0 and have no
gap. The stage rows of a recording are the same in all 12 manual files; in the corrected files they are the same in 4
recordings and of two kinds in 1. The signal files carry `SaO2` (unit %, 4 per second) and no pulse-rate channel.

## A4. APSAA

1. **A recording** is a folder with the annotation file, the oximetry file and the pulse file. The audio and the other signal
   files are not read.
2. **Events counted:** `Obstructive Apnea`, `Central Apnea`, `Mixed Apnea`, `Hypopnea`. Not counted: `Desaturation`, `Snore`,
   `No Effort` (a mark on the effort channels, not a breathing event of its own). Any other name, another header line, or a
   row that does not have three cells stops the recording.
3. **Event time.** The start time is the offset from the recording start, in whole seconds. A start time at or after the end
   of the oximetry series stops the recording. The length cell is not used for the index; the pooled count of counted events
   shorter than 10 s is reported.
4. **Reference.** There is no staging, so there is no primary reference. The secondary reference of rule 1.2, with the
   support rule of A1.6, is the only one. APSAA figures are never pooled with a per-sleep-hour index.
5. **Signals.** The rate table of the archive must give 3 per second for the oximetry and for the pulse file; another value
   stops the corpus. The first line of a file is `Signal`; each further line is one number; another form stops the recording.
   The median of each whole second is taken first, then the range rule (A2.2). Values after the last whole second are
   dropped. The value 0 is a dropout and falls to the range rule. The recording length is the length of the oximetry series.
6. **An annotation file with no row** is not a valid zero, for the reason of A3.7: the recording is dropped ("event list
   empty"). A file with rows and no counted row is a valid zero.
7. **Use.** Test-only, as the first text says: the terms of the record conflict (an open licence tag, and a description that
   limits use). No coefficient is fitted on APSAA. The files give no age; the makers' paper is the source for the age range,
   and it is read before an APSAA figure is reported in the study.
8. **Known properties.** Home-type polygraphy scored by hand; the hypopnoea criterion is not stated in the files. The index is
   per hour of valid oximetry, which is lower than an index per hour of sleep for the same night.

## A5. PSG-IPA, breathing subset

1. **A scoring** is one annotation text file of a scorer; its recording is the signal file of the same number. The manual
   scorings and the corrected scorings are read and kept apart. The automatic scoring is not read: the question is the
   spread between human scorers.
2. **Events counted:** `Hypopnea`, `Obstructive apnea`, `Central apnea`, `Mixed apnea`, `Central hypopnea`. Not counted:
   `RERA`, `EEG arousal`, `Limb movement`, `Lights off`, `Lights on`. Any other name stops the scoring.
3. **Stages.** `Sleep stage N1`, `N2`, `N3` and `R` are sleep; `Sleep stage W` is wake. Any other stage name stops the
   scoring. Each scoring uses the stage rows of its own file. A stage row that is not 30 s long, a first stage row that is not
   at onset 0, or a step other than 30 s stops the scoring. The lights marks are not used.
4. **An event is placed by its onset** (the third cell) in the epoch that holds it. An event outside the staged time stops
   the scoring.
5. **Oximetry.** `SaO2` with unit %, read as rule 2 says, on the time axis of the signal file; the series is cut or filled
   with missing values to the staged time. There is no pulse series.
6. **Both references** are computed for each scoring, with the floors of rule 1.4.
7. **What is reported**, for the manual scorings and, apart, for the corrected scorings, each for the primary and for the
   secondary reference. Within a recording: the range (highest minus lowest index of its scorers), the range as a share of the
   median index, and the standard deviation. Over the 5 recordings: the median and the highest of these ranges, the root mean
   square of the standard deviations, the number of recordings whose scorers do not all give the same severity band, and the
   share of scorer pairs of one recording that give the same band. No figure of one recording is reported with its name.
8. **Use.** Not in the fit and not a test. The figures say how much of an estimator's error can come from the reference
   itself. Five recordings: a context figure with no confidence interval.
9. **A scoring that stops** is counted under its reason; the measures of its recording use the other scorings, and the
   number of scorings behind each measure is stated.

## Tables and guards

Each corpus has its own table and one writer (rule 4.6). The APSAA table has the columns of the first table. The PSG-IPA table
has one row per scoring, with two more columns: the kind of the scoring and the scorer number. Guard 4.1 holds for both: a
known-answer test on synthetic files, built by a writer that shares no code with the reader, passes before a real file is
read for an index. Neither corpus has a second, independent derivation of its index; guard 4.2 does not apply.
