# Lapat: study pre-statement. Apnoea severity from one-hertz oximetry

Written 15 December 2026, after the fifth outside review and before any estimator was scored. Author: Michal Planicka.

Lapat is the name of this study and of its estimator. This is the reviewed text of the study. It is
binding from its stamp in the study branch. No estimator is scored against a reference before that stamp, and up
to that stamp nothing was fitted or scored on real data. Five outside review rounds of the code and of this text
came before the stamp (section 9, step 3).

## 0. What was read before this text

- The reference tables of the open sets (notes 1 to 7 of the reference rules). The author knows the pooled band counts
  of each set.
- The source text of the shipped dip detector of Tepna (file `oxydex-dsp.js` at commit `68f1f6ff6`, SHA-256
  `e46623f70011781215f45c330965dd8a269cd66211d611e9c38dea5ed4150fd6`).
- The literature pass of this study, and the Tepna brief on the refit of the index estimate (its ratified test is a
  rank test with a subject-level bootstrap; this text uses the same form).
- Counts that read no reference: the equality check of section 4 (pooled counts of events and of gated events per
  set), the comparison of the port with the night routine of the application (pooled counts of equal series), and
  the estimated sleep hours of section 4.2 (pooled counts).
- **Not read:** an estimator output beside a reference. Dip counts of the stored series exist only in the files of
  the equality check; no figure of one recording was looked at, and no dip count of a real recording has been set
  beside a reference index.

## 1. Question

1. **Q1, rank.** Does a fitted formula rank recordings by the scored index better than a plain dip count, on cohorts
   that the fit did not see?
2. **Q2, size.** Does a refitted constant on the plain dip count give a smaller error than the shipped estimate, on
   cohorts that the fit did not see?

A "no" to each question is a result that the paper reports.

## 2. Population and input

1. Adults only. Where a set gives the age, a recording of a person under 18 is left out.
2. Input: the stored series of the reference runs, one value each second (oxygen saturation, pulse rate), missing
   values as stored. The estimators see nothing else: no stage, no event, no set name.
3. A recording is in a table if the reference rules used it (at least 2 h of valid oximetry, and the 2 h floor of the
   reference in use).
4. **Whole percent.** Most stored saturation values of the sleep-laboratory sets are not whole numbers; an oximeter of
   the kind this study is for gives whole percent. Before any estimator, each saturation value is rounded to whole
   percent (a half goes up), and a rounded value under 50 or over 100 is a missing second (the limits of the shipped
   code). Each pulse value is rounded to a whole number (a half goes up); the limits of a pulse value are applied to
   the rounded value. There are two pulse limits, because two pieces of released code read the pulse, and each
   keeps its own. For the estimators the limits are 30 and 220: the pulse-rate rises (point 4.1.5) take a value
   outside them as missing, and the artifact gate of section 4 takes it as a pulse that is not valid, as the shipped
   gate does. For the stager of section 4.2, which runs unchanged, a value under 30 or over 200 is missing (the
   limits of the input routine of its released example). A series with no pulse at all (no pulse list, or an empty one) gets a pulse list of the same
   length with every second missing, as the night routine of the application builds it. A stored series holds
   numbers and missing values only. The wrapper of the stager refuses a series with any other list element (a text,
   a true or false, a list, an object); counted without a reference, it refused no stored series for that reason
   (section 4.2). This choice was made before any estimator output was seen.

## 3. Open sets and their roles

| set | recordings with a primary reference | bands (under 5 / 5 to 15 / 15 to 30 / 30 and over) | role |
|---|---|---|---|
| UCD | 25 | 2 / 10 / 6 / 7 | fit pool, one fold |
| iSLEEPS | 95 | 14 / 17 / 26 / 38 | fit pool, one fold |
| PSG-Audio | 285 | 3 / 7 / 32 / 243 | fit pool, one fold; kept or dropped by rule 6.3 |
| APSAA | 32 (secondary reference only) | | test only, never in a fit; no figure until its age range is known |
| PSG-IPA | 5 recordings, 12 scorers | | spread between scorers only; no estimator is scored on it |
| Shenzhen set | not fetched | | joins the fit pool as a fourth fold only if its reference table exists, with a stamped note, before the first run of section 7. Later, it is test only. |

## 4. Arms

All dip counts come from one detector: a port of the shipped Tepna detector into the study code.

**What is ported.** The baseline (`computeCeilingBaselineArr`), the event detector with its simple close
(`detectDesatEvents`), the artifact gate (`selfGateDesat`), the rate (`detectODI`), the removal of gated events from the
4 % count as the night routine does it, and the first estimate of `computeAHIestimates`. **Not ported:** the trim of
warm-up rows and the cleaning of the pulse series that the night routine applies to a ring oximeter's file; and the
branches of the shipped functions that these arms do not reach (the close with hysteresis, the fall rate that the
gate works out from depth and length when it gets no saturation series, the counters of the baseline for refused and
underfilled windows, and the gate's fields for its reason and its signal quality). So A0 is the shipped detector and
constant on the series of point 2.4; it is not claimed to be the figure the application would print for the same
recording. That difference was measured once, without a reference: on the 443 stored series the port gives the same
A0 as the night routine of the application on 438; the other 5 are series with pulse where the application cleans
the pulse before the gate (largest difference 0.5 per hour; no series changes its band). No warm-up row was trimmed
on any stored series.

**Equality rule.** Before any score, the port must give the same result as the shipped functions on synthetic series
and on each stored series: the same baseline at every second, the same events (start, lowest point, end, length,
missing seconds, lowest value, event baseline), the same counts with and without the gate, and the same published
rates and A0. Fields of a shipped event that no arm uses (slopes, depth, the gate's reason) are not compared. Both
sides get the raw stored values; the reference side applies the input rule of point 2.4 with its own code, so a fault
in the port's input rule shows. The reference side runs the five source files of the application as they are at the
commit of section 0; their hashes are pinned in the check, and a reference from other files is refused. The check
also holds a list of faulty ports, and each must be reported as different. This check reads no reference. A
difference stops the work: the check is one script, it ends with a failure status at the first step that does not
hold, and it was run once with one comment line added to a source file, to show that it then fails. **What the
equality does not cover:** the terms of points 4.1.2 to 4.1.5 (burden, delta index, time under 90 %, pulse-rate
rises) and the times of the events that the gate takes out are study code with no compared counterpart. A fault in
one of them can pass the equality check; they are covered by the known-answer test and its list of faults only.

**The artifact gate (decided from a count that reads no reference).** The shipped gate takes an event out when the
value falls more than 1.5 points in one second near its start, or when the pulse is lost. It was made for a ring
oximeter. On the stored whole-percent series the shipped gate takes out 36 % of the 3 % events and 46 % of the 4 %
events of the PSG-Audio and UCD series (iSLEEPS: 17 % and 25 %; APSAA: 23 % and 28 %), nearly all by the fall rule,
and more than half of the 3 % events in 54 of those 310 recordings. **A series with no pulse at all (PSG-IPA) is
still gated:** the fall rule reads the saturation only, and the night routine gives the gate a pulse list with every
second missing (point 2.4). On the five PSG-IPA series it takes out 6 % of the 3 % events and 8 % of the 4 % events.
A rule that
takes out events by how fast a person desaturates can bend an estimate most where the disease is worst. So the study
runs each dip-based arm in two forms. **The form without the gate is primary.** The form with the gate (mark `g`) is
what the product prints; the difference between the two forms is reported with its interval.

| arm | estimate | fitted |
|---|---|---|
| A0 | the shipped estimate: the published 4 % dip rate (with the gate) times 1.1 | no |
| A1-3, A1-4 | the 3 % and the 4 % dip rate, no gate, constant 1 | no |
| A1-3g, A1-4g | the same rates with the gate, as shipped | no |
| A2a | refitted dip count: one term (3 % dip rate, no gate) and an intercept | yes |
| A2b | formula of four terms and an intercept: 3 % dip rate and hypoxic burden (both no gate), delta index, time under 90 % | yes |
| A2a-g, A2b-g | A2a and A2b with the gated dip rate and the gated burden | yes; secondary |
| A2c | A2b plus the rate of pulse-rate rises | yes; secondary |
| A1-3S | the 3 % dip count, no gate, per hour of estimated sleep (section 4.2), constant 1 | no; secondary |
| A2b-S | A2b with the dip rate and the burden per hour of estimated sleep (section 4.2) | yes; secondary |

**The plain dip count of Q1 is A1-3 (no gate).** A2a has the same rank order as A1-3 (one rising term), so Q1 is a
test of A2b only. Q2 sets the shipped estimate A0 against A2a.

### 4.1 Terms (fixed here; all per hour of measured oximetry)

1. **Dip rates.** As the shipped code publishes them: baseline is the 90th centile of the 300 s before the sample; an
   event opens at baseline minus 3 (or 4) points, inclusive; it closes when the value rises above that level; it counts
   if it has at least 10 measured seconds. The shipped handling of missing seconds and of artifact dips is ported
   unchanged. After a gap, a second has no baseline until the window holds 60 measured seconds; such a second is
   not judged. A recording with under 60 measured seconds has no rate. A published rate has one decimal; every arm
   uses the published rate.
2. **Hypoxic burden.** Sum over the 3 % events of (event baseline minus value), where that is above zero, over the
   seconds of the event that have a value and a baseline; in percent-minutes per measured hour. The event baseline is
   the baseline at the second the event opened. Two forms, as for the dip rate: over all 3 % events (no gate; the
   form of A2b and A2c), and over the events that pass the gate (the form of A2b-g). A recording with under 60
   measured seconds has no burden.
3. **Delta index.** The series is cut into blocks of 12 s, counted from its first second; seconds after the last
   whole block are not a block. A block with at least 6 measured seconds has a mean. The term is the mean absolute
   difference between the means of two blocks next to each other that both have a mean. With no such pair there is
   no term.
4. **Time under 90 %.** Percent of the measured seconds with a value under 90. A recording with under 60 measured
   seconds has no term.
5. **Pulse-rate rises (A2c only).** A pulse value under 30 or over 220 is missing. The series is smoothed by the
   median of the 5 s centred on each second (at least 3 measured; at the two ends of the series the window holds
   only the seconds that exist; the median of an even count is the mean of the two middle values). The reference is the median of the smoothed values
   of the 120 s before the second (at least 60 measured). A rise opens when the smoothed value is 6 per minute or more
   above the reference; that reference is then held; the rise closes at the first second whose smoothed value is
   under the held reference plus 3, or is missing. A rise of at least 3 s counts. Rate per hour of measured pulse. A
   recording with under 2 h of measured pulse has no A2c estimate.

No term has a free parameter that is set after a score.

### 4.2 Sleep-time arms (secondary)

The released oximeter formula of this repository names a stage for each 30 s. Estimated sleep is the time in a sleep
stage. The stager runs unchanged, on the series of point 2.4: its wrapper rounds each stored value to a whole number (a
half goes up) and applies the limits to the rounded value. For the stager a pulse value outside 30 to 200 is missing:
that is the limit of the input routine of its released example, and the stager is not changed for this study; the
220 of point 2.4 is the limit of the estimators only. The test of the wrapper has the values 201, 210, 220 and
220.4 (no pulse for the stager) and 200.4 and 199.5 (a pulse of 200), and two faults that move the limit to 210 and
to 220 are both found. A series with a list element that is no number and not missing is refused by the wrapper
(point 2.4); the test has five such series, and four faults that let such an element pass are found.
A series with no pulse at all goes to the stager with the pulse list of point 2.4. Each line of the sleep-hours file
holds the sum of the saturation values and the sum of the pulse values that the stager got, so that a test can see the
values themselves. Its four files are pinned by SHA-256. The wrapper stops before the stager runs when one of the four is
another file, and the runner of section 9 refuses a sleep-hours file whose first line does not name these four
hashes, or that holds one more header line.

| file of the stager | SHA-256 |
|---|---|
| `examples/my_night.mjs` | `b69dee5d22f1a21b3c23a0e4a7f65b648840e226f684a7d2bc6b951da8d9e507` |
| `features/oximeter/stage-lab-oxyblocks.mjs` | `76a218694578cfc77e24e8ad8667249baaa2e4d581aa5ca52e2d095b4ec04da2` |
| `formulas/stage_ref.mjs` | `411b11a7703e466f3d87fab827c571a4256eb03fa4882d5fedd59ea8d49b8323` |
| `formulas/oximeter/oxy-two-pass-f4-dis-2026-11-24.json` | `c0e28fd2da9f7a04833257a5d96098d269eaf210e08fc5eaaceef7c653638aaf` |

- **S dip rate:** the count of 3 % events (no gate) divided by the estimated sleep hours, published with one decimal
  as the shipped rate is.
- **S burden:** the burden of point 4.1.2 (no gate) times the measured hours, divided by the estimated sleep hours.
- The delta index and the time under 90 % are not rates and stay as they are.
- A1-3S is the S dip rate. A2b-S is fitted as A2b, with the S dip rate and the S burden in place of the two rate terms.
- A recording has no S estimate if its series is under 3,600 s, if under half of its seconds have a saturation
  value inside the limits, if its pulse list has another length than its saturation list (an empty pulse list is no pulse, point 2.4), or if its estimated sleep
  is under 2 h. The wrapper tests the first three itself, before the stager runs (the stager has the first two as
  its own refusals). The runner also drops a line of the sleep-hours file that says refused, that holds under 120
  epochs, or that gives a measured share under 0.5.

The stager was fitted on UCD and on the first release of iSLEEPS, among other corpora. The tables print that list once, at
the top, and mark each S figure whose held-out set is on it (UCD, iSLEEPS, and every pooled figure). The table of
the final objects marks each S arm, because those objects are fitted on UCD and iSLEEPS. The per-recording file of
the run has a mark column that is set on each row of UCD and iSLEEPS. On a
series with no pulse the stager has only the saturation; on a made-up series of that kind it named every epoch
sleep, with a pulse list of missing values and with no pulse list alike. So an S figure of a series with no pulse is
close to the plain figure, and it is not evidence for the S arms. The made-up night of the wrapper's test (4 h, with a
pulse in every second) is named sleep in every epoch too: 240 sleep minutes of 240, and the test now has that as a
check of its own, not as a remark. A part of a percent does not move that answer. One made-up series of the test
(values at the limits) has sleep epochs and other epochs. So that test checks
the input rule (by the sums of the values that the stager got), the refusals, the pins and the arithmetic of the
wrapper; it does not check the stager.
Counted without a reference: all 443 stored series get an estimate of sleep hours; 4 of them are under 2 h. The run
on the stored values as they are (the fault that the third review found) gave the same hours for all 443 series: on
this data the rounding of point 2.4 does not move the answer of the stager. The wrapper of this text (with the
refusal of point 2.4) was run on the stored series once more: its sleep-hours file is the file of the run before it, byte for
byte, and no line has the refusal for an element that is no number.

**The S arms are on the fit side only** (the coordinator's answer). The blind read does not run the stager,
and no S figure of a restricted cohort is made by this study.

## 5. Fit

1. Target: log(1 + primary reference). Terms: log(1 + term). Ordinary least squares with an intercept. The estimate is
   exp(fitted value) minus 1, and never under 0.
2. Weights: each recording of a set has the same weight; each set of the fit side has the same total weight.
3. No selection of terms, no penalty, no tuning. The arms of section 4 are the complete list.
4. The fit never sees the secondary reference, APSAA or PSG-IPA.
5. Each fitted object is a small file: arm, terms, coefficients, the list of sets it has seen, hash. The reader
   refuses a recording of a set on that list (the set the caller names, and the set written in the recording's own
   row). It refuses an object whose terms are not the terms of its arm, or whose fields do not match its hash. The
   hash has no key: it finds damage, it is not a signature. The hashes of the frozen objects are written into the
   stamped pre-statement of the blind read; that binds them.
6. A term under zero or a reference under zero stops the fit. A recording with a missing term has no estimate from
   that arm and is counted as left out.

## 6. Folds and fit-side decisions

1. **Leave one set out.** For each set of the fit pool, the fitted arms are fitted on the other sets and scored on it.
   Each recording has one out-of-fold estimate per arm. A set is whole on one side of every fold, so two recordings of
   one person in one set are never on both sides. The code makes no check on a subject table. Two limits follow. Two
   recordings of one person in two different sets would not be seen (the sets come from different sites). And the
   intervals of the fit side draw recordings, so two recordings of one person in one set would count there as two
   independent ones.
2. **Fit-side figures are not estimates of blind performance.** They are reported as fit-side figures and decide only
   rule 6.3.
3. **PSG-Audio, keep or drop.** For arm A2b, each of UCD and iSLEEPS is scored twice as the held-out set: with
   PSG-Audio on the fit side, and without. The measure is the paired difference of the median absolute error (with
   minus without) on the recordings of the held-out set, with the interval of section 7. PSG-Audio is dropped from
   the final fit only if, for both held-out sets, the lower limit of the 95 % interval is above zero. In every other
   case it stays. The rule runs once: the runner checks that the reference tables of the study folder
   are the pinned ones (section 9), then writes a marker file there before it parses a reference, and a second start
   stops at that marker. The marker guards against a second start by accident. It is a file: a person who removes
   it, or who copies the study folder, can start again. The audit record of the run (hashes and times) is the
   evidence that there was one run. If PSG-Audio is dropped, every out-of-fold estimate of the tables of section 7 comes from a
   fit without PSG-Audio on the fit side (PSG-Audio itself is then scored with the fit on the two other sets), so
   that the tables show what the final objects can do.
4. **Final objects.** After rule 6.3, each fitted arm is fitted once on all kept sets. These files are frozen and
   hashed. They are the objects of the blind read. Nothing is refitted after that.
5. **A small network (the old arm A3) is not part of this study.**

## 7. Measures (the same list on the fit side and on the blind side)

For each arm, per held-out set and pooled: Spearman rank correlation; mean bias (estimate minus reference) and limits
of agreement; median absolute error; agreement of the four bands (kappa with linear weights); sensitivity and
specificity at a reference of 15 per hour. Each fitted arm and A0 is compared with A1-3 on the same recordings.
Intervals: bootstrap over recordings within each set, 2,000 resamples, a fixed seed, percentile limits; 95 % on the
fit side. Splits: by band of the reference; by share of measured seconds (95 % and over, under 95 %); by sex and age
group where the table of the set carries them (the reference tables of the open sets carry neither, so the fit side
has no such split; the blind read makes it where the cohort gives them). The same arms are also tabled against the
secondary reference, with no refit. Each table states how many recordings entered and how many were left out, by
reason. A comparison of two arms states them too: no reference, no estimate of the one arm, no estimate of the other.

Details fixed here. A pooled figure is the measure on all recordings of the sets together (not a mean of per-set
figures); the resampling is still within each set. A comparison of two arms uses the same resampled recordings for
both. The limits are percentiles of the resampled values, linear between the two nearest sorted values. The generator
is the standard-library one of the study code, seed 20261215; every interval starts it from that seed, so the
intervals of one group of recordings come from the same resamples and are not independent of each other. A resample
in which a measure has no value (for example no recording at 15 or over) is left out of the limits, and the count of
such resamples is printed beside the interval. Bands of an index: under 5; 5 to under 15; 15 to under 30; 30 and
over. A reference or an estimate of exactly 15 is a positive. The limits of agreement are the bias plus and minus
1.96 standard deviations of the differences; the standard deviation divides by n minus 1. The rank correlation
gives equal values the mean of their ranks; it has no value under 3 recordings or when one side is constant.

APSAA: the frozen objects are scored once, against the secondary reference, after rule 6.4. Descriptive only.

## 8. Blind read (frame; the read has its own pre-statement before it runs)

1. One read. The scoring session (not the author) runs the release code from a clean checkout, with the frozen files
   of rule 6.4, on the restricted cohorts and the blind open sets. The author sees pooled figures only.
2. Adults only. Child cohorts are left out or tabled apart; that choice is fixed in the read's own pre-statement.
3. Reference: the cohort's index under the 3 %-or-arousal rule is primary; the 4 % rule is secondary. The exact column
   of each cohort is named in the read's own pre-statement.
4. **Two primary tests**, with the bootstrap of section 7 within cohort. The unit that is drawn is the person: where
   a cohort holds more than one recording of one person, all of them are drawn together; with one recording per
   person this is the bootstrap of section 7 on the same recordings. Each test has a two-sided
   97.5 % interval: its limits are the 1.25th and the 98.75th percentile of the resampled values (two tests, one
   read, 5 % together). The code names this level where it calls the bootstrap; the 95 % of the fit side is not used
   here.
   - **Q1:** Spearman of A2b minus Spearman of A1-3, pooled over cohorts with cohort as stratum, on the recordings
     where both arms have an estimate. "Yes" if the lower limit is above zero.
   - **Q2:** median absolute error of A0 minus that of A2a, pooled in the same way. "Yes" if the lower limit is
     above zero.
   - **Both answers are reported**, each with its interval, whatever point 5 then recommends. Both can be "yes" on
     one read; that is two findings, not a choice between them.
   - A test whose interval has no limit (no resample gave a value) is reported as "no value". In point 5 it counts
     as not yes.
5. **What is recommended** (one rule, fixed here; it uses the two answers and one point figure).
   - The bias figure: on the pooled recordings whose reference is 30 or over and where both arms have an estimate,
     the mean of estimate minus reference, for A2b and for A1-3. The bias condition holds if the absolute value of
     the A2b figure is not larger than the absolute value of the A1-3 figure. It is a comparison of two point
     figures, with no margin and no interval; if there is no such recording it does not hold. The code takes one
     list of recordings, each with both estimates and its reference, so the two figures are on the same recordings.
   - Q1 yes and the bias condition holds: A2b is the recommended estimator.
   - Else, Q2 yes: the refitted dip count A2a is the recommended estimator. If Q1 was yes, the paper says that A2b
     ranks better and is not recommended because of its bias at the severe end; if Q1 was no, A2b is reported as a
     negative result.
   - Else: the paper reports that a plain dip count is enough, and names the constant that the blind data support
     without adopting it from one read.
6. All other arms and measures of the blind read are descriptive.
7. No published network is scored on the blind pool (their training sets overlap it).
8. The study never fits on a restricted cohort. A constant of this study and a constant of the Tepna refit are not
   published in conflict: the coordinator compares them before release.

## 9. Order of work

1. Estimator code and its known-answer test on synthetic series; faults put in one at a time. (Done: detector and
   terms, fit, measures, S terms; the runner has run on made-up rows only.)
2. The equality rule of section 4 (no reference is read). (Done, in the form of this text: equal on every stored
   and synthetic series; every faulty port of the list was reported as different.)
3. Review of this text and of the code by the outside reviewer and by the coordinator. (First round: NO-GO, five
   major points. Second round: NO-GO, three major points. Third round: NO-GO, one major point. Fourth round: NO-GO,
   one major point (two pulse limits in the text). All are taken into this text and the code.
   Fifth round: GO, no major point, two minor points. Four stops inside the stamp gate had no test of their own:
   they have one now (see the start rule below). Note 10 of the reference rules did not say where two of its
   hashes can be checked: it says so now.)
4. Stamp of the reviewed text.
5. Only then: the run of sections 6 and 7, once, with a hash-pinned audit. **Start rule of the run:** the runner
   starts only if all of these hold.
   - The stamp tool is the file `pre-statements/stamp.py` of the repository with SHA-256
     `86bb8b05ffe26807cc714cb6bee133197f580d0ff6f28370265ef4022b56a17d`. Another file is refused.
   - That tool verifies the stamps of this text (each time stamp and the proof file against the bytes of the text):
     it ends with status 0, counts at least one stamp, prints no failed check, and says that all checks hold.
   - The list of stamped texts names the text with its hash.
   - The text does not hold the word that marks an unfinished text, anywhere and in any letter case.
   - The first line of the sleep-hours file names the four pinned files of the stager (section 4.2). A file with its
     header on another line, or with one more header line, is refused.
   - The three reference tables of the study folder have these SHA-256 values:
     `8322574d5613496d2fd8906e712f3248dba6554fada051bc01daa9849c2016a2` (UCD and PSG-Audio),
     `d92b1ae69f302d230e01f81d7eba5d8657dae22d41b7411a7dc55e50e30c0bb5` (iSLEEPS),
     `56c290e87547de98567229637468f0becaa04446c61ba2b919b8f1e5b9ed73c0` (APSAA).

   The runner writes the hash of the text into its tables. The gate was tried with the real stamp tool: it opens for
   a stamped text of the repository, and it stays shut for that text changed by one byte, for a text with no stamp,
   for a made-up tool that says yes, for the stamp tool changed by one byte, and for an empty text. The real mode of the
   runner was tried too, with a study folder that is not there: for a made-up tool and for a text with no stamp it stops
   at the stamp gate with the words of that gate; for a stamped text it stops at an out folder that exists (and writes
   nothing into it), at the sleep-hours file (none, or the header on the second line) and then at the reference
   tables (none; and, in a made-up study folder, tables that are not the pinned ones). The marker of rule 6.3 was
   tried in that made-up study folder: for that one call the test sets the pinned table hashes to those of its
   made-up tables, so that the runner gets past the table gate; with a marker of a started run there, the runner
   stops with the words of the marker and leaves the marker as it was. No real recording and no real table is in
   that folder. Six stops were also taken out of the runner, one at a time, and the test then fails each time: the
   stamp gate, the out-folder stop, the stop for a missing sleep-hours file, the stager gate, the table gate, and
   the marker. Four more faults in the parts of these gates (a header on any line, a second header forgiven, a
   header with other hashes taken, an empty text taken) are found too.
   The stops inside the stamp gate have a test file of their own. It was written after the fifth review and the
   reviewer did not see it. Its cases: a stamp tool that is not there, a text that is not there, a copy of a
   stamped text with its proofs outside the folder of the stamp tool, and a listed text with the word of an
   unfinished text (small letters, capitals, mixed letters, inside a longer word, as the first and as the last
   bytes of the file). The runner in its real mode stops at each of these with the words of that stop and writes
   nothing. Six faults were put into these stops, one at a time (each stop taken out; the word found in small
   letters only; the word found as a whole word only), and that test file then fails each time.

## 10. Review points, as answered

- Rule 6.3 when the "without" fit for held-out iSLEEPS has 25 recordings: the rule stays (first review); the count
  of compared recordings is printed beside each interval.
- Equal total weight per set stays (first review: defensible).
- The S arms have code and a test, so section 4.2 stays. Answered by the coordinator: the S arms are on the fit side
  only; the blind read does not run the stager (section 4.2).
- The artifact gate. Answered by the coordinator: the Tepna refit on the restricted cohorts counted events with the
  gate, as the shipped code does. "No gate" stays the primary form of this study (first review: reasonable; the gate
  paragraph of section 4 gives the reason), and the form with the gate stays a named secondary arm on both sides
  (A1-3g, A1-4g, A2a-g, A2b-g in the table of section 4), so the two can be set beside the Tepna refit.
- Whole-percent rounding (point 2.4) is the declared model of the target oximeter (first review: keep it). Answered
  by the coordinator: it stays, for the blind cohorts too; the shipped reader of those cohorts rounds to whole
  percent. The shipped detector counts whole percent, so the study has no arm on unrounded values; the paper names
  that as a limit.
