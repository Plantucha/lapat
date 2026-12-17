# Result: Lapat, the fit side (open sets, out of fold)

Written 16 December 2026, 04:19 (UTC). Pre-statement:
[`2026-12-15-lapat-apnoea-severity-prestatement.md`](2026-12-15-lapat-apnoea-severity-prestatement.md) (stamped 16 December 2026, 03:37 UTC). Author: Michal Planicka.

This is the result of the run of sections 6 and 7 of the pre-statement: the fit side, on the open sets. It is not the
blind read of section 8. The blind read has its own pre-statement, and it was not made.

**Fit-side figures are not estimates of blind performance** (rule 6.2). They decide rule 6.3 and nothing else. No
estimator is recommended here.

## The run

- One run, started 16 December 2026, 03:39 UTC, after the stamps of the pre-statement. The runner is
  `apnoea/estimator/run_fit.py`. Each start gate of section 9 held: the pinned stamp tool verified the stamps of the
  text, the three reference tables and the four files of the stager had the pinned hashes, and no marker of an
  earlier start was there. The run ended with status 0 after 87 s. The pinned files had the same hashes after the
  run as before it. There was no second start.
- Recordings: 95 of iSLEEPS (`isl`), 285 of PSG-Audio (`psga`) and 25 of UCD (`ucd`) have a primary reference and an
  estimate: 405 on the fit side. APSAA (`apsaa`, 32 recordings) is in no fit.
- The tables below are the file that the run wrote (SHA-256 `379b28d39c38798f24843776aa88fc7b67a51884ed647d9ee8455f115e4757af`),
  without its title line and without its last table. Nothing else is changed, and no figure is typed again.
- **The last table is held back: APSAA.** Section 3 of the pre-statement says that no figure of APSAA is given until
  the age range of the set is known. It is not known yet. The run wrote that table (the frozen objects against the
  secondary reference, descriptive) and the author has seen it. APSAA decides nothing in this study.
- The file of the run with one row for each recording is not published: it holds data of single recordings.

## What the run decided

Rule 6.3, for arm A2b: the paired difference of the median absolute error, with PSG-Audio on the fit side minus
without, is -2.35 (-5.45 to 0.15) on iSLEEPS and -1.04 (-9.79 to 2.52) on UCD.
Neither lower limit is above zero. **PSG-Audio stays on the fit side.** Each final object is fitted once on the three
sets (rule 6.4). The six files are frozen:

| file | SHA-256 of the file |
|---|---|
| `A2a-g.json` | `d451cd17dd0dfaf6b61be3438adee0d5a833b679d939192b3918b2c543acdff0` |
| `A2a.json` | `dbdeaf170c54ceaa795c15c83b107c4fcb55bd3fac61626e96eeb04c01f3b923` |
| `A2b-S.json` | `e218bdbe8647295ea53fa00a7c98686d36f67b0bb915c5a59d56a5844eb7156f` |
| `A2b-g.json` | `6810742ec17f6000a9ce80a16891aa1b4471eb72d1c57534cd1ca4773cf55c1b` |
| `A2b.json` | `c376104d90bc576e489f6f160d8d2fba699345cdad7eabd25963287eaac6139f` |
| `A2c.json` | `3e2e9267e723bed94b06ef4ddf4988d98ec8a2215f79acfdc1994ba6ac33605f` |

These hashes go into the pre-statement of the blind read. Nothing is refitted.

## What the fit-side figures show

All of this is descriptive. The intervals of one group of recordings come from the same resamples, and nothing is
corrected for the number of comparisons.

- **The pool is severe.** 288 of the 405 recordings have a reference of 30 or over, and 285 of the 405 are of
  PSG-Audio. The pooled figures are mostly figures of one severe set from one site.
- **The shipped estimate reads low.** A0, pooled: bias -33.74 (-35.70 to -31.85), median absolute error 31.35 (27.94 to 34.23). The plain 3 % count A1-3: bias
  -14.46 (-15.64 to -13.21), median absolute error 13.33 (11.73 to 14.63).
- **A2b against A1-3, pooled.** Spearman difference -0.006 (-0.018 to 0.007); difference of the median absolute error -2.84 (-4.67 to -1.03).
  The interval of the rank difference holds zero; the interval of the error difference lies under zero. Whether the
  formula ranks better on other data is question Q1 of the blind read.
- **Bias against spread on PSG-Audio.** A2b has a bias of -3.08 there (A1-3: -17.09), and wider limits of agreement: -51.03 to 44.87
  (A1-3: -43.28 to 9.10).
- **The fits do not carry to UCD.** On the 25 recordings of UCD, the arms fitted on the two other sets read high: bias
  13.79 (10.14 to 17.63) for A2a and 10.42 (6.73 to 14.31) for A2b; A1-3 has 1.86 (-0.95 to 4.54).
- **The artifact gate.** The 3 % count with the gate (A1-3g) ranks worse than the count without it: Spearman
  difference -0.243 (-0.325 to -0.172) pooled, and -0.363 (-0.483 to -0.262) on PSG-Audio. On iSLEEPS it is -0.040 (-0.074 to -0.013), on UCD -0.166 (-0.472 to 0.016).
- **Per hour of estimated sleep.** A1-3S against A1-3, pooled: difference of the median absolute error -3.96 (-5.19 to -2.29), Spearman
  difference -0.004 (-0.013 to 0.004). The figure has the mark (+): the stager was fitted on UCD and on iSLEEPS. On PSG-Audio, which has
  no mark, the difference of the median absolute error is -5.85 (-7.87 to -4.06) (281 recordings; 4 have no S estimate).

## Limits

- Three open sets from three sites. A recording is the unit, not a person (rule 6.1).
- The open sets give no sex and no age in their reference tables: the fit side has no such split.
- One more check of the UCD reference, against the subject table of the makers, is not made yet. It gets its own
  stamped note before the table is read.
- The two primary tests of the study (Q1 and Q2) are on the blind side only.

## Tables of the run

`isl` is iSLEEPS, `psga` is PSG-Audio, `ucd` is UCD. The arms are those of section 4 of the pre-statement. An index is
in events per hour; a bias is estimate minus reference.

Pre-statement sha256 c316533cda69d825d1b71a1ad32e44dc4bdc0974a9ce3cd22bc8fc17bc4591f1 (the stamp tool verifies the text). Rows 438. Left out before the run: dropped by the reference rules 46. Rows with no S term: 4. Files of the stager (sha256, equal to the pinned values): examples/my_night.mjs b69dee5d22f1a21b, features/oximeter/stage-lab-oxyblocks.mjs 76a218694578cfc7, formulas/oximeter/oxy-two-pass-f4-dis-2026-11-24.json c0e28fd2da9f7a04, formulas/stage_ref.mjs 411b11a7703e466f. Reference tables (sha256, equal to the pinned values): ref 8322574d5613496d, ref-apsaa 56c290e87547de98, ref-isl d92b1ae69f302d23.

Intervals: 95 %, bootstrap within set, 2000 resamples. S figures marked (+): the stager was fitted on recordings of that set (ucd, isl); in the pooled rows the mark is always set.
Splits by sex and by age group are not made on the fit side: the reference tables of the open sets carry neither.

## Rule 6.3 (psga on the fit side: keep or drop), arm A2b

| held-out set | n | left out | median absolute error, with minus without (95 % interval) |
|---|---|---|---|
| isl | 95 | no reference 1 | -2.35 (-5.45 to 0.15) |
| ucd | 25 | 0 | -1.04 (-9.79 to 2.52) |

Decision: **keep**. Sets of the final fit: isl, psga, ucd.

## Final objects (rule 6.4)

| arm | terms | coefficients (intercept first) | recordings by set | left out | hash |
|---|---|---|---|---|---|
| A2a | odi3u_rate | 0.6433, 0.8761 | isl 95, psga 285, ucd 25 | no reference 1 | 66af900b1abc17cf |
| A2b | odi3u_rate, burden_u, delta, t90 | 0.6410, 0.8630, -0.0379, 0.6661, -0.2194 | isl 95, psga 285, ucd 25 | no reference 1 | 84247641680d580a |
| A2a-g | odi3_rate | 0.8621, 0.8925 | isl 95, psga 285, ucd 25 | no reference 1 | afdf6476ff669520 |
| A2b-g | odi3_rate, burden, delta, t90 | 0.6876, 0.8735, -0.2301, 1.6734, -0.1752 | isl 95, psga 285, ucd 25 | no reference 1 | eebc8df92ed418b1 |
| A2c | odi3u_rate, burden_u, delta, t90, rises | 0.6364, 0.8632, -0.0379, 0.6636, -0.2192, 0.0020 | isl 95, psga 285, ucd 25 | no reference 1 | c8f36b2e6afec5fe |
| A2b-S (+) | odi3u_s, burden_u_s, delta, t90 | 0.6127, 0.7494, 0.0053, 0.7859, -0.2371 | isl 95, psga 281, ucd 25 | no reference 1, no term odi3u_s 4 | 74efe6d1020b3edd |

## Fit-side figures, out of fold (not estimates of blind performance)

### isl

| arm | n | left out | Spearman | bias | limits of agreement | median abs. error | band kappa | sens. at 15 | spec. at 15 |
|---|---|---|---|---|---|---|---|---|---|
| A0 | 95 | no reference 1 | 0.747 (0.626 to 0.836) | -20.27 (-23.77 to -17.15) | -52.10 to 11.57 | 18.02 (12.98 to 22.18) | 0.140 (0.084 to 0.203) | 0.125 (0.051 to 0.212) | 1.000 (1.000 to 1.000) |
| A1-3 | 95 | no reference 1 | 0.838 (0.753 to 0.897) | -10.89 (-13.51 to -8.57) | -34.71 to 12.93 | 9.98 (6.46 to 11.82) | 0.455 (0.340 to 0.557) | 0.672 (0.552 to 0.781) | 0.871 (0.737 to 0.971) |
| A1-4 | 95 | no reference 1 | 0.774 (0.666 to 0.854) | -18.79 (-21.95 to -15.93) | -47.81 to 10.23 | 16.04 (11.64 to 21.42) | 0.178 (0.111 to 0.252) | 0.203 (0.111 to 0.310) | 1.000 (1.000 to 1.000) |
| A1-3g | 95 | no reference 1 | 0.798 (0.697 to 0.868) | -13.74 (-16.76 to -10.93) | -41.88 to 14.41 | 12.06 (7.40 to 14.73) | 0.345 (0.234 to 0.448) | 0.547 (0.424 to 0.662) | 0.903 (0.788 to 1.000) |
| A1-4g | 95 | no reference 1 | 0.747 (0.626 to 0.836) | -20.86 (-24.43 to -17.67) | -53.27 to 11.54 | 18.84 (13.35 to 23.66) | 0.130 (0.076 to 0.191) | 0.109 (0.037 to 0.189) | 1.000 (1.000 to 1.000) |
| A1-3S (+) | 95 | no reference 1 | 0.816 (0.720 to 0.884) | -8.02 (-10.58 to -5.63) | -31.62 to 15.59 | 8.87 (6.44 to 10.95) | 0.520 (0.407 to 0.622) | 0.766 (0.661 to 0.864) | 0.839 (0.700 to 0.963) |
| A2a | 95 | no reference 1 | 0.838 (0.753 to 0.897) | -7.08 (-9.57 to -4.78) | -29.84 to 15.67 | 7.27 (5.30 to 9.94) | 0.544 (0.431 to 0.645) | 0.797 (0.692 to 0.889) | 0.839 (0.700 to 0.963) |
| A2b | 95 | no reference 1 | 0.844 (0.757 to 0.901) | -5.22 (-7.66 to -2.94) | -27.75 to 17.30 | 6.97 (4.41 to 8.48) | 0.646 (0.539 to 0.740) | 0.812 (0.708 to 0.900) | 0.839 (0.700 to 0.963) |
| A2a-g | 95 | no reference 1 | 0.798 (0.697 to 0.868) | -3.07 (-5.80 to -0.53) | -28.19 to 22.06 | 7.03 (5.63 to 8.64) | 0.567 (0.446 to 0.680) | 0.922 (0.847 to 0.984) | 0.742 (0.586 to 0.893) |
| A2b-g | 95 | no reference 1 | 0.853 (0.776 to 0.905) | -5.54 (-8.07 to -3.22) | -28.61 to 17.54 | 7.34 (5.06 to 8.69) | 0.566 (0.449 to 0.666) | 0.812 (0.708 to 0.900) | 0.806 (0.667 to 0.938) |
| A2c | 95 | no reference 1 | 0.836 (0.750 to 0.894) | -5.09 (-7.52 to -2.78) | -28.10 to 17.91 | 7.22 (4.91 to 8.62) | 0.645 (0.536 to 0.740) | 0.828 (0.725 to 0.911) | 0.839 (0.700 to 0.963) |
| A2b-S (+) | 95 | no reference 1 | 0.828 (0.735 to 0.890) | -6.34 (-8.90 to -3.86) | -30.64 to 17.95 | 7.47 (5.35 to 9.73) | 0.617 (0.507 to 0.713) | 0.812 (0.708 to 0.900) | 0.839 (0.700 to 0.963) |

| arm, against A1-3 | n (both arms) | left out | Spearman difference | median abs. error difference |
|---|---|---|---|---|
| A0 | 95 | no reference 1 | -0.091 (-0.148 to -0.042) | 8.04 (5.40 to 11.01) |
| A1-4 | 95 | no reference 1 | -0.063 (-0.111 to -0.023) | 6.06 (4.04 to 9.63) |
| A1-3g | 95 | no reference 1 | -0.040 (-0.074 to -0.013) | 2.08 (0.02 to 4.17) |
| A1-4g | 95 | no reference 1 | -0.091 (-0.148 to -0.042) | 8.86 (5.91 to 11.93) |
| A1-3S (+) | 95 | no reference 1 | -0.022 (-0.045 to -0.001) | -1.10 (-3.28 to 1.32) |
| A2a | 95 | no reference 1 | 0.000 (0.000 to 0.000) | -2.71 (-4.34 to -0.00) |
| A2b | 95 | no reference 1 | 0.006 (-0.025 to 0.040) | -3.01 (-5.12 to 0.20) |
| A2a-g | 95 | no reference 1 | -0.040 (-0.074 to -0.013) | -2.95 (-5.74 to 0.83) |
| A2b-g | 95 | no reference 1 | 0.016 (-0.016 to 0.052) | -2.64 (-4.81 to 0.46) |
| A2c | 95 | no reference 1 | -0.002 (-0.033 to 0.034) | -2.75 (-5.07 to 0.28) |
| A2b-S (+) | 95 | no reference 1 | -0.010 (-0.050 to 0.027) | -2.51 (-4.76 to 0.21) |

### psga

| arm | n | left out | Spearman | bias | limits of agreement | median abs. error | band kappa | sens. at 15 | spec. at 15 |
|---|---|---|---|---|---|---|---|---|---|
| A0 | 285 | 0 | 0.523 (0.413 to 0.615) | -39.97 (-42.40 to -37.66) | -81.49 to 1.55 | 37.46 (34.49 to 40.10) | 0.069 (0.044 to 0.100) | 0.516 (0.458 to 0.576) | 1.000 (1.000 to 1.000) |
| A1-3 | 285 | 0 | 0.835 (0.780 to 0.877) | -17.09 (-18.62 to -15.53) | -43.28 to 9.10 | 16.06 (13.99 to 17.69) | 0.411 (0.322 to 0.498) | 0.865 (0.822 to 0.906) | 0.900 (0.667 to 1.000) |
| A1-4 | 285 | 0 | 0.769 (0.705 to 0.821) | -27.51 (-29.40 to -25.58) | -60.19 to 5.17 | 25.24 (22.93 to 27.09) | 0.185 (0.136 to 0.239) | 0.669 (0.613 to 0.729) | 1.000 (1.000 to 1.000) |
| A1-3g | 285 | 0 | 0.472 (0.351 to 0.579) | -32.21 (-34.68 to -29.80) | -74.18 to 9.76 | 26.85 (25.12 to 29.85) | 0.192 (0.132 to 0.255) | 0.771 (0.719 to 0.819) | 1.000 (1.000 to 1.000) |
| A1-4g | 285 | 0 | 0.523 (0.413 to 0.615) | -41.58 (-44.01 to -39.21) | -83.00 to -0.17 | 39.36 (36.49 to 42.21) | 0.053 (0.033 to 0.080) | 0.462 (0.402 to 0.523) | 1.000 (1.000 to 1.000) |
| A1-3S | 281 | no estimate 4 | 0.833 (0.781 to 0.877) | -5.87 (-7.80 to -3.96) | -38.99 to 27.24 | 10.21 (8.49 to 11.44) | 0.480 (0.381 to 0.574) | 0.911 (0.876 to 0.943) | 0.800 (0.500 to 1.000) |
| A2a | 285 | 0 | 0.835 (0.780 to 0.877) | -16.69 (-18.18 to -15.18) | -42.18 to 8.80 | 15.50 (14.01 to 17.32) | 0.449 (0.358 to 0.541) | 0.905 (0.868 to 0.939) | 0.800 (0.500 to 1.000) |
| A2b | 285 | 0 | 0.829 (0.777 to 0.870) | -3.08 (-5.65 to -0.18) | -51.03 to 44.87 | 12.73 (10.84 to 14.20) | 0.496 (0.407 to 0.580) | 0.924 (0.891 to 0.954) | 0.900 (0.667 to 1.000) |
| A2a-g | 285 | 0 | 0.472 (0.351 to 0.579) | -21.41 (-23.98 to -18.89) | -65.26 to 22.44 | 16.46 (12.85 to 18.71) | 0.327 (0.241 to 0.408) | 0.884 (0.842 to 0.920) | 0.800 (0.500 to 1.000) |
| A2b-g | 285 | 0 | 0.812 (0.757 to 0.855) | 3.35 (0.25 to 6.78) | -52.53 to 59.23 | 13.73 (11.98 to 16.94) | 0.508 (0.416 to 0.596) | 0.913 (0.877 to 0.945) | 0.900 (0.667 to 1.000) |
| A2c | 285 | 0 | 0.828 (0.776 to 0.869) | -2.93 (-5.53 to 0.00) | -51.56 to 45.71 | 12.43 (10.93 to 14.29) | 0.496 (0.407 to 0.580) | 0.924 (0.891 to 0.954) | 0.900 (0.667 to 1.000) |
| A2b-S | 281 | no estimate 4 | 0.825 (0.767 to 0.868) | 2.04 (-1.79 to 6.25) | -67.14 to 71.23 | 12.59 (11.18 to 14.87) | 0.496 (0.405 to 0.589) | 0.915 (0.881 to 0.947) | 0.800 (0.500 to 1.000) |

| arm, against A1-3 | n (both arms) | left out | Spearman difference | median abs. error difference |
|---|---|---|---|---|
| A0 | 285 | 0 | -0.311 (-0.410 to -0.227) | 21.40 (18.50 to 24.36) |
| A1-4 | 285 | 0 | -0.065 (-0.091 to -0.044) | 9.18 (8.09 to 10.48) |
| A1-3g | 285 | 0 | -0.363 (-0.483 to -0.262) | 10.79 (8.74 to 14.55) |
| A1-4g | 285 | 0 | -0.311 (-0.410 to -0.227) | 23.30 (20.40 to 26.49) |
| A1-3S | 281 | no estimate (A1-3S) 4 | -0.003 (-0.020 to 0.012) | -5.85 (-7.87 to -4.06) |
| A2a | 285 | 0 | 0.000 (0.000 to 0.000) | -0.56 (-1.65 to 0.79) |
| A2b | 285 | 0 | -0.006 (-0.027 to 0.015) | -3.33 (-5.25 to -1.10) |
| A2a-g | 285 | 0 | -0.363 (-0.483 to -0.262) | 0.40 (-3.21 to 3.26) |
| A2b-g | 285 | 0 | -0.023 (-0.058 to 0.008) | -2.33 (-4.70 to 1.41) |
| A2c | 285 | 0 | -0.007 (-0.029 to 0.015) | -3.62 (-5.27 to -1.13) |
| A2b-S | 281 | no estimate (A2b-S) 4 | -0.012 (-0.038 to 0.009) | -3.47 (-5.33 to -0.67) |

### ucd

| arm | n | left out | Spearman | bias | limits of agreement | median abs. error | band kappa | sens. at 15 | spec. at 15 |
|---|---|---|---|---|---|---|---|---|---|
| A0 | 25 | 0 | 0.719 (0.402 to 0.887) | -14.03 (-21.01 to -8.59) | -46.13 to 18.07 | 9.39 (5.78 to 12.56) | 0.165 (0.045 to 0.295) | 0.231 (0.000 to 0.500) | 1.000 (1.000 to 1.000) |
| A1-3 | 25 | 0 | 0.906 (0.753 to 0.963) | 1.86 (-0.95 to 4.54) | -12.67 to 16.39 | 5.22 (3.65 to 6.31) | 0.732 (0.530 to 0.889) | 0.923 (0.750 to 1.000) | 0.667 (0.385 to 0.917) |
| A1-4 | 25 | 0 | 0.821 (0.562 to 0.936) | -7.46 (-10.28 to -4.75) | -21.85 to 6.93 | 7.23 (4.78 to 9.35) | 0.419 (0.175 to 0.606) | 0.538 (0.273 to 0.800) | 0.833 (0.600 to 1.000) |
| A1-3g | 25 | 0 | 0.740 (0.446 to 0.898) | -6.95 (-14.22 to -1.53) | -39.56 to 25.65 | 4.20 (1.66 to 9.00) | 0.448 (0.204 to 0.658) | 0.846 (0.636 to 1.000) | 0.750 (0.500 to 1.000) |
| A1-4g | 25 | 0 | 0.719 (0.402 to 0.887) | -14.81 (-21.88 to -9.24) | -47.11 to 17.48 | 9.59 (5.96 to 12.76) | 0.103 (0.000 to 0.220) | 0.077 (0.000 to 0.250) | 1.000 (1.000 to 1.000) |
| A1-3S (+) | 25 | 0 | 0.892 (0.721 to 0.955) | 8.89 (4.62 to 12.97) | -13.11 to 30.89 | 9.00 (4.29 to 11.27) | 0.563 (0.332 to 0.757) | 0.923 (0.750 to 1.000) | 0.583 (0.308 to 0.857) |
| A2a | 25 | 0 | 0.906 (0.753 to 0.963) | 13.79 (10.14 to 17.63) | -6.13 to 33.71 | 12.19 (7.07 to 17.54) | 0.504 (0.270 to 0.716) | 1.000 (1.000 to 1.000) | 0.500 (0.222 to 0.800) |
| A2b | 25 | 0 | 0.904 (0.754 to 0.963) | 10.42 (6.73 to 14.31) | -9.52 to 30.36 | 7.05 (4.01 to 18.81) | 0.561 (0.332 to 0.766) | 1.000 (1.000 to 1.000) | 0.500 (0.222 to 0.778) |
| A2a-g | 25 | 0 | 0.740 (0.446 to 0.898) | 10.00 (2.53 to 16.31) | -26.03 to 46.02 | 14.04 (9.55 to 20.47) | 0.361 (0.118 to 0.580) | 1.000 (1.000 to 1.000) | 0.333 (0.083 to 0.611) |
| A2b-g | 25 | 0 | 0.898 (0.746 to 0.959) | 7.09 (3.28 to 10.94) | -12.39 to 26.58 | 6.28 (3.60 to 15.48) | 0.593 (0.357 to 0.790) | 0.923 (0.750 to 1.000) | 0.583 (0.273 to 0.857) |
| A2c | 25 | 0 | 0.905 (0.763 to 0.962) | 10.53 (6.78 to 14.46) | -9.76 to 30.81 | 7.55 (4.01 to 18.67) | 0.561 (0.332 to 0.766) | 1.000 (1.000 to 1.000) | 0.500 (0.222 to 0.778) |
| A2b-S (+) | 25 | 0 | 0.904 (0.752 to 0.963) | 11.04 (6.95 to 15.19) | -10.55 to 32.64 | 10.34 (5.17 to 16.43) | 0.591 (0.372 to 0.783) | 1.000 (1.000 to 1.000) | 0.500 (0.222 to 0.800) |

| arm, against A1-3 | n (both arms) | left out | Spearman difference | median abs. error difference |
|---|---|---|---|---|
| A0 | 25 | 0 | -0.187 (-0.500 to 0.003) | 4.17 (0.59 to 7.34) |
| A1-4 | 25 | 0 | -0.086 (-0.271 to 0.013) | 2.01 (-0.46 to 4.55) |
| A1-3g | 25 | 0 | -0.166 (-0.472 to 0.016) | -1.02 (-3.46 to 3.50) |
| A1-4g | 25 | 0 | -0.187 (-0.500 to 0.003) | 4.37 (1.29 to 8.00) |
| A1-3S (+) | 25 | 0 | -0.014 (-0.052 to 0.019) | 3.79 (-0.30 to 6.51) |
| A2a | 25 | 0 | 0.000 (0.000 to 0.000) | 6.97 (2.06 to 13.21) |
| A2b | 25 | 0 | -0.002 (-0.090 to 0.077) | 1.84 (-1.20 to 12.36) |
| A2a-g | 25 | 0 | -0.166 (-0.472 to 0.016) | 8.82 (4.06 to 14.79) |
| A2b-g | 25 | 0 | -0.008 (-0.115 to 0.096) | 1.06 (-1.47 to 9.25) |
| A2c | 25 | 0 | -0.001 (-0.087 to 0.078) | 2.34 (-1.18 to 12.34) |
| A2b-S (+) | 25 | 0 | -0.002 (-0.085 to 0.064) | 5.12 (0.54 to 10.81) |

### pooled

| arm | n | left out | Spearman | bias | limits of agreement | median abs. error | band kappa | sens. at 15 | spec. at 15 |
|---|---|---|---|---|---|---|---|---|---|
| A0 | 405 | no reference 1 | 0.677 (0.609 to 0.733) | -33.74 (-35.70 to -31.85) | -76.99 to 9.50 | 31.35 (27.94 to 34.23) | 0.154 (0.120 to 0.190) | 0.435 (0.386 to 0.487) | 1.000 (1.000 to 1.000) |
| A1-3 | 405 | no reference 1 | 0.869 (0.837 to 0.895) | -14.46 (-15.64 to -13.21) | -41.30 to 12.38 | 13.33 (11.73 to 14.63) | 0.543 (0.482 to 0.601) | 0.832 (0.792 to 0.869) | 0.830 (0.725 to 0.925) |
| A1-4 | 405 | no reference 1 | 0.824 (0.786 to 0.856) | -24.23 (-25.73 to -22.70) | -57.12 to 8.66 | 22.04 (20.32 to 23.69) | 0.293 (0.244 to 0.342) | 0.580 (0.532 to 0.628) | 0.962 (0.902 to 1.000) |
| A1-3g | 405 | no reference 1 | 0.626 (0.541 to 0.699) | -26.32 (-28.27 to -24.42) | -68.88 to 16.25 | 22.54 (19.91 to 24.19) | 0.332 (0.276 to 0.391) | 0.733 (0.684 to 0.777) | 0.887 (0.796 to 0.963) |
| A1-4g | 405 | no reference 1 | 0.677 (0.609 to 0.733) | -35.07 (-37.01 to -33.17) | -78.74 to 8.60 | 32.54 (29.91 to 36.12) | 0.128 (0.098 to 0.161) | 0.384 (0.335 to 0.435) | 1.000 (1.000 to 1.000) |
| A1-3S (+) | 401 | no estimate 4, no reference 1 | 0.866 (0.834 to 0.892) | -5.46 (-6.96 to -3.94) | -36.82 to 25.90 | 9.37 (8.49 to 10.74) | 0.585 (0.524 to 0.648) | 0.885 (0.852 to 0.917) | 0.774 (0.659 to 0.884) |
| A2a | 405 | no reference 1 | 0.841 (0.805 to 0.872) | -12.55 (-13.72 to -11.35) | -41.52 to 16.42 | 13.28 (12.36 to 14.55) | 0.562 (0.497 to 0.626) | 0.889 (0.853 to 0.922) | 0.755 (0.636 to 0.865) |
| A2b | 405 | no reference 1 | 0.862 (0.832 to 0.887) | -2.75 (-4.71 to -0.50) | -45.23 to 39.73 | 10.49 (8.79 to 11.99) | 0.620 (0.558 to 0.679) | 0.906 (0.874 to 0.936) | 0.774 (0.653 to 0.880) |
| A2a-g | 405 | no reference 1 | 0.577 (0.488 to 0.656) | -15.17 (-17.20 to -13.27) | -59.48 to 29.15 | 12.41 (11.19 to 14.39) | 0.448 (0.375 to 0.519) | 0.895 (0.860 to 0.925) | 0.660 (0.534 to 0.780) |
| A2b-g | 405 | no reference 1 | 0.867 (0.838 to 0.889) | 1.49 (-0.82 to 4.00) | -47.52 to 50.51 | 11.05 (10.12 to 12.36) | 0.608 (0.546 to 0.665) | 0.895 (0.859 to 0.926) | 0.774 (0.659 to 0.885) |
| A2c | 405 | no reference 1 | 0.861 (0.830 to 0.886) | -2.60 (-4.59 to -0.33) | -45.70 to 40.49 | 10.72 (8.85 to 12.25) | 0.620 (0.557 to 0.677) | 0.909 (0.878 to 0.938) | 0.774 (0.653 to 0.880) |
| A2b-S (+) | 401 | no estimate 4, no reference 1 | 0.861 (0.830 to 0.885) | 0.62 (-2.15 to 3.64) | -59.32 to 60.56 | 11.08 (9.36 to 12.32) | 0.618 (0.562 to 0.680) | 0.899 (0.867 to 0.929) | 0.755 (0.643 to 0.867) |

| arm, against A1-3 | n (both arms) | left out | Spearman difference | median abs. error difference |
|---|---|---|---|---|
| A0 | 405 | no reference 1 | -0.192 (-0.255 to -0.140) | 18.02 (14.94 to 20.53) |
| A1-4 | 405 | no reference 1 | -0.045 (-0.059 to -0.031) | 8.71 (7.61 to 9.91) |
| A1-3g | 405 | no reference 1 | -0.243 (-0.325 to -0.172) | 9.20 (6.90 to 11.10) |
| A1-4g | 405 | no reference 1 | -0.192 (-0.255 to -0.140) | 19.20 (16.95 to 22.40) |
| A1-3S (+) | 401 | no estimate (A1-3S) 4, no reference 1 | -0.004 (-0.013 to 0.004) | -3.96 (-5.19 to -2.29) |
| A2a | 405 | no reference 1 | -0.027 (-0.037 to -0.019) | -0.06 (-0.93 to 1.31) |
| A2b | 405 | no reference 1 | -0.006 (-0.018 to 0.007) | -2.84 (-4.67 to -1.03) |
| A2a-g | 405 | no reference 1 | -0.291 (-0.377 to -0.214) | -0.92 (-2.50 to 1.02) |
| A2b-g | 405 | no reference 1 | -0.002 (-0.019 to 0.015) | -2.28 (-3.76 to -0.28) |
| A2c | 405 | no reference 1 | -0.008 (-0.021 to 0.006) | -2.61 (-4.80 to -0.79) |
| A2b-S (+) | 401 | no estimate (A2b-S) 4, no reference 1 | -0.009 (-0.023 to 0.003) | -2.25 (-3.97 to -0.48) |

## Splits, pooled, point figures

| split | arm | n | left out | bias | median abs. error |
|---|---|---|---|---|---|
| reference under 5 | A0 | 19 | 0 | -1.91 | 1.94 |
| reference under 5 | A1-3 | 19 | 0 | 0.58 | 1.19 |
| reference under 5 | A1-4 | 19 | 0 | -1.79 | 2.91 |
| reference under 5 | A1-3g | 19 | 0 | 0.25 | 1.16 |
| reference under 5 | A1-4g | 19 | 0 | -1.99 | 1.34 |
| reference under 5 | A1-3S (+) | 19 | 0 | 1.29 | 1.63 |
| reference under 5 | A2a | 19 | 0 | 2.49 | 2.41 |
| reference under 5 | A2b | 19 | 0 | 2.80 | 1.73 |
| reference under 5 | A2a-g | 19 | 0 | 4.58 | 2.25 |
| reference under 5 | A2b-g | 19 | 0 | 3.26 | 2.44 |
| reference under 5 | A2c | 19 | 0 | 2.84 | 1.75 |
| reference under 5 | A2b-S (+) | 19 | 0 | 2.79 | 1.55 |
| reference 5 to under 15 | A0 | 34 | 0 | -7.04 | 7.18 |
| reference 5 to under 15 | A1-3 | 34 | 0 | -0.89 | 4.94 |
| reference 5 to under 15 | A1-4 | 34 | 0 | -6.28 | 7.07 |
| reference 5 to under 15 | A1-3g | 34 | 0 | -2.33 | 4.51 |
| reference 5 to under 15 | A1-4g | 34 | 0 | -7.37 | 7.48 |
| reference 5 to under 15 | A1-3S (+) | 34 | 0 | 1.31 | 4.86 |
| reference 5 to under 15 | A2a | 34 | 0 | 3.69 | 4.49 |
| reference 5 to under 15 | A2b | 34 | 0 | 3.16 | 4.16 |
| reference 5 to under 15 | A2a-g | 34 | 0 | 6.46 | 6.40 |
| reference 5 to under 15 | A2b-g | 34 | 0 | 2.55 | 4.29 |
| reference 5 to under 15 | A2c | 34 | 0 | 3.11 | 4.34 |
| reference 5 to under 15 | A2b-S (+) | 34 | 0 | 3.09 | 4.78 |
| reference 15 to under 30 | A0 | 64 | 0 | -16.29 | 16.00 |
| reference 15 to under 30 | A1-3 | 64 | 0 | -7.76 | 9.19 |
| reference 15 to under 30 | A1-4 | 64 | 0 | -15.38 | 15.11 |
| reference 15 to under 30 | A1-3g | 64 | 0 | -9.72 | 10.62 |
| reference 15 to under 30 | A1-4g | 64 | 0 | -16.84 | 16.71 |
| reference 15 to under 30 | A1-3S (+) | 63 | no estimate 1 | -4.85 | 7.81 |
| reference 15 to under 30 | A2a | 64 | 0 | -3.59 | 7.80 |
| reference 15 to under 30 | A2b | 64 | 0 | -2.71 | 6.59 |
| reference 15 to under 30 | A2a-g | 64 | 0 | -0.27 | 6.39 |
| reference 15 to under 30 | A2b-g | 64 | 0 | -3.37 | 6.76 |
| reference 15 to under 30 | A2c | 64 | 0 | -2.58 | 6.55 |
| reference 15 to under 30 | A2b-S (+) | 63 | no estimate 1 | -2.78 | 6.24 |
| reference 30 and over | A0 | 288 | 0 | -42.87 | 39.44 |
| reference 30 and over | A1-3 | 288 | 0 | -18.55 | 17.57 |
| reference 30 and over | A1-4 | 288 | 0 | -29.79 | 27.97 |
| reference 30 and over | A1-3g | 288 | 0 | -34.59 | 29.46 |
| reference 30 and over | A1-4g | 288 | 0 | -44.57 | 41.19 |
| reference 30 and over | A1-3S (+) | 285 | no estimate 3 | -6.85 | 11.44 |
| reference 30 and over | A2a | 288 | 0 | -17.46 | 17.20 |
| reference 30 and over | A2b | 288 | 0 | -3.82 | 13.56 |
| reference 30 and over | A2a-g | 288 | 0 | -22.33 | 17.83 |
| reference 30 and over | A2b-g | 288 | 0 | 2.34 | 16.22 |
| reference 30 and over | A2c | 288 | 0 | -3.64 | 13.73 |
| reference 30 and over | A2b-S (+) | 285 | no estimate 3 | 0.93 | 14.87 |
| measured share 95 % and over | A0 | 372 | 0 | -35.09 | 32.43 |
| measured share 95 % and over | A1-3 | 372 | 0 | -15.12 | 14.00 |
| measured share 95 % and over | A1-4 | 372 | 0 | -25.10 | 22.82 |
| measured share 95 % and over | A1-3g | 372 | 0 | -27.49 | 23.41 |
| measured share 95 % and over | A1-4g | 372 | 0 | -36.48 | 34.66 |
| measured share 95 % and over | A1-3S (+) | 368 | no estimate 4 | -5.51 | 9.58 |
| measured share 95 % and over | A2a | 372 | 0 | -13.41 | 14.05 |
| measured share 95 % and over | A2b | 372 | 0 | -3.05 | 10.86 |
| measured share 95 % and over | A2a-g | 372 | 0 | -16.28 | 12.64 |
| measured share 95 % and over | A2b-g | 372 | 0 | 1.52 | 11.51 |
| measured share 95 % and over | A2c | 372 | 0 | -2.93 | 10.95 |
| measured share 95 % and over | A2b-S (+) | 368 | no estimate 4 | 0.73 | 11.44 |
| measured share under 95 % | A0 | 33 | no reference 1 | -18.55 | 18.66 |
| measured share under 95 % | A1-3 | 33 | no reference 1 | -7.03 | 6.46 |
| measured share under 95 % | A1-4 | 33 | no reference 1 | -14.38 | 10.65 |
| measured share under 95 % | A1-3g | 33 | no reference 1 | -13.10 | 10.77 |
| measured share under 95 % | A1-4g | 33 | no reference 1 | -19.21 | 19.06 |
| measured share under 95 % | A1-3S (+) | 33 | no reference 1 | -4.91 | 7.18 |
| measured share under 95 % | A2a | 33 | no reference 1 | -2.90 | 5.99 |
| measured share under 95 % | A2b | 33 | no reference 1 | 0.63 | 3.73 |
| measured share under 95 % | A2a-g | 33 | no reference 1 | -2.58 | 7.77 |
| measured share under 95 % | A2b-g | 33 | no reference 1 | 1.18 | 6.85 |
| measured share under 95 % | A2c | 33 | no reference 1 | 1.05 | 6.03 |
| measured share under 95 % | A2b-S (+) | 33 | no reference 1 | -0.68 | 5.84 |

## Against the secondary reference (no refit), point figures

| group | arm | n | left out | Spearman | bias | median abs. error | band kappa |
|---|---|---|---|---|---|---|---|
| isl | A0 | 96 | 0 | 0.715 | -13.67 | 10.63 | 0.206 |
| isl | A1-3 | 96 | 0 | 0.794 | -4.22 | 5.55 | 0.544 |
| isl | A1-4 | 96 | 0 | 0.756 | -12.17 | 10.12 | 0.265 |
| isl | A1-3g | 96 | 0 | 0.743 | -7.10 | 5.87 | 0.439 |
| isl | A1-4g | 96 | 0 | 0.715 | -14.28 | 11.73 | 0.191 |
| isl | A1-3S (+) | 96 | 0 | 0.770 | -1.34 | 5.17 | 0.540 |
| isl | A2a | 96 | 0 | 0.794 | -0.40 | 5.19 | 0.567 |
| isl | A2b | 96 | 0 | 0.803 | 1.40 | 4.44 | 0.615 |
| isl | A2a-g | 96 | 0 | 0.743 | 3.64 | 6.16 | 0.474 |
| isl | A2b-g | 96 | 0 | 0.800 | 1.07 | 5.30 | 0.563 |
| isl | A2c | 96 | 0 | 0.793 | 1.55 | 4.39 | 0.612 |
| isl | A2b-S (+) | 96 | 0 | 0.779 | 0.25 | 4.63 | 0.599 |
| psga | A0 | 285 | 0 | 0.520 | -35.60 | 32.64 | 0.084 |
| psga | A1-3 | 285 | 0 | 0.843 | -12.72 | 12.26 | 0.484 |
| psga | A1-4 | 285 | 0 | 0.783 | -23.14 | 20.85 | 0.225 |
| psga | A1-3g | 285 | 0 | 0.461 | -27.84 | 22.54 | 0.235 |
| psga | A1-4g | 285 | 0 | 0.520 | -37.22 | 34.31 | 0.065 |
| psga | A1-3S | 281 | no estimate 4 | 0.838 | -1.53 | 9.74 | 0.541 |
| psga | A2a | 285 | 0 | 0.843 | -12.32 | 11.19 | 0.505 |
| psga | A2b | 285 | 0 | 0.848 | 1.29 | 10.63 | 0.554 |
| psga | A2a-g | 285 | 0 | 0.461 | -17.04 | 11.84 | 0.370 |
| psga | A2b-g | 285 | 0 | 0.832 | 7.72 | 13.19 | 0.566 |
| psga | A2c | 285 | 0 | 0.846 | 1.44 | 10.84 | 0.554 |
| psga | A2b-S | 281 | no estimate 4 | 0.843 | 6.39 | 10.91 | 0.570 |
| ucd | A0 | 25 | 0 | 0.616 | -10.84 | 7.86 | 0.249 |
| ucd | A1-3 | 25 | 0 | 0.862 | 5.06 | 6.04 | 0.647 |
| ucd | A1-4 | 25 | 0 | 0.774 | -4.27 | 5.60 | 0.565 |
| ucd | A1-3g | 25 | 0 | 0.647 | -3.76 | 4.46 | 0.428 |
| ucd | A1-4g | 25 | 0 | 0.616 | -11.62 | 8.06 | 0.242 |
| ucd | A1-3S (+) | 25 | 0 | 0.831 | 12.09 | 10.48 | 0.449 |
| ucd | A2a | 25 | 0 | 0.862 | 16.99 | 18.03 | 0.349 |
| ucd | A2b | 25 | 0 | 0.859 | 13.61 | 10.05 | 0.389 |
| ucd | A2a-g | 25 | 0 | 0.647 | 13.19 | 14.68 | 0.231 |
| ucd | A2b-g | 25 | 0 | 0.842 | 10.29 | 7.09 | 0.471 |
| ucd | A2c | 25 | 0 | 0.861 | 13.72 | 10.20 | 0.389 |
| ucd | A2b-S (+) | 25 | 0 | 0.842 | 14.24 | 10.68 | 0.409 |
| pooled | A0 | 406 | 0 | 0.668 | -28.89 | 25.62 | 0.201 |
| pooled | A1-3 | 406 | 0 | 0.869 | -9.62 | 9.02 | 0.617 |
| pooled | A1-4 | 406 | 0 | 0.829 | -19.39 | 16.85 | 0.375 |
| pooled | A1-3g | 406 | 0 | 0.610 | -21.45 | 16.91 | 0.399 |
| pooled | A1-4g | 406 | 0 | 0.668 | -30.22 | 27.83 | 0.171 |
| pooled | A1-3S (+) | 402 | no estimate 4 | 0.866 | -0.64 | 8.48 | 0.625 |
| pooled | A2a | 406 | 0 | 0.838 | -7.70 | 9.92 | 0.597 |
| pooled | A2b | 406 | 0 | 0.865 | 2.07 | 8.55 | 0.632 |
| pooled | A2a-g | 406 | 0 | 0.553 | -10.29 | 10.69 | 0.441 |
| pooled | A2b-g | 406 | 0 | 0.870 | 6.30 | 10.09 | 0.637 |
| pooled | A2c | 406 | 0 | 0.863 | 2.22 | 8.52 | 0.631 |
| pooled | A2b-S (+) | 402 | no estimate 4 | 0.865 | 5.41 | 9.15 | 0.642 |
