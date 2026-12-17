# Pre-statement: the reference index and the oximetry input of the apnoea-severity study

Written 15 December 2026. Author: Michal Planicka.

## What this text fixes, and what its stamps prove

The study estimates the apnoea-hypopnoea index and its severity band from a 1 Hz oximetry and pulse-rate recording. This text
fixes how the reference index and the oximetry input are read from each open corpus. It does not fix the estimators.

The order of the work, said plainly:

- Sections 1 to 4 were written before any loader existed and before any index of a real recording was computed.
- Amendments A1 and A2 (sections 4a and 4b) were written the same day, each before any index of a real recording was computed.
- The reference table of two corpora (UCD and PSG-Audio) was then written, on 15 December 2026 from 17:18 to 19:31 (UTC).
- This text was stamped after that. Its stamps prove that the text existed before any estimator was scored against the table.
  The order of the text and the table before the stamp rests on the word of the author. Note 1 gives the pooled outcome of
  the table.

What was read before sections 1 to 4: file headers and the oximetry channel, with no label; the first 8 lines of one UCD event
file; a pooled count of tag names, event type names and events in the PSG-Audio annotation files; the papers of the makers. No
index of a recording, no event count of a recording, no score.

UCD is the St. Vincent's University Hospital / University College Dublin Sleep Apnea Database.

## 1. The reference index (all corpora)

1. **Primary reference:** (apnoeas of every kind + hypopnoeas whose start lies in a scored sleep epoch) / hours of scored sleep. This is each maker's own definition (events over total sleep time).
2. **Secondary reference:** all such events / hours of recording with a valid oximetry signal. It is the only reference for sets with no staging.
3. **Sleep** is an epoch staged N1, N2, N3 (or the older stages 1 to 4) or REM. An epoch marked artifact, unknown, indeterminate or unscored is neither sleep nor wake: it leaves the denominator, and an event that starts in it is not counted. Absent scoring is absence, never zero.
4. **A recording is used** if it has at least 2 h of scored sleep (primary) or 2 h of recording (secondary), at least 2 h of valid oximetry, and a readable event list. Each dropped recording is counted under one named reason. A recording with zero events and a readable event list is a valid zero.
5. **Severity bands:** under 5, 5 to under 15, 15 to under 30, 30 and over.
6. **No hypopnoea re-scoring.** The makers' events are taken as scored. Each corpus's hypopnoea criterion is a recorded property of the corpus (section 3), not something this work changes. The primary analysis leaves one corpus out at a time, so a rule difference shows as a per-corpus offset.

## 2. The oximetry input (all corpora)

1. One value per second: the median of the samples in each second (sets at 3, 4 or 8 Hz); 1 Hz sets as stored. The pulse-rate series the same way.
2. A value outside 50 to 100 % (pulse: 20 to 250 per minute) is missing. Missing is never interpolated by the loader.
3. A channel that carries the oximetry name but another unit or rate (three iSLEEPS files) fails the recording with its own reason.
4. The series starts at the recording start; the clock offset between the signal file and the event list is taken from the files' own start stamps and checked by the known-answer test, never tuned on results.

## 3. Per corpus

| corpus | events counted | sleep time from | variant | known property |
|---|---|---|---|---|
| PSG-Audio | family `Respiratory`, types `ObstructiveApnea`, `CentralApnea`, `MixedApnea`, `Hypopnea`, `ObstructiveHypopnea`. Not `PeriodicRespiration`, not `RERA`, nothing from another family. | the adult stage list under the user staging element | newest release, plain annotation files primary; the "clean" files as one sensitivity read | split-night: only the diagnostic part, about 4 h; mostly severe. Each file's own event-filter settings (hypopnoea confirmation, minimum drop, events in wake) are counted pooled and reported. |
| iSLEEPS | the `Flow Events` sheet: every row whose name is an apnoea or a hypopnoea | the stage column, with the sleep set of the index tool of the Tepna project | second release as the base; a first-release recording is added only if no second-release recording has its data fingerprint | hypopnoea criterion unpublished. The loader must reproduce the derived index of the Tepna tool on the first release (pooled agreement, stated before the fit). |
| UCD | the six types in the event list: obstructive, central and mixed apnoea; obstructive, central and mixed hypopnoea. Periodic breathing is not an event. | the stage file (30 s epochs; wake, REM, stages 1 to 4; artifact and indeterminate as in rule 1.3) | one | scored 2002 to 2004 under older criteria; oximetry header scale 0 to 97 is a declaration, not a cap |
| Shenzhen set (if fetched) | events of types obstructive, central, mixed apnoea and hypopnoea | recording length minus the awake intervals | one | all diagnosed cases; criterion not stated |
| APSAA | apnoea and hypopnoea events | none: secondary reference only | one | **test-only**; never in a fit |
| PSG-IPA | each scorer's apnoeas and hypopnoeas | each scorer's stages if present, else secondary reference | per scorer | not in the fit and not a test: gives the spread between human scorers on one night. No pulse channel. |

A type name not in this table that appears in a file stops the loader for that corpus until the table is amended in writing (dated, before any score).

## 4. Guards

1. **Known-answer test first.** For each corpus form, a synthetic file with planted events and stages, built by a writer that does not share code with the reader. The loader runs on real data only after it returns the planted index exactly, including an event in wake, an event in an artifact epoch, a gap, and a zero-event recording.
2. **Two independent derivations where one exists.** iSLEEPS: against the Tepna tool. PSG-Audio: the pooled share of recordings whose band differs between the primary and secondary reference is compared with the makers' published figure (8 of 212 in their paper); a large disagreement stops the work.
3. **Counts with their population.** Every table states how many recordings entered, how many were dropped and why.
4. **No record id** in any output, log line or file name that leaves the machine; pooled figures only.
5. **Nothing is tuned on the reference.** The loader has no free parameter that is set after seeing an index. The 2 h floors and the 50 to 100 % range are fixed here.
6. **One writer of the reference table.** The loader writes one table (corpus, hashed id, both references, sleep hours, valid oximetry hours, drop reason). Every later step reads that table; nothing derives an index again.

## 4a. Amendment A1 (15 December 2026; before any index of a real recording)

What was read for it: a pooled count of names and forms only: setting names and values, stage type names per staging subtree, UCD row forms, type names and stage codes. No event count of a recording and no index.

1. **UCD, two more row types.** The event lists hold `PB` rows (periodic breathing, already excluded) and `POSSIBLE` rows (19 in the corpus). A `POSSIBLE` row is the scorer's own mark of an uncertain event; it is not counted. Rejected: counting it as a hypopnoea (the scorer did not call it one).
2. **UCD, stage codes.** 0 is wake; 1 (REM) and 2 to 5 (stages 1 to 4) are sleep; 6 (artifact), 7 (indeterminate) and 8 (not in the makers' code list; 15 epochs in the corpus) are unscored under rule 1.3. Any other code stops the loader.
3. **UCD, event time.** Event rows carry a clock time. The offset is (clock time minus the start time in the signal header) modulo 24 h; an offset past the end of the recording stops the loader.
4. **PSG-Audio, stages.** Only the user staging is read. Its type names are `Wake`, `NonREM1`, `NonREM2`, `NonREM3`, `REM` (the last four are sleep) and `NotScored` (unscored). Stage changes are taken at their own times, not moved to a 30 s grid. Time before the first stage change is unscored. The machine staging is never read.
5. **PSG-Audio, recorded property.** All 287 annotation files of the newest release carry the same scoring settings: hypopnoeas confirmed by a desaturation and/or an arousal, minimum relative drop 3, events in wake not kept, minimum event length 10 s. This is the 3 %-or-arousal rule, the same as the primary reference of the study.
6. **Secondary reference, support.** An event counts in the secondary reference only if the second of its start has a valid oximetry value. Numerator and denominator then cover the same time.

## 4b. Amendment A2 (15 December 2026; before any index of a real recording)

What was read for it: a pooled count of signal headers only: channel names, units, rates, scales, files per recording. No sample value.

1. **Channels.** UCD: `SpO2` (unit %, 8 per second) and `Pulse` (unit 1/min, 8 per second). PSG-Audio: `SpO2` (unit %, 1 per second) and `PulseRate` (no unit text, 1 per second). Another unit, a rate that is not a whole number per second, or the name twice stops the recording.
2. **Order of the two steps.** The median of each second is taken first, then the range rule. A second whose median is a dropout value is missing.
3. **PSG-Audio, file parts.** A recording is 1 to 10 signal files. They are placed by their own start stamps; time between parts is missing; overlapping parts stop the recording. Files with the ending `bad` (6 in the release) are not read. The series is put on the time axis of the scoring file: the shift is (scoring start minus first signal start), rounded to a whole second; a shift of more than 600 s stops the recording. If one part has no pulse channel, the recording has no pulse series.
4. **Pulse is not a gate.** A recording with valid oximetry and no usable pulse stays in the table; its pulse hours are recorded.
5. **Guard 4.2 in numbers.** The makers report 8 band changes in 212 recordings (3.8 %). If the share of used PSG-Audio recordings whose band differs between the primary and the secondary reference is more than three times that (over 11.3 %), the work stops until the cause is found.
6. **Table columns.** corpus, hashed id (keyed hash; key and id map stay on the machine), all events, events in sleep, events on valid oximetry, sleep hours, scored hours, recording hours, valid oximetry hours, valid pulse hours, file count, gap count, clock shift, primary index, secondary index, drop reason. An index is absent, not zero, when its floor of 2 h is not met.

## 5. Not decided here

The estimator arms, the fit, the folds and the blind read: those go in the study pre-statement, written after the reference table exists and before any estimator is scored against it.
