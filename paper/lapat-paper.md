<!-- Copyright 2026 Michal Planicka. SPDX-License-Identifier: CC-BY-4.0 -->
# Lapat: apnoea severity from one-hertz oximetry. Open-data fit, blind test

Michal Planicka (ORCID 0009-0008-3501-3596), Tepna project

*Lapat is the name of this study and of its estimator. "Lapat po dechu" is Czech for "to gasp for breath".*

Private draft of 17 December 2026. Not published; no DOI yet.

## Summary in plain words

A finger or ring oximeter stores blood oxygen and pulse rate once each second through the night. In sleep apnoea the
oxygen value dips again and again. Counting the dips gives a rough figure for how severe the apnoea is. I asked two
things. Can a short formula, fitted only on recordings that anyone may download, rank nights by severity better than
the plain dip count? And does a corrected constant on the dip count come closer to the laboratory figure than the
estimate my own software printed up to now?

I fixed the questions, the formulas and the tests in a time-stamped text before any formula was scored. The formulas
were fitted on 405 open recordings from three sleep laboratories. A separate scoring session, which fitted nothing,
then ran them once on 14,388 recordings of four research cohorts that the fit never saw.

The formula did not rank the nights better than the plain dip count; it ranked them a little worse. The dip count with
a corrected constant came closer to the laboratory figure than the estimate my software printed: its median error was
4.42 events per hour, against 8.90. By the rule that was fixed beforehand, the corrected dip count is the estimator I
recommend, and the formula is reported as a negative result.

On the open recordings, the estimate my software printed read far too low, and a filter in it, made to remove sensor
artifacts of a ring oximeter, removed real dips of severe patients and made the ranking worse. On the research
cohorts of the blind read the filter did not have that effect.

## Terms used in this paper

- **Index.** The apnoea-hypopnoea index: scored apnoeas and hypopnoeas per hour of sleep, from a laboratory sleep
  study. The reference of this paper.
- **Bands.** Under 5 per hour; 5 to under 15; 15 to under 30; 30 and over.
- **Dip.** A fall of the oxygen saturation of at least 3 (or 4) points under a running baseline that lasts at least
  10 measured seconds. **Dip rate:** dips per hour of measured oximetry.
- **Gate.** The artifact filter of the shipped detector: it removes a dip whose value falls more than 1.5 points in
  one second near its start, or during which the pulse is lost.
- **Arm.** One estimator of the index. The arms were fixed before any of them was scored (section 3.3).
- **Shipped estimate.** What the Tepna application printed before this study: the 4 % dip rate, with the gate, times
  1.1.
- **Fit side, out of fold.** Scores on the open recordings: each set scored by formulas fitted on the other sets.
  These figures guided one decision and are not estimates of performance.
- **Blind.** Scores on cohorts that no fit saw, made once by a separate scoring session. These are the estimates.
- **Pre-statement.** A text that fixes questions, arms and tests, time-stamped by two authorities and anchored in a
  public block chain before the work it binds.

## Abstract

*Background.* Overnight oximetry at one value per second is the cheapest signal that carries the severity of sleep
apnoea. Strong estimators of the apnoea-hypopnoea index from oximetry exist, but the recent ones are networks fitted
on cohorts whose data-use agreements bar redistribution, and they are often tested on recordings of the same cohorts.
A printed formula, fitted on freely licensed data and tested once on cohorts that the fit never saw, was not found in
the literature I read.

*Methods.* All arms, terms, tests and decision rules were fixed in a time-stamped pre-statement before any estimator
was scored. The dip detector is a port of the detector of an open application, proven equal to it on every stored
series. Two fitted arms were tested: a refitted dip count (one term), and a formula of four terms (3 % dip rate,
hypoxic burden, delta index, time under 90 %), both by least squares on a log scale with each open set at equal
weight. The fit side was three open sets (405 recordings, three sites), scored leave-one-set-out. The frozen formulas
were then read once, by a scoring session that fitted nothing, on 14,388 recordings (10,601 persons) of four
restricted research cohorts. Two primary tests, each at a 97.5 % interval from a bootstrap over persons within
cohort: Q1, the rank correlation of the four-term formula against that of the plain 3 % dip rate; Q2, the median
absolute error of the shipped estimate against that of the refitted dip count.

*Results.* Q1: the rank correlation of the four-term formula minus that of the plain 3 % dip rate was -0.005 (-0.008 to -0.002);
the answer is no, and the formula is reported as a negative result. Q2: the median absolute error of the shipped
estimate minus that of the refitted dip count was 4.48 (4.22 to 4.72) per hour; the answer is yes. The fixed rule
recommends the refitted dip count. With a reference of 30 or over (3,044 recordings) its bias was -8.35 per hour,
against -15.68 for the plain dip rate and -27.42 for the shipped estimate. Against an index under the 4 % rule the
refitted dip count read high (pooled bias 7.84). On the fit side the shipped estimate read low (pooled bias -33.74 per hour), and its artifact gate
lowered the rank correlation of the 3 % dip rate by 0.243 (95 % interval 0.172 to 0.325).

*Conclusions.* On four research studies that no fit saw, a formula of four oximetry terms fitted on open data did not
rank apnoea severity better than a plain count of 3 % dips. A dip count with a refitted constant had about half the
median error of the estimate that the application printed (4.42 against 8.90 per hour) and is the recommended
estimator. It reads high in persons with little apnoea and low in severe apnoea, and it estimates the index of one
scoring rule: a band for one night, not a diagnosis.

## 1. Introduction

The apnoea-hypopnoea index needs a laboratory sleep study with airflow, effort and an electroencephalogram. An
oximeter is far simpler, and dips of the oxygen saturation follow most respiratory events. A dip count per hour has
been used as a stand-in for the index for decades.

Three kinds of estimator are published. The first is the plain dip count, long used as a low-cost test and long
disputed for its limits [16]; its accuracy depends on the device and the dip rule. In a clinic sample of 475 adults the dip index of a wrist device reached an intraclass correlation
of 0.71 with the index [11]. The 4 % dip index of a finger oximeter, against a home sleep test of the same night in
478 adults, found an index above 15 with an area under the curve of 0.986 [12].
The second is the formula: Magalang and colleagues combined the delta index, dip counts at several depths and time
under thresholds, fitted on 224 recordings and tested on two further samples, one of another centre; the combination
explained more variance than the delta index alone (r² 0.70 against 0.60) [1]. A review of oximetry indices finds
that only a small subset of them adds information that the others do not carry [14], and a recent classifier on four
summary numbers (dip index, hypoxic burden, minimum saturation, time under 90 %) agrees on nearly the same subset
[7]. The third kind is the network on the raw series, fitted on ten thousand recordings or more: on the
saturation alone [2, 9], or on the saturation with a belt that measures breathing movement [6]. Other networks read
the pulse wave, together with the saturation [3] or with one saturation feature added [10]. A small network of this kind, fitted on 398 recordings of adults,
told apnoeas from hypopnoeas and reached an intraclass correlation of 0.85 with the laboratory index [4].
A meta-analysis of 25 studies of fitted oximetry models reports
pooled sensitivity 91 % and specificity 88 %, and asks for prospective external validation [8].

The large networks were fitted on the research cohorts of the sleep data archives. Those cohorts cannot be
redistributed, a model fitted on them carries the terms of their agreements, and a test of such a model on the same
cohorts is not a test on unseen people. This leaves a narrow open place, and this paper takes it: a formula that can
be printed in one line, fitted on freely licensed recordings only, with every choice fixed and time-stamped before a
score, and read once on the large cohorts by a party that did not fit. I did not expect it to beat the networks and
do not compare with them: their training sets overlap the blind pool of this study (section 3.6).

The size of any gain was expected to be small. In the formula work the gain over one index was a tenth of the
variance [1]; in children a network gained 0.05 to 0.10 in band kappa over the 3 % dip index [5]. A "no" to either
question of this study is a result, and the pre-statement said so.

A second motive is practical. The open application of the Tepna project [T1] printed an index estimate that was a 4 % dip
rate times a constant. This study measures how far that estimate is from the reference and fixes, by a rule written
beforehand, what replaces it.

### 1.1 Relation to my earlier work

The sleep-time arms of this study use the closed-form oximeter stager of Klimbat [K1, K2] unchanged. That
stager was fitted on two of the three open sets used here; every figure that this touches carries a mark (section
4.5), and the stager takes no part in the blind read.

## 2. Data and licences

### 2.1 Open sets (fit side)

| set | recordings with a primary reference | bands (under 5 / 5 to 15 / 15 to 30 / 30 and over) | licence | role |
|---|---|---|---|---|
| St. Vincent's University Hospital / University College Dublin Sleep Apnea Database (UCD) [D1] | 25 | 2 / 10 / 6 / 7 | ODC-By 1.0 | fit, one fold |
| iSLEEPS, first and second release [D2, D3] | 95 | 14 / 17 / 26 / 38 | CC BY 4.0 | fit, one fold |
| PSG-Audio [D4] | 285 | 3 / 7 / 32 / 243 | CC BY 4.0 | fit, one fold |

The fit side holds 405 recordings from three sites. It is severe: 288 of the 405 have an index of 30 or over, and
285 of the 405 come from one set. PSG-Audio is a split-night set; only the diagnostic part of each night, about four
hours, is used. The UCD recordings were scored from 2002 to 2004 under older criteria; its 25 persons are 28 to 68
years old, 21 men and 4 women. The reference tables of iSLEEPS and PSG-Audio carry neither age nor sex.

iSLEEPS has two releases that share recordings. The second release is the base; a first-release recording is added
only if no second-release recording has the same data fingerprint.

**Sets left out, and why.** The APSAA set of audio polygraphy recordings [D6] (events and no sleep stages) was
read as a test set against the secondary reference only. Its record carries an open licence field, but its
description limits use to academic purposes with no redistribution, and the age range of its subjects is not
published. I report no figure of it. One further open set was considered as a fourth fold and was not fetched. One
set whose only data file is a serialised program object was not opened, for safety. PSG-IPA [D5] (CC BY 4.0), a
small set in which twelve scorers scored each recording, was kept for the spread between human scorers only: no
estimator is scored on it, and that spread is not tabled in this paper.

### 2.2 The reference index

The reference rules were fixed in their own pre-statement, stamped before any estimator was scored [P1].

- **Primary reference:** apnoeas of every kind and hypopnoeas whose start lies in a scored sleep epoch, divided by
  the hours of scored sleep.
- **Secondary reference:** all such events divided by the hours of recording with a valid oximetry value. It is the
  only reference where a set has no staging.
- An epoch marked artifact, unknown or unscored is neither sleep nor wake: it leaves the denominator, and an event
  that starts in it is not counted.
- A recording is used with at least 2 h of scored sleep, at least 2 h of valid oximetry and a readable event list.
  A recording with a readable event list and no event is a valid zero.
- **No event is scored again.** The makers' events are taken as scored. The hypopnoea rule is therefore a property
  of each set: PSG-Audio states the 3 %-or-arousal rule in every annotation file; UCD is scored under the criteria
  of its time; iSLEEPS does not publish its rule. A rule difference shows as an offset of one set in the
  leave-one-set-out tables, and section 6 names it as a limit.

Each loader had to return a planted index exactly on synthetic files, built by a writer that shares no code with the
reader, before it ran on real files. For iSLEEPS the loader had to agree with an independent derivation of the
index; for PSG-Audio the share of recordings whose band differs between the two references was compared with the
makers' published share.

**A check against the makers' own table (UCD).** After the fit side was read, the UCD reference was set beside the
index in the makers' subject table, under a note stamped before that table was read [P4]. The outcome, by the rule
of the note, was "does not agree": 15 of the 25 pairs were within 1.0 per hour, and the rule asked for 23. The fixed
lines of the check show why. The makers' index is close to *all* counted events over the hours of sleep (23 of 25
within 1.0, median difference 0.04); the reference of this study counts only events that start in scored sleep. The
hours agreed in every recording. So the reference of this study is lower than the makers' index on UCD, by a median
of 0.94 per hour, and the band differs in 3 of the 25 recordings. Two pairs are not explained by the fixed lines.
Nothing was changed after this check: the note had fixed that beforehand.

### 2.3 Blind cohorts

The blind side is four restricted research studies of the National Sleep Research Resource, in six cohorts [P3]:

| study (stratum) | cohort | signal files | recordings that entered |
|---|---|---|---|
| Sleep Heart Health Study | visit 1 | 5,136 | 5,136 |
| Sleep Heart Health Study | visit 2 | 2,651 | 2,651 |
| Multi-Ethnic Study of Atherosclerosis | sleep examination | 2,056 | 2,056 |
| Cleveland Family Study | visit 5 | 730 | 612 |
| Osteoporotic Fractures in Men Study | sleep visit 1 | 2,907 | 2,907 |
| Osteoporotic Fractures in Men Study | sleep visit 2 | 1,026 | 1,026 |

- **Reference.** Primary: the cohort's stored index under the 3 %-or-arousal rule, per hour of sleep. Secondary: the
  index under the 4 % rule. Five cohorts carry both as harmonised variables of the archive. The second visit of the
  fractures study has no harmonised file; its own two variables are the nearest stored equals and not the same
  definition, and the per-cohort tables show that cohort apart. No index is computed again by this study.
- **Who enters.** Adults (18 and over); a stored series; at least 2 h of measured oximetry after the whole-percent
  rule. No recording is left out for its reference, its estimate or a quality score. The family study is the only
  cohort with persons under 18; they are left out and counted.
- **The unit.** A stratum is one whole study. A person with two visits is drawn with both recordings. In the family
  study the unit is the family, because its members are not independent.
- **Terms.** The family study has non-commercial terms: it enters the tables as the others do, and no data of it
  are shipped. This repository holds figures only, of the pool and of whole cohorts.

The recordings come from the National Sleep Research Resource [N0]. Each study is cited by the paper and the data
record that the archive names: the Sleep Heart Health Study [N1], the Multi-Ethnic Study of Atherosclerosis [N2],
the sleep study of the Osteoporotic Fractures in Men Study [N3] and the Cleveland Family Study [N4]. The
Acknowledgements give the text that each study asks for, word for word.

No open set is on the blind side. The study text had planned for blind open sets; the two candidates give no
reference of the kind above together with a one-hertz series, and the pre-statement of the read left them out
before any read. **One study is not blind for the plain dip count.** Two earlier reads of the Tepna project set a dip rate beside a
scored index on the Sleep Heart Health Study, and their pooled figures are public: one of the 4 % dip rate on visit
1, and a refit on visits 1 and 2 that used, among others, the two indices that are the references here. So that
study is not blind for the plain 3 % dip rate against the primary reference. No fitted arm of this study was fitted
or chosen on it, and the three other studies have no earlier read of a dip count beside an index. The read
therefore repeats the two primary tests with each
stratum left out in turn (descriptive; section 4.3).

## 3. Methods

### 3.1 Input

One value each second: oxygen saturation and pulse rate. Sets stored at a higher rate are reduced by the median of
each second. Most laboratory values are not whole numbers, and an oximeter of the kind this study is for gives whole
percent; so each saturation value is rounded to whole percent before any estimator (a half goes up), and a value
under 50 or over 100 is missing. A pulse value outside 30 to 220 per minute is missing. Nothing is interpolated. The
estimators see no stage, no event and no set name.

### 3.2 The dip detector, and its equality with the shipped code

All dip counts come from one detector: a port of the detector of the Tepna application [T1] into the study code. The
baseline at a second is the 90th centile of the 300 s before it; a dip opens at baseline minus 3 (or 4) points and
closes when the value rises above that level; it counts with at least 10 measured seconds.

Before any score, the port had to equal the shipped functions on synthetic series and on each of the 443 stored
series: the same baseline at every second, the same events, the same counts with and without the gate, the same
published rates. The check reads no reference, pins the hashes of the application's source files, holds a list of
deliberately faulty ports that must each be reported as different, and ends with a failure at the first difference.
What the equality does not cover (the terms of section 3.4, which have no counterpart in the application) is covered
by known-answer tests and their own lists of planted faults.

The port is not the whole night routine of the application: it does not trim warm-up rows or clean the pulse series
of a ring oximeter's file. Measured without a reference, the port and the night routine gave the same shipped
estimate on 438 of the 443 stored series (largest difference 0.5 per hour; no band changed).

### 3.3 Arms

| arm | estimate | fitted |
|---|---|---|
| A0 | the shipped estimate: 4 % dip rate, with the gate, times 1.1 | no |
| A1-3, A1-4 | the 3 % and the 4 % dip rate, no gate, constant 1 | no |
| A1-3g, A1-4g | the same rates with the gate | no |
| A2a | refitted dip count: the 3 % dip rate (no gate) and an intercept | yes |
| A2b | four terms and an intercept: 3 % dip rate, hypoxic burden, delta index, time under 90 % | yes |
| A2a-g, A2b-g | A2a and A2b with the gated rate and the gated burden | yes; secondary |
| A2c | A2b plus the rate of pulse-rate rises | yes; secondary |
| A1-3S, A2b-S | the 3 % dip count, and A2b, per hour of estimated sleep | secondary; fit side only |

**Why the form without the gate is primary.** This was decided from counts that read no reference. On the stored
whole-percent series the gate removed 36 % of the 3 % dips and 46 % of the 4 % dips in two of the sets, nearly all
by its fall rule, and more than half of the 3 % dips in 54 of 310 recordings. A rule that removes events by how fast
a person desaturates can bend an estimate most where the disease is worst. Each dip-based arm therefore runs in two
forms, and the difference between them is reported.

A small network was in the first plan of the study. The literature pass removed it before the pre-statement: the
published networks are fitted on two orders of magnitude more recordings.

### 3.4 Terms

All per hour of measured oximetry; none has a parameter that was set after a score.

1. **Dip rate**, as in section 3.2, published with one decimal.
2. **Hypoxic burden.** The sum, over the seconds of the 3 % dips, of the event baseline minus the value where that
   is above zero; in percent-minutes per measured hour. This is a simple form on the dips of this detector; it is
   not the burden of the outcome studies, which is the area under the saturation curve of each scored respiratory
   event, from the baseline before the event [13, 15].
3. **Delta index.** The mean absolute difference between the means of neighbouring 12 s blocks [1].
4. **Time under 90 %.** Percent of the measured seconds with a value under 90.
5. **Pulse-rate rises (A2c only).** A rise of the 5 s median pulse of at least 6 per minute above the median of the
   120 s before it, lasting at least 3 s; per hour of measured pulse.

### 3.5 Fit

Target: log(1 + reference). Terms: log(1 + term). Ordinary least squares with an intercept; the estimate is
exp(fitted value) minus 1 and never under zero. Each recording of a set has the same weight and each set has the
same total weight, so that the largest set does not own the fit. No selection of terms, no penalty, no tuning: the
table of section 3.3 is the complete list of what was tried.

**Leave one set out.** Each set is scored by formulas fitted on the other two. One decision was taken on the fit
side, by a rule fixed beforehand: PSG-Audio, severe and from one site, would be dropped from the final fit only if
keeping it made the median absolute error of A2b worse on *both* other sets, with the lower limit of the 95 %
interval above zero. After that decision each fitted arm was fitted once on all kept sets. Those files were frozen;
their hashes are written into the stamped pre-statement of the blind read [P3]. Nothing was refitted afterwards.

### 3.6 Protocol

1. Reference rules stamped [P1]; reference tables written.
2. Study pre-statement stamped after five outside review rounds of text and code [P2]. Up to that stamp nothing was
   fitted or scored on real data.
3. One fit-side run. The runner checks the stamps of the text and the hashes of its inputs, writes a marker before
   it parses a reference, and refuses a second start. Result text stamped [P2r].
4. Pre-statement of the blind read stamped [P3], with the hashes of the frozen formulas, the reference column of
   each cohort, and the code of the read. The runner of the read refuses to start unless the stamps of that text
   verify and the code and the formula files have the hashes that the text names.
5. One blind read by the scoring session. The author fitted the formulas and never loaded an index of a restricted
   cohort; the scoring session ran the code of the study from a clean checkout and fitted nothing. The author saw pooled
   figures only.

No published network is scored on the blind pool: their training sets overlap it.

### 3.7 Statistics

Measures for each arm, per set and pooled: Spearman rank correlation; mean bias (estimate minus reference) and
limits of agreement; median absolute error; agreement of the four bands (kappa with linear weights); sensitivity and
specificity at a reference of 15 per hour. A pooled figure is the measure on all recordings together, not a mean of
per-set figures. Intervals are percentile limits of a bootstrap with 2,000 resamples and a fixed seed, drawn within
each set; a comparison of two arms uses the same resamples for both.

On the fit side the unit is the recording and the level is 95 %. On the blind side the unit is the person (in the
family cohort, the family), drawn within cohort, and each of the two primary tests has a two-sided 97.5 % interval,
so that the two together hold 5 %.

- **Q1.** Spearman of A2b minus Spearman of A1-3, pooled, on the recordings where both arms have an estimate. "Yes"
  if the lower limit is above zero.
- **Q2.** Median absolute error of A0 minus that of A2a, pooled the same way. "Yes" if the lower limit is above
  zero.
- **What is recommended**, by one rule fixed beforehand. If Q1 is yes and the mean bias of A2b on the recordings
  with a reference of 30 or over is not larger in size than that of A1-3: the four-term formula. Else, if Q2 is yes:
  the refitted dip count. Else: a plain dip count is enough, and the constant that the blind data support is named
  but not adopted from one read.

Everything else is descriptive, and nothing is corrected for the number of comparisons.

## 4. Results

### 4.1 Fit side: the one decision

With PSG-Audio on the fit side minus without, the median absolute error of A2b changed by -2.35 per hour (95 %
interval -5.45 to 0.15) on iSLEEPS and by -1.04 (-9.79 to 2.52) on UCD. Neither lower limit is above zero:
PSG-Audio stayed. The final formulas (coefficients on the log scale, intercept first):

| arm | terms | coefficients | recordings |
|---|---|---|---|
| A2a | 3 % dip rate | 0.6433, 0.8761 | 405 |
| A2b | 3 % dip rate, burden, delta index, time under 90 % | 0.6410, 0.8630, -0.0379, 0.6661, -0.2194 | 405 |

Written out, with *d* the 3 % dip rate: A2a = exp(0.6433 + 0.8761 · log(1 + *d*)) − 1.

### 4.2 Fit side: what the open sets show

These figures are out of fold, on open sets, and are not estimates of blind performance.

- **The shipped estimate reads low.** Pooled bias of A0: -33.74 per hour (-35.70 to -31.85); median absolute error
  31.35 (27.94 to 34.23). The plain 3 % dip rate A1-3: bias -14.46 (-15.64 to -13.21); median absolute error 13.33
  (11.73 to 14.63). The pool is mostly severe, so these sizes are sizes of the severe end.
- **The gate costs rank.** The 3 % dip rate with the gate against without: Spearman difference -0.243 (-0.325 to
  -0.172) pooled; -0.363 (-0.483 to -0.262) on PSG-Audio; -0.040 (-0.074 to -0.013) on iSLEEPS; -0.166 (-0.472 to
  0.016) on UCD.
- **The four-term formula against the plain dip rate.** Pooled Spearman difference -0.006 (-0.018 to 0.007);
  difference of the median absolute error -2.84 (-4.67 to -1.03). No gain in rank on the fit side; a smaller error.
- **Less bias, more spread.** On PSG-Audio A2b has a bias of -3.08 (A1-3: -17.09) and wider limits of agreement:
  -51.03 to 44.87 (A1-3: -43.28 to 9.10).
- **The fits do not carry to the oldest set.** On the 25 UCD recordings, formulas fitted on the two other sets read
  high: bias 13.79 (10.14 to 17.63) for A2a and 10.42 (6.73 to 14.31) for A2b, against 1.86 (-0.95 to 4.54) for the
  plain dip rate.
- **Per hour of estimated sleep.** On PSG-Audio, which the stager never saw, the 3 % dip count per hour of estimated
  sleep had a smaller median absolute error than per hour of recording: difference -5.85 (-7.87 to -4.06), 281
  recordings.

**Table F1.** Fit side, out of fold, against the primary reference: the shipped estimate (A0), the plain 3 % dip rate without the gate (A1-3) and with it (A1-3g), the refitted dip count (A2a) and the four-term formula (A2b). An index is in events per hour; a bias is estimate minus reference; in brackets the 95 % interval (bootstrap within set, 2,000 resamples). The limits of agreement are point figures. The cells are copied by script from the stamped result file, which holds all twelve arms, the paired differences and the splits.

| set | arm | n | Spearman | bias | limits of agreement | median absolute error | band kappa |
|---|---|---|---|---|---|---|---|
| iSLEEPS | A0 | 95 | 0.747 (0.626 to 0.836) | -20.27 (-23.77 to -17.15) | -52.10 to 11.57 | 18.02 (12.98 to 22.18) | 0.140 (0.084 to 0.203) |
| iSLEEPS | A1-3 | 95 | 0.838 (0.753 to 0.897) | -10.89 (-13.51 to -8.57) | -34.71 to 12.93 | 9.98 (6.46 to 11.82) | 0.455 (0.340 to 0.557) |
| iSLEEPS | A1-3g | 95 | 0.798 (0.697 to 0.868) | -13.74 (-16.76 to -10.93) | -41.88 to 14.41 | 12.06 (7.40 to 14.73) | 0.345 (0.234 to 0.448) |
| iSLEEPS | A2a | 95 | 0.838 (0.753 to 0.897) | -7.08 (-9.57 to -4.78) | -29.84 to 15.67 | 7.27 (5.30 to 9.94) | 0.544 (0.431 to 0.645) |
| iSLEEPS | A2b | 95 | 0.844 (0.757 to 0.901) | -5.22 (-7.66 to -2.94) | -27.75 to 17.30 | 6.97 (4.41 to 8.48) | 0.646 (0.539 to 0.740) |
| PSG-Audio | A0 | 285 | 0.523 (0.413 to 0.615) | -39.97 (-42.40 to -37.66) | -81.49 to 1.55 | 37.46 (34.49 to 40.10) | 0.069 (0.044 to 0.100) |
| PSG-Audio | A1-3 | 285 | 0.835 (0.780 to 0.877) | -17.09 (-18.62 to -15.53) | -43.28 to 9.10 | 16.06 (13.99 to 17.69) | 0.411 (0.322 to 0.498) |
| PSG-Audio | A1-3g | 285 | 0.472 (0.351 to 0.579) | -32.21 (-34.68 to -29.80) | -74.18 to 9.76 | 26.85 (25.12 to 29.85) | 0.192 (0.132 to 0.255) |
| PSG-Audio | A2a | 285 | 0.835 (0.780 to 0.877) | -16.69 (-18.18 to -15.18) | -42.18 to 8.80 | 15.50 (14.01 to 17.32) | 0.449 (0.358 to 0.541) |
| PSG-Audio | A2b | 285 | 0.829 (0.777 to 0.870) | -3.08 (-5.65 to -0.18) | -51.03 to 44.87 | 12.73 (10.84 to 14.20) | 0.496 (0.407 to 0.580) |
| UCD | A0 | 25 | 0.719 (0.402 to 0.887) | -14.03 (-21.01 to -8.59) | -46.13 to 18.07 | 9.39 (5.78 to 12.56) | 0.165 (0.045 to 0.295) |
| UCD | A1-3 | 25 | 0.906 (0.753 to 0.963) | 1.86 (-0.95 to 4.54) | -12.67 to 16.39 | 5.22 (3.65 to 6.31) | 0.732 (0.530 to 0.889) |
| UCD | A1-3g | 25 | 0.740 (0.446 to 0.898) | -6.95 (-14.22 to -1.53) | -39.56 to 25.65 | 4.20 (1.66 to 9.00) | 0.448 (0.204 to 0.658) |
| UCD | A2a | 25 | 0.906 (0.753 to 0.963) | 13.79 (10.14 to 17.63) | -6.13 to 33.71 | 12.19 (7.07 to 17.54) | 0.504 (0.270 to 0.716) |
| UCD | A2b | 25 | 0.904 (0.754 to 0.963) | 10.42 (6.73 to 14.31) | -9.52 to 30.36 | 7.05 (4.01 to 18.81) | 0.561 (0.332 to 0.766) |
| pooled | A0 | 405 | 0.677 (0.609 to 0.733) | -33.74 (-35.70 to -31.85) | -76.99 to 9.50 | 31.35 (27.94 to 34.23) | 0.154 (0.120 to 0.190) |
| pooled | A1-3 | 405 | 0.869 (0.837 to 0.895) | -14.46 (-15.64 to -13.21) | -41.30 to 12.38 | 13.33 (11.73 to 14.63) | 0.543 (0.482 to 0.601) |
| pooled | A1-3g | 405 | 0.626 (0.541 to 0.699) | -26.32 (-28.27 to -24.42) | -68.88 to 16.25 | 22.54 (19.91 to 24.19) | 0.332 (0.276 to 0.391) |
| pooled | A2a | 405 | 0.841 (0.805 to 0.872) | -12.55 (-13.72 to -11.35) | -41.52 to 16.42 | 13.28 (12.36 to 14.55) | 0.562 (0.497 to 0.626) |
| pooled | A2b | 405 | 0.862 (0.832 to 0.887) | -2.75 (-4.71 to -0.50) | -45.23 to 39.73 | 10.49 (8.79 to 11.99) | 0.620 (0.558 to 0.679) |

![Figure 1](lapat-fig1-scatter.png)

**Figure 1.** Fit side, out of fold: the estimate against the primary reference, for the shipped estimate (A0) and the refitted dip count (A2a). Each point is one recording of an open set (405 recordings; the colour names the set). The line marks equality. The points of each set come from a fit that did not hold that set. These are not estimates of blind performance.

![Figure 2](lapat-fig2-difference.png)

**Figure 2.** The same recordings as a difference plot: the estimate minus the reference, against the mean of the two. The solid line is the pooled bias and the dashed lines are the pooled limits of agreement of table F1. No plot of this kind is made of the blind read: the scoring session gives out figures of the pool and of whole cohorts only.

### 4.3 Blind read: the two primary tests

The table of the scoring session held 15,181 recordings. 793 were left out before any estimate: 118 recordings of
persons under 18, all of the family study, and 675 that have no stored series (668 of them of the first visit of the
Sleep Heart Health Study). No recording fell under the floor of 2 h of measured oximetry. So every signal file of an
adult entered: 14,388 recordings of 10,601 persons. 58 of them, all of the fractures study, have no primary reference;
14,330 recordings of 10,570 persons are in the two tests [P3r].

**Table B1.** The two primary tests of the blind read. The interval is two-sided at 97.5 %, from 2,000 resamples of
persons within study.

| test | recordings | persons | difference (97.5 % interval) | answer |
|---|---|---|---|---|
| Q1: Spearman of the four-term formula (A2b) minus Spearman of the plain 3 % dip rate (A1-3) | 14,330 | 10,570 | -0.005 (-0.008 to -0.002) | no |
| Q2: median absolute error of the shipped estimate (A0) minus that of the refitted dip count (A2a) | 14,330 | 10,570 | 4.48 (4.22 to 4.72) | yes |

**Q1: no.** The whole interval lies under zero: the four-term formula ranked the recordings a little worse than the
plain dip rate. **Q2: yes.** The refitted dip count had the smaller median absolute error. The bias of the severe
band, on the 3,044 recordings of test Q1 with a reference of 30 or over: -10.60 for A2b and -15.68 for A1-3. The bias
condition of the rule holds, and it does not decide, because Q1 is no. **The rule of section 3.7 recommends the
refitted dip count (A2a)**, and the four-term formula is a negative result.

**Table B2.** The two tests with one study left out in turn (descriptive; the rule does not read it).

| study left out | recordings | Q1: difference (97.5 % interval) | Q2: difference (97.5 % interval) | bias condition |
|---|---|---|---|---|
| Cleveland Family Study | 13,718 | -0.004 (-0.007 to -0.001) | 4.69 (4.47 to 4.94) | holds |
| Multi-Ethnic Study of Atherosclerosis | 12,274 | -0.008 (-0.011 to -0.004) | 4.03 (3.77 to 4.25) | holds |
| Osteoporotic Fractures in Men Study | 10,455 | -0.005 (-0.008 to -0.002) | 4.53 (4.26 to 4.83) | holds |
| Sleep Heart Health Study | 6,543 | -0.002 (-0.007 to 0.003) | 4.74 (4.39 to 5.20) | holds |

Each line gives the same two answers. The Sleep Heart Health Study is the largest study and is not blind for the plain
dip rate (section 2.3). Without it the Q1 interval holds zero: on the three studies that no earlier read touched, the
formula ranks neither better nor worse than the plain dip rate. Q2 stays yes in every line.

### 4.4 Blind read: descriptive figures

All of this is descriptive: 95 % intervals from the same resamples, with no correction for the number of comparisons.
The stamped result file holds every table: all ten arms for each cohort, the paired differences, the splits and the
secondary reference [P3r].

- **The shipped estimate reads low.** Pooled bias of A0: -11.88 (-12.09 to -11.68) per hour; median absolute error
  8.90 (8.70 to 9.09); sensitivity at a reference of 15: 0.298 (0.286 to 0.309).
- **The refit moves the bias, not the rank.** A2a is a rising function of the plain 3 % dip rate, so the two rank the
  recordings in the same order. Pooled bias: -4.77 (-4.93 to -4.61) for A1-3, 0.27 (0.12 to 0.41) for A2a. The pooled
  median absolute error of A2a is not smaller than that of the plain dip rate (A2a minus A1-3: 0.12 (0.00 to 0.24)).
  Against the shipped estimate, the plain 3 % dip rate with no constant already has the smaller error (A0 minus A1-3:
  4.60 (4.44 to 4.75)).
- **A2a differs between cohorts.** Its bias runs from -4.62 in the atherosclerosis study to 4.48 in the family study
  (table B3).
- **High at the low end, low at the severe end.** Bias of A2a with a reference under 5 (2,245 recordings): 4.83; from
  5 to under 15: 3.41; of 30 or over (3,044 recordings): -8.35, against -15.68 for the plain dip rate and -27.42 for
  the shipped estimate. At a reference of 15, A2a has a sensitivity of 0.900 (0.893 to 0.907) and a specificity of
  0.748 (0.738 to 0.759); the plain dip rate has 0.718 (0.707 to 0.729) and 0.929 (0.923 to 0.935).
- **The four-term formula.** Besides Q1, its pooled median absolute error differs from that of the plain dip rate by
  0.11 (-0.01 to 0.22), an interval that holds zero. The pulse term (A2c) changes nothing: its rank difference against
  the plain dip rate is that of A2b (-0.005 (-0.008 to -0.002)).
- **The gate.** The 3 % dip rate with the gate against without, pooled: Spearman difference 0.014 (0.011 to 0.016);
  difference of the median absolute error 0.56 (0.47 to 0.64). By cohort the Spearman difference runs from -0.007 (the
  atherosclerosis study) to 0.025 (the family study). The loss of rank of the fit side (section 4.2) is not seen here;
  the larger error is.
- **The gated formula.** Of the ten arms, the secondary arm A2b-g has the largest pooled rank correlation and the
  smallest pooled median absolute error: against the plain dip rate, Spearman difference 0.024 (0.020 to 0.027) and
  error difference -0.57 (-0.67 to -0.47). No rule of the study chooses it (section 5).
- **Against the secondary reference the order turns.** Against the index under the 4 % rule, pooled, the shipped
  estimate has the smallest median absolute error of the ten arms (2.26; bias -4.32), and every fitted arm reads high
  (A2a: bias 7.84, median absolute error 8.34). No arm was refitted to that index.

**Table B3.** Blind read, against the primary reference: the shipped estimate (A0), the plain 3 % dip rate without the gate (A1-3) and with it (A1-3g), the refitted dip count (A2a) and the four-term formula (A2b). SHHS: Sleep Heart Health Study; MESA: Multi-Ethnic Study of Atherosclerosis; CFS: Cleveland Family Study; MrOS: Osteoporotic Fractures in Men Study; the number is the visit. An index is in events per hour; a bias is estimate minus reference; in brackets the 95 % interval (bootstrap of persons within study, 2,000 resamples). The limits of agreement are point figures. Sensitivity and specificity are at a reference of 15 per hour. The cells are copied by script from the stamped result file.

| cohort | arm | n | Spearman | bias | limits of agreement | median absolute error | band kappa | sensitivity | specificity |
|---|---|---|---|---|---|---|---|---|---|
| SHHS 1 | A0 | 5136 | 0.834 (0.824 to 0.844) | -11.23 (-11.53 to -10.96) | -31.59 to 9.12 | 8.48 (8.24 to 8.71) | 0.265 (0.252 to 0.278) | 0.249 (0.230 to 0.266) | 1.000 (1.000 to 1.000) |
| SHHS 1 | A1-3 | 5136 | 0.864 (0.855 to 0.872) | -4.62 (-4.82 to -4.41) | -19.52 to 10.27 | 3.83 (3.69 to 3.96) | 0.609 (0.596 to 0.624) | 0.679 (0.661 to 0.699) | 0.962 (0.955 to 0.969) |
| SHHS 1 | A1-3g | 5136 | 0.863 (0.854 to 0.872) | -6.66 (-6.91 to -6.42) | -24.13 to 10.82 | 4.68 (4.52 to 4.88) | 0.540 (0.526 to 0.555) | 0.572 (0.551 to 0.592) | 0.983 (0.978 to 0.988) |
| SHHS 1 | A2a | 5136 | 0.864 (0.855 to 0.872) | 0.08 (-0.11 to 0.27) | -13.93 to 14.08 | 3.61 (3.48 to 3.71) | 0.651 (0.638 to 0.666) | 0.888 (0.875 to 0.901) | 0.832 (0.818 to 0.845) |
| SHHS 1 | A2b | 5136 | 0.854 (0.845 to 0.862) | -0.48 (-0.70 to -0.28) | -16.04 to 15.07 | 3.78 (3.67 to 3.88) | 0.626 (0.612 to 0.641) | 0.861 (0.847 to 0.876) | 0.839 (0.826 to 0.854) |
| SHHS 2 | A0 | 2651 | 0.839 (0.825 to 0.852) | -10.47 (-10.87 to -10.10) | -30.50 to 9.56 | 7.64 (7.32 to 7.96) | 0.335 (0.316 to 0.354) | 0.324 (0.298 to 0.352) | 0.999 (0.998 to 1.000) |
| SHHS 2 | A1-3 | 2651 | 0.865 (0.852 to 0.877) | -2.94 (-3.25 to -2.65) | -18.28 to 12.41 | 3.44 (3.27 to 3.57) | 0.635 (0.614 to 0.656) | 0.767 (0.744 to 0.791) | 0.898 (0.883 to 0.913) |
| SHHS 2 | A1-3g | 2651 | 0.874 (0.862 to 0.885) | -5.29 (-5.63 to -4.98) | -22.36 to 11.77 | 3.82 (3.60 to 4.08) | 0.604 (0.582 to 0.624) | 0.661 (0.635 to 0.686) | 0.955 (0.944 to 0.966) |
| SHHS 2 | A2a | 2651 | 0.865 (0.852 to 0.877) | 2.25 (1.95 to 2.52) | -12.23 to 16.72 | 4.62 (4.45 to 4.80) | 0.585 (0.564 to 0.605) | 0.943 (0.930 to 0.956) | 0.679 (0.654 to 0.703) |
| SHHS 2 | A2b | 2651 | 0.859 (0.845 to 0.871) | 0.94 (0.63 to 1.25) | -14.93 to 16.81 | 4.37 (4.19 to 4.62) | 0.584 (0.562 to 0.603) | 0.915 (0.900 to 0.931) | 0.735 (0.710 to 0.757) |
| MESA | A0 | 2056 | 0.838 (0.821 to 0.853) | -15.26 (-15.78 to -14.72) | -40.04 to 9.52 | 11.97 (11.48 to 12.61) | 0.246 (0.228 to 0.264) | 0.319 (0.294 to 0.345) | 1.000 (1.000 to 1.000) |
| MESA | A1-3 | 2056 | 0.870 (0.855 to 0.882) | -9.45 (-9.86 to -9.01) | -29.16 to 10.27 | 7.21 (6.74 to 7.62) | 0.508 (0.484 to 0.531) | 0.619 (0.592 to 0.647) | 0.981 (0.971 to 0.989) |
| MESA | A1-3g | 2056 | 0.863 (0.848 to 0.875) | -10.36 (-10.82 to -9.88) | -31.78 to 11.06 | 7.72 (7.31 to 8.02) | 0.474 (0.450 to 0.495) | 0.596 (0.569 to 0.624) | 0.983 (0.974 to 0.991) |
| MESA | A2a | 2056 | 0.870 (0.855 to 0.882) | -4.62 (-5.02 to -4.22) | -23.05 to 13.80 | 4.46 (4.18 to 4.75) | 0.655 (0.632 to 0.676) | 0.799 (0.776 to 0.821) | 0.906 (0.885 to 0.925) |
| MESA | A2b | 2056 | 0.868 (0.854 to 0.881) | -5.13 (-5.56 to -4.71) | -24.33 to 14.06 | 4.52 (4.23 to 4.84) | 0.640 (0.618 to 0.662) | 0.783 (0.760 to 0.806) | 0.912 (0.892 to 0.931) |
| CFS | A0 | 612 | 0.841 (0.809 to 0.867) | -8.46 (-9.78 to -7.32) | -32.90 to 15.99 | 4.24 (3.48 to 5.24) | 0.446 (0.400 to 0.487) | 0.337 (0.268 to 0.403) | 0.995 (0.988 to 1.000) |
| CFS | A1-3 | 612 | 0.846 (0.815 to 0.872) | -0.26 (-1.24 to 0.61) | -18.27 to 17.76 | 3.19 (2.92 to 3.70) | 0.628 (0.582 to 0.669) | 0.796 (0.739 to 0.851) | 0.894 (0.857 to 0.929) |
| CFS | A1-3g | 612 | 0.871 (0.845 to 0.893) | -4.24 (-5.40 to -3.23) | -26.12 to 17.64 | 2.78 (2.31 to 3.29) | 0.616 (0.574 to 0.652) | 0.628 (0.562 to 0.695) | 0.957 (0.934 to 0.977) |
| CFS | A2a | 612 | 0.846 (0.815 to 0.872) | 4.48 (3.54 to 5.37) | -13.30 to 22.25 | 5.70 (5.22 to 6.07) | 0.503 (0.460 to 0.547) | 0.969 (0.944 to 0.990) | 0.733 (0.685 to 0.781) |
| CFS | A2b | 612 | 0.846 (0.812 to 0.871) | 3.97 (2.99 to 4.83) | -14.23 to 22.17 | 6.00 (5.51 to 6.49) | 0.484 (0.442 to 0.529) | 0.939 (0.906 to 0.967) | 0.719 (0.672 to 0.764) |
| MrOS 1 | A0 | 2868 | 0.802 (0.786 to 0.817) | -12.26 (-12.66 to -11.88) | -33.34 to 8.82 | 9.56 (9.08 to 9.96) | 0.271 (0.254 to 0.288) | 0.316 (0.293 to 0.339) | 0.998 (0.996 to 1.000) |
| MrOS 1 | A1-3 | 2868 | 0.834 (0.821 to 0.847) | -4.08 (-4.40 to -3.76) | -21.70 to 13.54 | 4.60 (4.39 to 4.84) | 0.576 (0.556 to 0.596) | 0.790 (0.769 to 0.811) | 0.871 (0.852 to 0.890) |
| MrOS 1 | A1-3g | 2868 | 0.847 (0.834 to 0.859) | -6.64 (-6.99 to -6.30) | -25.35 to 12.07 | 5.05 (4.82 to 5.26) | 0.527 (0.506 to 0.548) | 0.673 (0.649 to 0.697) | 0.951 (0.938 to 0.963) |
| MrOS 1 | A2a | 2868 | 0.834 (0.821 to 0.847) | 1.51 (1.20 to 1.81) | -15.27 to 18.28 | 5.42 (5.24 to 5.60) | 0.540 (0.518 to 0.561) | 0.943 (0.931 to 0.953) | 0.573 (0.545 to 0.600) |
| MrOS 1 | A2b | 2868 | 0.826 (0.813 to 0.840) | 0.03 (-0.29 to 0.34) | -17.73 to 17.80 | 5.35 (5.11 to 5.60) | 0.551 (0.531 to 0.572) | 0.916 (0.903 to 0.930) | 0.646 (0.619 to 0.673) |
| MrOS 2 | A0 | 1007 | 0.817 (0.791 to 0.840) | -13.03 (-13.75 to -12.31) | -36.11 to 10.04 | 10.10 (9.40 to 10.90) | 0.255 (0.228 to 0.283) | 0.323 (0.285 to 0.360) | 0.998 (0.993 to 1.000) |
| MrOS 2 | A1-3 | 1007 | 0.836 (0.811 to 0.857) | -5.54 (-6.16 to -4.91) | -25.57 to 14.50 | 5.00 (4.50 to 5.30) | 0.568 (0.534 to 0.601) | 0.745 (0.709 to 0.779) | 0.911 (0.883 to 0.938) |
| MrOS 2 | A1-3g | 1007 | 0.858 (0.837 to 0.876) | -7.41 (-8.05 to -6.73) | -28.07 to 13.26 | 5.40 (4.80 to 5.90) | 0.505 (0.472 to 0.539) | 0.660 (0.620 to 0.696) | 0.959 (0.939 to 0.978) |
| MrOS 2 | A2a | 1007 | 0.836 (0.811 to 0.857) | -0.04 (-0.64 to 0.56) | -19.08 to 19.01 | 5.42 (4.92 to 5.74) | 0.577 (0.543 to 0.610) | 0.927 (0.905 to 0.947) | 0.647 (0.600 to 0.691) |
| MrOS 2 | A2b | 1007 | 0.835 (0.810 to 0.855) | -2.60 (-3.24 to -1.96) | -22.86 to 17.66 | 5.18 (4.74 to 5.48) | 0.587 (0.551 to 0.618) | 0.861 (0.832 to 0.887) | 0.796 (0.756 to 0.832) |
| pooled | A0 | 14330 | 0.828 (0.822 to 0.834) | -11.88 (-12.09 to -11.68) | -33.64 to 9.87 | 8.90 (8.70 to 9.09) | 0.288 (0.280 to 0.297) | 0.298 (0.286 to 0.309) | 0.999 (0.998 to 1.000) |
| pooled | A1-3 | 14330 | 0.844 (0.838 to 0.850) | -4.77 (-4.93 to -4.61) | -22.13 to 12.59 | 4.30 (4.20 to 4.40) | 0.594 (0.585 to 0.604) | 0.718 (0.707 to 0.729) | 0.929 (0.923 to 0.935) |
| pooled | A1-3g | 14330 | 0.857 (0.852 to 0.863) | -6.88 (-7.06 to -6.71) | -25.84 to 12.07 | 4.86 (4.73 to 4.99) | 0.547 (0.538 to 0.557) | 0.623 (0.611 to 0.635) | 0.969 (0.965 to 0.973) |
| pooled | A2a | 14330 | 0.844 (0.838 to 0.850) | 0.27 (0.12 to 0.41) | -16.26 to 16.79 | 4.42 (4.34 to 4.50) | 0.611 (0.602 to 0.620) | 0.900 (0.893 to 0.907) | 0.748 (0.738 to 0.759) |
| pooled | A2b | 14330 | 0.839 (0.832 to 0.845) | -0.74 (-0.91 to -0.59) | -18.35 to 16.86 | 4.41 (4.33 to 4.50) | 0.600 (0.591 to 0.609) | 0.872 (0.864 to 0.879) | 0.784 (0.774 to 0.794) |

### 4.5 Marks

Each figure of a sleep-time arm on UCD, on iSLEEPS or pooled is marked: the stager was fitted on recordings of
those sets. The sleep-time arms are on the fit side only; the blind read does not run the stager.

## 5. Discussion

**The formula does not rank better.** The four-term formula was the hope of this study, and the answer to Q1 is no: on
14,330 recordings its rank correlation was a little lower than that of the plain 3 % dip rate, with an interval that
does not hold zero. The fit side had shown no gain in rank either (section 4.2). The gains that were reported for a
formula and for a small network over one index are small too [1, 5], and a review finds that few oximetry indices add
information to the others [14]. One reading, which this study did not test: at one value a second in whole percent,
the burden, the delta index and the time under 90 % are built from the same dips that the count already holds. The
gated form of the formula (A2b-g) had the best pooled rank and error of the ten arms. No rule chose it and I saw it
after the read, so I do not recommend it. It is a question for a study with its own pre-statement.

**What the refit gives, and what it does not.** The answer to Q2 is yes, and the rule recommends the refitted dip
count over the shipped estimate. Two changes that need no fit carry most of that gain: the 3 % rule in place of the 4
% rule, and no gate. The plain 3 % dip rate with no constant has nearly the median error of the refitted count. What
the refit adds is less bias, most of all at the severe end. What it costs is at the low end: it reads high where the
reference is under 5, and its specificity at 15 is lower than that of the plain dip rate. A user with little apnoea is
more likely to see a figure that is too high than one that is too low. 

**The earlier refit of the project.** The project had refitted the shipped form once before, on 2,843 recordings of
the first visit of SHHS against the same harmonised index. That refit gave 7.51 + 2.05 times the gated 4 % dip rate,
where the application printed 1.1 times that rate. The coordinator set the two sets of constants side by side on 16
December 2026, after the read; the stamped result text was written before that and says that the comparison is not
made yet. The constants cannot be compared one to one, because the two refits differ in the dip rule, the gate, the
scale of the fit, the population and the version of the detector. Both say that the shipped factor of 1.1 is too low
for this reference. The earlier refit was a companion figure of another study, and its recordings are in the blind
pool of this one: this study did not use it and did not score it.

**The reference decides.** Against an index scored under the 4 % rule the order of the arms turns: the shipped
estimate, a 4 % dip rate, is then the closest, and every fitted arm reads high. An estimator of "the index" is an
estimator of one scoring rule. The fits of this study were made to the 3 %-or-arousal index, and each figure of it is
a figure for that index.

**The gate.** On the open sets the gate cost rank, most of all in the severe split-night set. On the research cohorts
it did not: the gated dip rate ranked a little better and had the larger error. The gate was made for the artifacts of
a ring sensor, and neither side of this study has a ring sensor. The primary form without the gate was fixed from
counts that read no reference (section 3.3), and the read gives no reason to change it. Whether the gate helps on the
sensor it was made for is not answered here.

**A fitted constant carries its sets.** The bias of the refitted count differs between the cohorts of the read, and on
the fit side the formulas fitted without the oldest set read high on it (section 4.2). Scoring rules, the oximeter and
its averaging differ between sets, and a constant fitted on three sets holds a mean of them. The pooled limits of
agreement of the refitted count are -16.26 to 16.79 per hour: one estimate can be off by a band.

**One night.** The index of a person changes from night to night. The estimate is a band for this night, from one
sensor, and not a diagnosis.

## 6. Limitations

- **Three open sets, three sites, mostly severe.** 285 of 405 fit-side recordings are of one split-night set. Equal
  set weights limit this and do not remove it.
- **The hypopnoea rule differs between sets and is not published for one of them.** No event was scored again.
- **The UCD reference of this study is lower than the makers' own index** (section 2.2), by a definition: events
  outside scored sleep are not counted. Two recordings of that check are not explained.
- **The unit on the fit side is the recording.** The reference tables of the open sets were not checked against
  subject tables for a person with two recordings.
- **No age and no sex on the fit side** for two of the three sets; the splits exist only on the blind side.
- **Clinic oximeters are not ring oximeters.** Averaging time and motion differ. The whole-percent rounding
  imitates one property of a consumer sensor and no other. No claim for a consumer device is made.
- **One of the blind cohorts is not blind for the plain dip count** (section 2.3).
- **The equality check covers the dip detector only**; the other terms rest on known-answer tests.
- **The "one run" markers are files.** The evidence for one run is the stamped order of texts and the hashes in the
  run record, and in the end the word of the author and of the scoring session.
- **The blind cohorts are research cohorts**, not clinic samples, and most of their persons are old: 9,254 of the
  14,330 recordings with a primary reference are of persons of 65 or over, and 202 of persons under 40.
- **The scoring rules of the blind cohorts**, from the data dictionaries and the manuals of the archive. In every
  cohort the scorers marked the events, and a program then built the index. The stored variable is all apnoeas, with
  no desaturation rule, plus the hypopnoeas with a flow reduction of 30 % or more and a 3 % desaturation or an
  arousal (primary) or a 4 % desaturation (secondary), per hour of sleep. The archive states the two as consistent
  with the recommended and the acceptable hypopnoea rule of the AASM manual of 2015. So the rule of the index is one
  across the cohorts; what differs is the recording and the marking. The recordings of the heart health, the
  atherosclerosis and the fractures study were unattended, at home; those of the family study were attended, in a
  laboratory. The scoring manual of the atherosclerosis study (recordings of 2010 to 2013, one reading centre) marks
  a hypopnoea from the effort belts or the nasal pressure with no regard to a desaturation, links a desaturation by
  its lowest point after the event (usually within 30 to 45 seconds of its end), and links an arousal that starts
  less than 5 seconds after the end of the event. The field manuals of the fractures study define a hypopnoea as
  an airflow under 70 % of the baseline with a desaturation or an arousal. For the heart health study and the family
  study only the dictionaries were read, and no scoring manual. No event of a blind cohort was scored again.
- **Recordings with no stored series.** 675 lines of the table of the read have no series and are in no figure; 668 of
  them are of the first visit of the Sleep Heart Health Study.
- **Two stated differences of the read.** The series files of the atherosclerosis study were written again before the
  read, after a repair of the tool of the scoring session that picks the pulse channel, and with a later commit of the
  reader. Both touch the pulse series only. The pulse enters the gate, so it enters the shipped estimate, and with it
  test Q2, on the recordings of that study; test Q1 does not read it. With that study left out, Q1 is no and Q2 is yes
  (table B2). The result text of the read states both differences [P3r].
- **One night.** The index of a person changes between nights; no estimator of one night can be better than that.

## 7. Reproducibility

The repository of this study holds the loaders, the detector and its equality check, the fit code, the frozen formula files, the
runner of the blind read, the tests with their planted faults, and the stamped texts with their time stamps. The
open sets are fetched from their makers; no recording is redistributed. The restricted cohorts are available from
their archive under its agreement; this repository holds pooled blind figures only, as that agreement allows, and no
row of a single recording of any set.

The study is kept apart from the two projects that it uses, and it cites them. The application whose estimate is
tested, and whose detector is ported, is Tepna [T1]. The oximeter stager of the sleep-time arms and the tool that
checks the time stamps are those of Klimbat [K2]; the code reads the four files of that stager from a checkout of
its version of 14 December 2026, checks each against a pinned checksum, and does not copy them.

## Acknowledgements

This work exists because other people recorded, scored and shared their data. I thank the creators and the
participants of the open sets: the St. Vincent's University Hospital / University College Dublin Sleep Apnea
Database [D1], iSLEEPS [D2, D3], PSG-Audio [D4] and PSG-IPA [D5]. Each is cited in the references and listed with its
licence in section 2.1. The Dublin database and PSG-IPA come from the PhysioNet archive [D0].

The four studies of the blind side ask for these texts, given here word for word.

The Sleep Heart Health Study (SHHS) was supported by National Heart, Lung, and Blood Institute cooperative
agreements U01HL53916 (University of California, Davis), U01HL53931 (New York University), U01HL53934 (University of
Minnesota), U01HL53937 and U01HL64360 (Johns Hopkins University), U01HL53938 (University of Arizona), U01HL53940
(University of Washington), U01HL53941 (Boston University), and U01HL63463 (Case Western Reserve University).

The Multi-Ethnic Study of Atherosclerosis (MESA) Sleep Ancillary study was funded by NIH-NHLBI Association of Sleep
Disorders with Cardiovascular Health Across Ethnic Groups (RO1 HL098433). MESA is supported by NHLBI funded
contracts HHSN268201500003I, N01-HC-95159, N01-HC-95160, N01-HC-95161, N01-HC-95162, N01-HC-95163, N01-HC-95164,
N01-HC-95165, N01-HC-95166, N01-HC-95167, N01-HC-95168 and N01-HC-95169 from the National Heart, Lung, and Blood
Institute, and by cooperative agreements UL1-TR-000040, UL1-TR-001079, and UL1-TR-001420 funded by NCATS.

The National Heart, Lung, and Blood Institute provided funding for the ancillary MrOS Sleep Study, "Outcomes of
Sleep Disorders in Older Men," under the following grant numbers: R01 HL071194, R01 HL070848, R01 HL070847, R01
HL070842, R01 HL070841, R01 HL070837, R01 HL070838, and R01 HL070839.

The Cleveland Family Study (CFS) was supported by grants from the National Institutes of Health (HL46380, M01
RR00080-39, T32-HL07567, RO1-46380).

The National Sleep Research Resource was supported by the National Heart, Lung, and Blood Institute (R24 HL114473,
75N92019R002, 75N92025R00007).

## Declarations

Sole author. The study was planned, coded and written with an AI coding assistant (Claude, Anthropic); a second
session of the same assistant, which fitted nothing, made the blind read. Outside review rounds of code and text
were made by an automated reviewer: the Freebuff command-line agent (Codebuff) with a DeepSeek model, run in a
sandbox with no access to the data. The author checked every figure against the files of the runs and is responsible
for the text. No funding. The author maintains the open application whose estimate is tested here. Not a medical
device; no estimate of this paper is a diagnosis.

## References

Read in full text: [2], [5]–[9], [11], [12]. Read as the abstract of the PubMed record only, because the full text
is not open or the archive does not give it out: [1], [3], [4], [10], [13]–[16]. Each figure that this paper quotes
from a reference agrees with the text that was read.

1. Magalang UJ, Dmochowski J, Veeramachaneni S, et al. Prediction of the apnea-hypopnea index from overnight pulse
   oximetry. Chest 2003;124(5):1694-701. doi:10.1378/chest.124.5.1694
2. Levy J, Álvarez D, Del Campo F, Behar JA. Deep learning for obstructive sleep apnea diagnosis based on single
   channel oximetry. Nat Commun 2023;14(1):4881. doi:10.1038/s41467-023-40604-3
3. Huttunen R, Leppanen T, Duce B, et al. A comparison of signal combinations for deep learning-based simultaneous
   sleep staging and respiratory event detection. IEEE Trans Biomed Eng 2023;70(5):1704-1714.
   doi:10.1109/TBME.2022.3225268
4. Vaquerizo-Villar F, Álvarez D, Gutiérrez-Tobal GC, et al. Deep-learning model based on convolutional neural
   networks to classify apnea-hypopnea events from the oximetry signal. Adv Exp Med Biol 2022;1384:255-264.
   doi:10.1007/978-3-031-06413-5_15
5. Vaquerizo-Villar F, Alvarez D, Kheirandish-Gozal L, et al. A convolutional neural network architecture to enhance
   oximetry ability to diagnose pediatric obstructive sleep apnea. IEEE J Biomed Health Inform 2021;25(8):2906-2916.
   doi:10.1109/JBHI.2020.3048901
6. Retamales G, Gavidia ME, Bausch B, et al. Towards automatic home-based sleep apnea estimation using deep
   learning. NPJ Digit Med 2024;7(1):144. doi:10.1038/s41746-024-01139-z
7. Qian X, Luo H, Ding R, et al. Machine learning-based multidimensional oximetry for obstructive sleep apnea
   screening: development and external validation. JMIR Med Inform 2026;14:e80384. doi:10.2196/80384
8. Yam KJM, Lim CYJ, Gao EY, et al. Artificial intelligence diagnosis of obstructive sleep apnea using overnight
   pulse oximetry: a systematic review and Bayesian meta-analysis. J Med Internet Res 2026;28:e80349.
   doi:10.2196/80349
9. Attia S, Oksenberg A, Levy J, et al. Clinical validation of artificial intelligence algorithms for the diagnosis
   of adult obstructive sleep apnea and sleep staging from oximetry and photoplethysmography: SleepAI. J Sleep Res
   2026;35(1):e70093. doi:10.1111/jsr.70093
10. Katsaridis FI, Fouzas S, Theodorakopoulos I. Dense temporal sleep apnea profiling from single-channel PPG with
    downstream AHI estimation: a large-scale retrospective feasibility study. Physiol Meas 2026;47(10).
    doi:10.1088/1361-6579/aeafaa
11. Wu X, Qin H, Huang H, et al. Novel type IV monitoring device with advanced oximetry indicators offers accurate
    diagnosis of obstructive sleep apnea in adults. Clin Respir J 2026;20(2):e70176. doi:10.1111/crj.70176
12. Hasan R, Genta PR, Pinheiro GDL, et al. Validation of an overnight wireless high-resolution oximeter for the
    diagnosis of obstructive sleep apnea at home. Sci Rep 2022;12(1):15136. doi:10.1038/s41598-022-17698-8
13. Labarca G, Vena D, Hu WH, et al. Sleep apnea physiological burdens and cardiovascular morbidity and mortality.
    Am J Respir Crit Care Med 2023;208(7):802-813. doi:10.1164/rccm.202209-1808OC
14. Álvarez D, Gutiérrez-Tobal GC, Vaquerizo-Villar F, et al. Oximetry indices in the management of sleep apnea:
    from overnight minimum saturation to the novel hypoxemia measures. Adv Exp Med Biol 2022;1384:219-239.
    doi:10.1007/978-3-031-06413-5_13
15. Azarbarzin A, Sands SA, Stone KL, et al. The hypoxic burden of sleep apnoea predicts cardiovascular
    disease-related mortality: the Osteoporotic Fractures in Men Study and the Sleep Heart Health Study. Eur Heart J
    2019;40(14):1149-1157. doi:10.1093/eurheartj/ehy624
16. Netzer N, Eliasson AH, Netzer C, Kristo DA. Overnight pulse oximetry for sleep-disordered breathing in adults: a
    review. Chest 2001;120(2):625-33. doi:10.1378/chest.120.2.625

Data: [D1] UCD database, doi:10.13026/C26C7D. [D2] iSLEEPS, first release, doi:10.5281/zenodo.14873844. [D3]
iSLEEPS, second release, doi:10.6084/m9.figshare.29253068.v2. [D4] PSG-Audio, doi:10.11922/sciencedb.00345;
Korompili G, et al., Sci Data 2021;8:197, doi:10.1038/s41597-021-00977-w. [D5] PSG-IPA, doi:10.13026/esx0-nw71;
Alvarez-Estevez D, Rijsman RM, PLOS ONE 2022;17(9):e0275530. [D6] APSAA, doi:10.5281/zenodo.14096541;
Gonzalez-Martinez et al., EURASIP J Audio Speech Music Process 2025, doi:10.1186/s13636-025-00410-9. [D0] The
archive of [D1] and [D5]: Goldberger AL, Amaral LAN, Glass L, et al. PhysioBank, PhysioToolkit, and PhysioNet:
components of a new research resource for complex physiologic signals. Circulation 2000;101(23):e215-e220.

Archive and studies of the blind side, as the archive asks:

- [N0] Zhang GQ, Cui L, Mueller R, Tao S, Kim M, Rueschman M, Mariani S, Mobley D, Redline S. The National Sleep
  Research Resource: towards a sleep data commons. J Am Med Inform Assoc 2018;25(10):1351-1358.
  doi:10.1093/jamia/ocy064
- [N1] Quan SF, et al. The Sleep Heart Health Study: design, rationale, and methods. Sleep 1997;20(12):1077-85.
  Data record doi:10.25822/ghy8-ks59
- [N2] Chen X, Wang R, Zee P, Lutsey PL, Javaheri S, Alcántara C, Jackson CL, Williams MA, Redline S. Racial/Ethnic
  Differences in Sleep Disturbances: The Multi-Ethnic Study of Atherosclerosis (MESA). Sleep 2015;38(6):877-88.
  doi:10.5665/sleep.4732. Data record doi:10.25822/n7hq-c406
- [N3] Blackwell T, Yaffe K, Ancoli-Israel S, Redline S, Ensrud KE, Stefanick ML, Laffan A, Stone KL; Osteoporotic
  Fractures in Men Study Group. Associations between sleep architecture and sleep-disordered breathing and cognition
  in older community-dwelling men: the Osteoporotic Fractures in Men Sleep Study. J Am Geriatr Soc
  2011;59(12):2217-25. doi:10.1111/j.1532-5415.2011.03731.x. Data record doi:10.25822/kc27-0425
- [N4] Redline S, Tishler PV, Tosteson TD, Williamson J, Kump K, Browner I, Ferrette V, Krejci P. The familial
  aggregation of obstructive sleep apnea. Am J Respir Crit Care Med 1995;151(3 Pt 1):682-7.
  doi:10.1164/ajrccm/151.3_Pt_1.682. Data record doi:10.25822/jmyx-mz90

Own: [K1] Klimbat Oximeter paper, doi:10.5281/zenodo.24862589. [K2] Klimbat: small sleep stagers from open data
(code, formulas and weights), doi:10.5281/zenodo.24862629. [T1] Tepna, a suite for the analysis of physiological
signals, doi:10.5281/zenodo.22068939. Stamped texts in `pre-statements/`: [P1] reference
rules and notes 1 to 11; [P2] study pre-statement, [P2r] its fit-side result; [P3] pre-statement of the blind read, [P3r] its result;
[P4] note 11 and its result.
