<!-- Copyright 2026 Michal Planicka. SPDX-License-Identifier: CC-BY-4.0 -->
# Model card: Lapat (apnoea severity from a finger oximeter)

Paper: [`paper/lapat-paper.md`](../paper/lapat-paper.md), not peer reviewed. The stamped texts of the study are in [`pre-statements/`](../pre-statements/): the
[result of the fit side](../pre-statements/2026-12-15-lapat-apnoea-severity-prestatement.result.md) and the
[result of the blind read](../pre-statements/2026-12-16-lapat-blind-read-prestatement.result.md).

| | |
|---|---|
| **Models** | Two formulas with no neural network. Refitted dip count: 2 numbers. Four-term formula: 5 numbers. The test recommends the refitted dip count, by the rule fixed beforehand. The four-term formula did not rank better than the plain dip count and is reported as a negative result. |
| **Predicts** | An estimate of the apnoea-hypopnoea index of one night (events per hour of sleep), and its band: under 5, 5 to under 15, 15 to under 30, 30 and over. |
| **Fitted to** | The index that trained scorers gave to the same night in a sleep laboratory: apnoeas and hypopnoeas that start in scored sleep, per hour of scored sleep. |
| **Needs** | Blood oxygen (SpO2, per cent), one value a second, for at least 2 h. Pulse rate is not used by the two formulas. |
| **Files** | `apnoea/objects/` (the frozen formula files), `apnoea/estimator/` (detector, terms, reader), `apnoea/loader/`. |

## Data

**Fit.** 405 recordings of three open sets, three sites: UCD sleep apnoea database (25), iSLEEPS, first and second
release (95), PSG-Audio (285). Licences and records: [`ATTRIBUTION.md`](../ATTRIBUTION.md). 288 of the 405 have an index of 30 or over.

**Test.** One read, by a scoring session that fitted nothing, on 14,388 recordings of four restricted
research studies in six cohorts. Figures of the pool and of whole cohorts only.
One of the four studies, the Sleep Heart Health Study, is not blind for the plain dip count: two earlier reads by the
author had set a dip rate beside a scored index on it. No formula was fitted or chosen on it. With it left out (6,543
recordings stay) the Q1 difference is -0.002 (-0.007 to 0.003), an interval that holds zero, and Q2 stays yes.

**Result.** Q1, the rank correlation of the four-term formula minus that of the plain 3 % dip rate: -0.005 (-0.008 to -0.002)
(97.5 % interval), answer no. Q2, the median absolute error of the shipped estimate minus that of the refitted dip
count: 4.48 (4.22 to 4.72) per hour, answer yes. Recommended: the refitted dip count. Its figures on the pool (95 %
intervals): bias 0.27 (0.12 to 0.41) per hour; median absolute error 4.42 (4.34 to 4.50); band agreement (kappa) 0.611
(0.602 to 0.620); at 15 per hour, sensitivity 0.900 (0.893 to 0.907) and specificity 0.748 (0.738 to 0.759). With a
reference of 30 or over its bias is -8.35 per hour.

**What the result does not say.** The refitted count ranks nights as the plain count of 3 % dips does, and its pooled
median absolute error is not smaller: the difference is 0.12 (0.00 to 0.24) per hour. A secondary arm, the four-term
formula with the artifact gate, had the best pooled rank correlation and median absolute error of the ten arms; no
rule chose it and it was seen after the read, so it is not recommended. The read was blind by a separation of
sessions under one author, not of persons, and no other group has repeated it.

## The formulas

With log the natural logarithm, and each term per hour of measured oximetry:

- Refitted dip count: `exp(0.6433 + 0.8761·log(1 + d3)) − 1`
- Four terms: `exp(0.6410 + 0.8630·log(1 + d3) − 0.0379·log(1 + burden) + 0.6661·log(1 + delta) − 0.2194·log(1 + t90)) − 1`

An estimate under zero is zero. `d3` is the 3 % dip rate without the artifact gate; `burden` the hypoxic burden of
those dips in percent-minutes per hour; `delta` the delta index over 12 s blocks; `t90` the percent of measured
seconds under 90 %. The exact rules are in the paper, section 3, and in the code; a formula with terms from another
detector is another estimator.

## Preprocessing that the formulas assume

1. One value a second. A channel at a higher rate is reduced to the median of each second.
2. Each value is rounded to whole percent (a half goes up). A value under 50 or over 100 is missing. Nothing is
   interpolated.
3. Baseline: the 90th centile of the 300 s before each second. A dip opens at baseline minus 3 points and counts
   with at least 10 measured seconds.
4. No artifact gate. The gate of the detector, made for a ring oximeter, removed real dips on clinic recordings and
   lowered the rank agreement on the fit side.
5. At least 2 h of measured oximetry.

## Use, and what it is not

- For a band estimate of one night from an oximeter recording, in research and in personal tracking.
- **Not a diagnosis and not a medical device.** The index of one person changes between nights; a single night can
  sit one band away from the next.
- **Adults only.** No recording of a person under 18 was in the fit or in the test.
- **Fitted and tested on clinic oximeters of sleep laboratories.** A ring or wrist oximeter averages and moves in
  another way; no figure of this card is a figure for such a device.
- The fit pool is mostly severe, and split-night in its largest set. In the test the refitted dip count
  reads high in the mild bands: bias 4.83 per hour with a reference under 5, and 3.41 from 5 to under 15.
- The hypopnoea rule of the fit sets is not one rule. The primary reference of the test is the 3 %-or-arousal
  index; against a 4 % index the estimate reads high (pooled bias 7.84 per hour).

## Reproduce

The known-answer tests and the fault lists run on made-up files; the commands are in
[`apnoea/README.md`](../apnoea/README.md). `python pre-statements/stamp.py verify` checks the time stamps of the texts.
The fit from the open sets needs the three corpora and the reference tables that the loader writes. The blind read cannot be repeated without the restricted cohorts; its runner, its pre-statement and
its pooled tables are in this repository.
