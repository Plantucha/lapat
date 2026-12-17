# Result: Lapat, the blind read (restricted cohorts)

Written 16 December 2026, 20:05 (UTC). Pre-statement of the read:
[`2026-12-16-lapat-blind-read-prestatement.md`](2026-12-16-lapat-blind-read-prestatement.md) (stamped 16 December
2026, 11:34 UTC). Study text:
[`2026-12-15-lapat-apnoea-severity-prestatement.md`](2026-12-15-lapat-apnoea-severity-prestatement.md). Author: Michal
Planicka.

This is the result of the one blind read of the study: section 8 of the study text, with the details that the
pre-statement of the read fixes. Every estimator was frozen before the read (rule 6.4 of the study text). Nothing was
fitted, chosen or changed on a cohort of this read.

## The read

- The scoring session ran the read. The author did not run it. The author has opened one file of it: the pooled
  tables. The file with one line for each recording stays with the scoring session and is not published.
- The scoring session states:
  - The runner ran in a clean checkout of the release repository at commit `212725d`. The code of that commit equals
    the code of commit `85335db`, which holds the stamped pre-statement of the read; the two differ only in the file
    of attributions and in upgraded proofs of the time stamps.
  - The mode `real` started once, on 16 December 2026 at 17:53:25 UTC (the marker file holds that time), and ended
    with status 0 at 18:53 UTC. No run stopped before the marker.
  - The mode `check` ran to its end two times before the read, each time with no fault. The first came before the
    series files of MESA were written again (next point) and named them absent; the second came after.
  - **A difference from the stamped text: a fix of the series builder.** The builder of the series files is a tool of
    the scoring session and not a file of the release. It took the pulse channel by a match on a part of the label,
    and in MESA that match picked a pressure channel of 32 Hz. It was repaired on 16 December 2026 at 16:51 UTC,
    before the read: it now takes the exact pulse label first. All 2056 series files of MESA were written again after
    the repair. The five other cohorts kept their files: a census of the headers of their signal files shows that
    their pulse labels do not change under the new rule. The pre-statement names no such repair.
  - **A second difference: the reader at two commits.** Section 4 of the pre-statement names one shipped reader. The
    series files of five cohorts were written with the reader at commit `a7e559f28` of the Tepna repository, those of
    MESA with the reader at commit `caa9f32b0`. The change between the two adds a pass for an exact label to the
    function that finds a signal. Over the headers of 14506 signal files the two commits pick the same labels, but for
    the pulse of MESA.
  - Both differences touch the pulse series only, and only in MESA. The pulse enters the artifact gate and the pulse
    term, so six arms read it: A0, A1-3g, A1-4g, A2a-g, A2b-g and A2c. The arms A1-3, A1-4, A2a and A2b do not read
    it. Test Q1 does not read the pulse. Test Q2 does, through A0 on the recordings of MESA.
  - Before the repair, the old builder refused every file of MESA that it read, at its check of the stored rate; it
    was stopped after 636 refusals. So no series with the pressure channel as the pulse entered a figure. Without the
    repair MESA would have had no stored series. The line with MESA left out, in the block with one stratum left out,
    is that case.
  - The recordings with no stored series: the local copy of the data holds no signal file for those lines. The cause
    was not traced.
  - The file of the pooled tables that the author read is the file of the run.
- The tables below are the file that the read wrote (SHA-256
  `7b0718c986847b18b15062faee688a8ab3f33c97ee5123056f3562fa56af74e5`), without its title line. Nothing else is
  changed, and no figure is typed again. Its first paragraph names the hashes of the pre-statement, of the table of
  recordings, of the five frozen objects and of the four code files, as the runner found them at its start gates.
- The table of the scoring session has 15181 recordings. 793 were left out before any estimate: 118 of CFS are under
  18, and 675 have no stored series (668 of them in SHHS visit 1). No recording was left out for the floor of 2 h of
  measured oximetry. **14388 recordings of 10601 persons enter**, in 6 cohorts of 4 studies. In CFS the unit that is
  drawn is the family (section 2 of the pre-statement).
- 58 recordings that enter have no primary reference (39 of MrOS visit 1 and 19 of MrOS visit 2) and are in no test of
  it: 14330 recordings of 10570 persons are in the two primary tests.

## The two primary tests (rule 8.4)

Each test has a two-sided 97.5 % interval from 2000 resamples of persons within study.

- **Q1: does the formula of four terms (A2b) rank better than the plain 3 % dip count (A1-3)? No.** Spearman of A2b
  minus Spearman of A1-3: -0.005 (-0.008 to -0.002). The whole interval lies under zero: on these cohorts the formula
  ranks a little worse than the plain count. By rule 8.5, A2b is reported as a negative result.
- **Q2: does the refitted dip count (A2a) have a smaller median absolute error than the shipped estimate (A0)? Yes.**
  Median absolute error of A0 minus that of A2a: 4.48 (4.22 to 4.72) events an hour.
- The bias condition of rule 8.5, on the 3044 recordings of test Q1 with a reference of 30 or over: A2b -10.60, A1-3
  -15.68. It holds. It does not decide here, because Q1 is no.
- **Recommended by rule 8.5: A2a**, the refitted dip count.

## One stratum left out (descriptive)

Rule 8.5 does not read this block. In each of the four lines Q1 is no, Q2 is yes and the bias condition holds. SHHS is
the largest study and is not blind for the plain 3 % count (section 0 of the pre-statement). With SHHS left out, 6543
recordings stay: the Q1 difference is -0.002 (-0.007 to 0.003) and its interval holds zero; the Q2 difference is 4.74
(4.39 to 5.20). In the three other lines the Q1 interval lies under zero. The line with MESA left out (Q1 -0.008
(-0.011 to -0.004), Q2 4.03 (3.77 to 4.25)) is also the read without the series files that were written again (section
"The read").

## What the descriptive figures show

All of this is descriptive (rule 8.6). The intervals are 95 % intervals from the same resamples, and nothing is
corrected for the number of comparisons. A bias is estimate minus reference, in events an hour.

- **The shipped estimate reads low.** A0, pooled: bias -11.88 (-12.09 to -11.68), median absolute error 8.90 (8.70 to
  9.09), sensitivity at a reference of 15: 0.298 (0.286 to 0.309).
- **The refit moves the bias, not the rank.** A2a is a rising function of the plain 3 % count (one term, fitted on a
  log scale), so the two rank the recordings in the same order. Pooled bias: A1-3 -4.77 (-4.93 to -4.61), A2a 0.27
  (0.12 to 0.41). The pooled median absolute error of A2a is not smaller than that of the plain count: A2a minus A1-3
  is 0.12 (0.00 to 0.24). Rule 8.5 recommends A2a over the shipped estimate A0; it holds no test of A2a against the
  plain count.
- **A2a differs between cohorts.** Its bias runs from -4.62 (MESA) to 4.48 (CFS). Against the plain count, its median
  absolute error is smaller in MESA (-2.75 (-3.10 to -2.39)) and SHHS visit 1 (-0.22 (-0.41 to -0.05)), larger in CFS
  (2.51 (2.06 to 2.79)), MrOS visit 1 (0.82 (0.55 to 1.09)) and SHHS visit 2 (1.18 (0.96 to 1.43)), and has an
  interval that holds zero in MrOS visit 2 (0.42 (-0.13 to 0.93)).
- **At the low end A2a reads high, at the severe end low.** Reference under 5 (2245 recordings): bias 4.83. Reference
  of 30 or over (3044 recordings): bias -8.35 for A2a, -15.68 for the plain count, -27.42 for the shipped estimate. At
  a reference of 15, pooled, A2a has a sensitivity of 0.900 (0.893 to 0.907) and a specificity of 0.748 (0.738 to
  0.759); the plain count has 0.718 (0.707 to 0.729) and 0.929 (0.923 to 0.935).
- **The formula A2b, the negative result.** Besides Q1: its pooled median absolute error against the plain count
  differs by 0.11 (-0.01 to 0.22), an interval that holds zero. The arm with the pulse term (A2c) gives the same rank
  difference as A2b (-0.005 (-0.008 to -0.002)); 3 recordings have no pulse series and no A2c estimate.
- **The gated formula A2b-g has the largest pooled Spearman and the smallest pooled median absolute error of the ten
  arms.** Against the plain count: Spearman difference 0.024 (0.020 to 0.027), difference of the median absolute error
  -0.57 (-0.67 to -0.47). A2b-g is a secondary arm. No rule of the study chooses it, and this read cannot: it was seen
  after the read. It is a question for a later study with its own pre-statement.
- **The artifact gate.** The 3 % count with the gate (A1-3g) against the count without it, pooled: Spearman difference
  0.014 (0.011 to 0.016), difference of the median absolute error 0.56 (0.47 to 0.64). Both intervals lie above zero:
  a little more rank and a larger error. By cohort the Spearman difference runs from -0.007 (MESA) to 0.025 (CFS). The
  result text of the fit side shows a large loss of rank with the gate on the open sets; it is not seen on these
  cohorts. The gate reads the pulse: in MESA its figures rest on the pulse series that the repaired builder wrote
  (section "The read").
- **Against the secondary reference (the 4 % rule) the order turns.** Pooled, the shipped estimate has the smallest
  median absolute error of the ten arms (2.26; bias -4.32). Every fitted arm reads high there (A2a: bias 7.84, median
  absolute error 8.34). The fitted arms were fitted on the open sets, to the primary reference of the fit side (result
  text of the fit side), and no arm was refitted for this table (section 8 of the pre-statement).

## Limits

- Four research studies, not clinic samples; no clinic set and no open set is in the read (section 2 of the
  pre-statement). The persons are mostly old: 9254 of the recordings with a primary reference are of persons of 65 or
  over, and 202 of persons under 40.
- SHHS is not blind for the plain 3 % count against the primary reference. The block with one stratum left out shows
  what stays without it.
- 675 recordings of the table have no stored series and are in no figure; most are of SHHS visit 1.
- The reference of MrOS visit 2 is the nearest stored index of that visit, not the harmonised one (section 3 of the
  pre-statement). The tables show that visit apart.
- The cohorts of the read have an oximeter status channel in part; the open sets of the fit side have none (section 4
  of the pre-statement). This is stated and not corrected.
- One night for each recording. An index of one night differs from night to night and between scorers; the read does
  not measure that spread.
- The estimators are research code. They are not a medical device and give no diagnosis.
- The comparison of the constant of this study with the constants of the Tepna refit (rule 8.8 of the study text) is
  made by the coordinator before a release. It is not made yet.

## Tables of the read

The cohorts: `cfs` is CFS, `mesa` is MESA, `mros1` is MrOS visit 1, `mros2` is MrOS visit 2, `shhs1` is SHHS visit 1
and `shhs2` is SHHS visit 2. A stratum is one study. The arms are those of section 4 of the study text. An index is in
events an hour; a bias is estimate minus reference.

Pre-statement of the read sha256 ab6016b544fc975340460764f8a4b7b59e39ecb423ba72aaf09cd075c02deb5a (the stamp tool verifies the text). Table sha256 2349e7c5d30910fdb5a144dc48cc130bfe860e034e3da13809eaa799b837259f, lines 15181. Frozen objects (sha256, equal to the pinned values): A2a dbdeaf170c54ceaa, A2b c376104d90bc576e, A2a-g d451cd17dd0dfaf6, A2b-g 6810742ec17f6000, A2c 3e2e9267e723bed9. Code files (sha256, named by the pre-statement): run_blind.py 28022acf3ffe273f, est.py 60b089d34f7fa864, fit.py 73cf5709a8f86712, score.py 46e1b070e337afd6.

Recordings that enter: 14388, of 10601 persons, in 6 cohorts and 4 strata. Resamples: 2000, seed 20261215, persons drawn again within each stratum. Level of the two primary tests: 97.5 %; of every other interval: 95 %. A group with fewer than 10 recordings gets no figure.

## Recordings left out before any estimate

| cohort | reason | recordings |
|---|---|---|
| cfs | no stored series | 2 |
| cfs | under 18 | 118 |
| mesa | no stored series | 1 |
| mros1 | no stored series | 4 |
| shhs1 | no stored series | 668 |

## Primary tests (rule 8.4) and the recommendation (rule 8.5)

| test | recordings | persons | left out | difference (97.5 % interval) | answer |
|---|---|---|---|---|---|
| Q1: Spearman of A2b minus Spearman of A1-3 | 14330 | 10570 | no reference 58 | -0.005 (-0.008 to -0.002) | no |
| Q2: median absolute error of A0 minus that of A2a | 14330 | 10570 | no reference 58 | 4.48 (4.22 to 4.72) | yes |

Bias at a reference of 30 or over, on the 3044 recordings of test Q1 in that band: A2b -10.60, A1-3 -15.68. The bias condition holds.

Recommended by rule 8.5: **A2a**.

## The primary tests with one stratum left out (descriptive)

Rule 8.5 does not read this block. Each line holds the two tests of rule 8.4 on the recordings of all strata but the one that the line names.

| stratum left out | Q1: recordings | Q1: difference (97.5 % interval) | Q2: recordings | Q2: difference (97.5 % interval) | bias condition |
|---|---|---|---|---|---|
| cfs | 13718 | -0.004 (-0.007 to -0.001) | 13718 | 4.69 (4.47 to 4.94) | holds |
| mesa | 12274 | -0.008 (-0.011 to -0.004) | 12274 | 4.03 (3.77 to 4.25) | holds |
| mros | 10455 | -0.005 (-0.008 to -0.002) | 10455 | 4.53 (4.26 to 4.83) | holds |
| shhs | 6543 | -0.002 (-0.007 to 0.003) | 6543 | 4.74 (4.39 to 5.20) | holds |

## Figures against the primary reference (descriptive)

### cfs

| arm | n | left out | Spearman | bias | limits of agreement | median abs. error | band kappa | sens. at 15 | spec. at 15 |
|---|---|---|---|---|---|---|---|---|---|
| A0 | 612 | 0 | 0.841 (0.809 to 0.867) | -8.46 (-9.78 to -7.32) | -32.90 to 15.99 | 4.24 (3.48 to 5.24) | 0.446 (0.400 to 0.487) | 0.337 (0.268 to 0.403) | 0.995 (0.988 to 1.000) |
| A1-3 | 612 | 0 | 0.846 (0.815 to 0.872) | -0.26 (-1.24 to 0.61) | -18.27 to 17.76 | 3.19 (2.92 to 3.70) | 0.628 (0.582 to 0.669) | 0.796 (0.739 to 0.851) | 0.894 (0.857 to 0.929) |
| A1-4 | 612 | 0 | 0.781 (0.739 to 0.815) | -5.81 (-6.96 to -4.81) | -27.25 to 15.62 | 3.50 (2.97 to 4.56) | 0.533 (0.478 to 0.576) | 0.464 (0.397 to 0.530) | 0.978 (0.964 to 0.990) |
| A1-3g | 612 | 0 | 0.871 (0.845 to 0.893) | -4.24 (-5.40 to -3.23) | -26.12 to 17.64 | 2.78 (2.31 to 3.29) | 0.616 (0.574 to 0.652) | 0.628 (0.562 to 0.695) | 0.957 (0.934 to 0.977) |
| A1-4g | 612 | 0 | 0.841 (0.809 to 0.867) | -9.02 (-10.36 to -7.83) | -34.19 to 16.15 | 4.50 (3.75 to 5.42) | 0.404 (0.360 to 0.443) | 0.291 (0.224 to 0.355) | 0.995 (0.988 to 1.000) |
| A2a | 612 | 0 | 0.846 (0.815 to 0.872) | 4.48 (3.54 to 5.37) | -13.30 to 22.25 | 5.70 (5.22 to 6.07) | 0.503 (0.460 to 0.547) | 0.969 (0.944 to 0.990) | 0.733 (0.685 to 0.781) |
| A2b | 612 | 0 | 0.846 (0.812 to 0.871) | 3.97 (2.99 to 4.83) | -14.23 to 22.17 | 6.00 (5.51 to 6.49) | 0.484 (0.442 to 0.529) | 0.939 (0.906 to 0.967) | 0.719 (0.672 to 0.764) |
| A2a-g | 612 | 0 | 0.871 (0.845 to 0.893) | 4.45 (3.47 to 5.36) | -15.45 to 24.35 | 5.80 (4.96 to 6.31) | 0.549 (0.511 to 0.588) | 0.974 (0.952 to 0.994) | 0.736 (0.688 to 0.782) |
| A2b-g | 612 | 0 | 0.882 (0.855 to 0.903) | 3.13 (2.17 to 4.03) | -16.12 to 22.37 | 4.36 (3.82 to 4.92) | 0.590 (0.550 to 0.631) | 0.913 (0.874 to 0.949) | 0.834 (0.798 to 0.870) |
| A2c | 612 | 0 | 0.846 (0.812 to 0.871) | 3.98 (3.00 to 4.84) | -14.22 to 22.17 | 5.97 (5.51 to 6.50) | 0.484 (0.442 to 0.529) | 0.939 (0.906 to 0.967) | 0.719 (0.672 to 0.764) |

| arm, against A1-3 | n (both arms) | left out | Spearman difference | median abs. error difference |
|---|---|---|---|---|
| A0 | 612 | 0 | -0.005 (-0.021 to 0.012) | 1.05 (0.34 to 1.98) |
| A1-4 | 612 | 0 | -0.065 (-0.082 to -0.050) | 0.31 (-0.24 to 1.29) |
| A1-3g | 612 | 0 | 0.025 (0.011 to 0.040) | -0.40 (-0.81 to -0.02) |
| A1-4g | 612 | 0 | -0.005 (-0.021 to 0.012) | 1.32 (0.67 to 2.25) |
| A2a | 612 | 0 | 0.000 (0.000 to 0.000) | 2.51 (2.06 to 2.79) |
| A2b | 612 | 0 | -0.001 (-0.014 to 0.012) | 2.81 (2.35 to 3.21) |
| A2a-g | 612 | 0 | 0.025 (0.011 to 0.040) | 2.61 (1.78 to 3.11) |
| A2b-g | 612 | 0 | 0.035 (0.022 to 0.049) | 1.17 (0.67 to 1.67) |
| A2c | 612 | 0 | -0.001 (-0.014 to 0.012) | 2.78 (2.35 to 3.22) |

### mesa

| arm | n | left out | Spearman | bias | limits of agreement | median abs. error | band kappa | sens. at 15 | spec. at 15 |
|---|---|---|---|---|---|---|---|---|---|
| A0 | 2056 | 0 | 0.838 (0.821 to 0.853) | -15.26 (-15.78 to -14.72) | -40.04 to 9.52 | 11.97 (11.48 to 12.61) | 0.246 (0.228 to 0.264) | 0.319 (0.294 to 0.345) | 1.000 (1.000 to 1.000) |
| A1-3 | 2056 | 0 | 0.870 (0.855 to 0.882) | -9.45 (-9.86 to -9.01) | -29.16 to 10.27 | 7.21 (6.74 to 7.62) | 0.508 (0.484 to 0.531) | 0.619 (0.592 to 0.647) | 0.981 (0.971 to 0.989) |
| A1-4 | 2056 | 0 | 0.843 (0.827 to 0.857) | -15.24 (-15.76 to -14.71) | -39.43 to 8.95 | 12.14 (11.68 to 12.82) | 0.238 (0.221 to 0.256) | 0.308 (0.283 to 0.334) | 1.000 (1.000 to 1.000) |
| A1-3g | 2056 | 0 | 0.863 (0.848 to 0.875) | -10.36 (-10.82 to -9.88) | -31.78 to 11.06 | 7.72 (7.31 to 8.02) | 0.474 (0.450 to 0.495) | 0.596 (0.569 to 0.624) | 0.983 (0.974 to 0.991) |
| A1-4g | 2056 | 0 | 0.838 (0.821 to 0.853) | -16.07 (-16.62 to -15.51) | -41.75 to 9.61 | 12.72 (12.07 to 13.34) | 0.208 (0.191 to 0.225) | 0.273 (0.249 to 0.298) | 1.000 (1.000 to 1.000) |
| A2a | 2056 | 0 | 0.870 (0.855 to 0.882) | -4.62 (-5.02 to -4.22) | -23.05 to 13.80 | 4.46 (4.18 to 4.75) | 0.655 (0.632 to 0.676) | 0.799 (0.776 to 0.821) | 0.906 (0.885 to 0.925) |
| A2b | 2056 | 0 | 0.868 (0.854 to 0.881) | -5.13 (-5.56 to -4.71) | -24.33 to 14.06 | 4.52 (4.23 to 4.84) | 0.640 (0.618 to 0.662) | 0.783 (0.760 to 0.806) | 0.912 (0.892 to 0.931) |
| A2a-g | 2056 | 0 | 0.863 (0.848 to 0.875) | 0.33 (-0.10 to 0.74) | -18.84 to 19.50 | 4.90 (4.56 to 5.19) | 0.664 (0.641 to 0.686) | 0.886 (0.869 to 0.904) | 0.777 (0.750 to 0.805) |
| A2b-g | 2056 | 0 | 0.881 (0.867 to 0.892) | -3.09 (-3.56 to -2.61) | -25.14 to 18.97 | 4.36 (4.16 to 4.63) | 0.661 (0.638 to 0.683) | 0.771 (0.747 to 0.794) | 0.932 (0.914 to 0.948) |
| A2c | 2056 | 0 | 0.868 (0.854 to 0.881) | -5.12 (-5.54 to -4.70) | -24.30 to 14.06 | 4.50 (4.23 to 4.84) | 0.640 (0.617 to 0.661) | 0.783 (0.760 to 0.806) | 0.912 (0.892 to 0.931) |

| arm, against A1-3 | n (both arms) | left out | Spearman difference | median abs. error difference |
|---|---|---|---|---|
| A0 | 2056 | 0 | -0.032 (-0.039 to -0.025) | 4.76 (4.45 to 5.18) |
| A1-4 | 2056 | 0 | -0.027 (-0.034 to -0.020) | 4.93 (4.61 to 5.39) |
| A1-3g | 2056 | 0 | -0.007 (-0.011 to -0.004) | 0.51 (0.34 to 0.67) |
| A1-4g | 2056 | 0 | -0.032 (-0.039 to -0.025) | 5.51 (5.08 to 5.94) |
| A2a | 2056 | 0 | 0.000 (0.000 to 0.000) | -2.75 (-3.10 to -2.39) |
| A2b | 2056 | 0 | -0.001 (-0.006 to 0.003) | -2.69 (-3.06 to -2.34) |
| A2a-g | 2056 | 0 | -0.007 (-0.011 to -0.004) | -2.31 (-2.85 to -1.82) |
| A2b-g | 2056 | 0 | 0.011 (0.006 to 0.016) | -2.85 (-3.18 to -2.44) |
| A2c | 2056 | 0 | -0.001 (-0.006 to 0.003) | -2.71 (-3.06 to -2.34) |

### mros1

| arm | n | left out | Spearman | bias | limits of agreement | median abs. error | band kappa | sens. at 15 | spec. at 15 |
|---|---|---|---|---|---|---|---|---|---|
| A0 | 2868 | no reference 39 | 0.802 (0.786 to 0.817) | -12.26 (-12.66 to -11.88) | -33.34 to 8.82 | 9.56 (9.08 to 9.96) | 0.271 (0.254 to 0.288) | 0.316 (0.293 to 0.339) | 0.998 (0.996 to 1.000) |
| A1-3 | 2868 | no reference 39 | 0.834 (0.821 to 0.847) | -4.08 (-4.40 to -3.76) | -21.70 to 13.54 | 4.60 (4.39 to 4.84) | 0.576 (0.556 to 0.596) | 0.790 (0.769 to 0.811) | 0.871 (0.852 to 0.890) |
| A1-4 | 2868 | no reference 39 | 0.774 (0.757 to 0.791) | -11.10 (-11.49 to -10.72) | -31.94 to 9.74 | 8.60 (8.26 to 9.00) | 0.297 (0.277 to 0.316) | 0.367 (0.343 to 0.390) | 0.991 (0.986 to 0.996) |
| A1-3g | 2868 | no reference 39 | 0.847 (0.834 to 0.859) | -6.64 (-6.99 to -6.30) | -25.35 to 12.07 | 5.05 (4.82 to 5.26) | 0.527 (0.506 to 0.548) | 0.673 (0.649 to 0.697) | 0.951 (0.938 to 0.963) |
| A1-4g | 2868 | no reference 39 | 0.802 (0.786 to 0.817) | -13.09 (-13.50 to -12.70) | -34.89 to 8.70 | 10.31 (9.87 to 10.77) | 0.226 (0.211 to 0.242) | 0.272 (0.251 to 0.294) | 0.999 (0.998 to 1.000) |
| A2a | 2868 | no reference 39 | 0.834 (0.821 to 0.847) | 1.51 (1.20 to 1.81) | -15.27 to 18.28 | 5.42 (5.24 to 5.60) | 0.540 (0.518 to 0.561) | 0.943 (0.931 to 0.953) | 0.573 (0.545 to 0.600) |
| A2b | 2868 | no reference 39 | 0.826 (0.813 to 0.840) | 0.03 (-0.29 to 0.34) | -17.73 to 17.80 | 5.35 (5.11 to 5.60) | 0.551 (0.531 to 0.572) | 0.916 (0.903 to 0.930) | 0.646 (0.619 to 0.673) |
| A2a-g | 2868 | no reference 39 | 0.847 (0.834 to 0.859) | 4.88 (4.57 to 5.19) | -11.49 to 21.24 | 7.01 (6.77 to 7.30) | 0.510 (0.491 to 0.530) | 0.964 (0.954 to 0.972) | 0.504 (0.475 to 0.529) |
| A2b-g | 2868 | no reference 39 | 0.860 (0.848 to 0.871) | -0.59 (-0.88 to -0.29) | -16.79 to 15.62 | 4.40 (4.24 to 4.64) | 0.612 (0.594 to 0.632) | 0.868 (0.852 to 0.885) | 0.803 (0.780 to 0.824) |
| A2c | 2865 | no estimate 3, no reference 39 | 0.826 (0.811 to 0.839) | 0.03 (-0.29 to 0.36) | -17.73 to 17.79 | 5.34 (5.11 to 5.60) | 0.551 (0.528 to 0.571) | 0.917 (0.903 to 0.931) | 0.648 (0.622 to 0.674) |

| arm, against A1-3 | n (both arms) | left out | Spearman difference | median abs. error difference |
|---|---|---|---|---|
| A0 | 2868 | no reference 39 | -0.032 (-0.042 to -0.023) | 4.96 (4.54 to 5.32) |
| A1-4 | 2868 | no reference 39 | -0.060 (-0.067 to -0.052) | 4.00 (3.67 to 4.34) |
| A1-3g | 2868 | no reference 39 | 0.013 (0.006 to 0.021) | 0.45 (0.26 to 0.65) |
| A1-4g | 2868 | no reference 39 | -0.032 (-0.042 to -0.023) | 5.71 (5.32 to 6.09) |
| A2a | 2868 | no reference 39 | 0.000 (0.000 to 0.000) | 0.82 (0.55 to 1.09) |
| A2b | 2868 | no reference 39 | -0.008 (-0.015 to -0.001) | 0.75 (0.48 to 1.02) |
| A2a-g | 2868 | no reference 39 | 0.013 (0.006 to 0.021) | 2.41 (2.05 to 2.78) |
| A2b-g | 2868 | no reference 39 | 0.025 (0.017 to 0.034) | -0.20 (-0.41 to 0.06) |
| A2c | 2865 | no estimate (A2c) 3, no reference 39 | -0.008 (-0.015 to -0.001) | 0.74 (0.46 to 1.03) |

### mros2

| arm | n | left out | Spearman | bias | limits of agreement | median abs. error | band kappa | sens. at 15 | spec. at 15 |
|---|---|---|---|---|---|---|---|---|---|
| A0 | 1007 | no reference 19 | 0.817 (0.791 to 0.840) | -13.03 (-13.75 to -12.31) | -36.11 to 10.04 | 10.10 (9.40 to 10.90) | 0.255 (0.228 to 0.283) | 0.323 (0.285 to 0.360) | 0.998 (0.993 to 1.000) |
| A1-3 | 1007 | no reference 19 | 0.836 (0.811 to 0.857) | -5.54 (-6.16 to -4.91) | -25.57 to 14.50 | 5.00 (4.50 to 5.30) | 0.568 (0.534 to 0.601) | 0.745 (0.709 to 0.779) | 0.911 (0.883 to 0.938) |
| A1-4 | 1007 | no reference 19 | 0.779 (0.750 to 0.807) | -12.40 (-13.12 to -11.66) | -35.72 to 10.92 | 9.70 (9.00 to 10.30) | 0.265 (0.235 to 0.293) | 0.349 (0.312 to 0.386) | 0.988 (0.977 to 0.998) |
| A1-3g | 1007 | no reference 19 | 0.858 (0.837 to 0.876) | -7.41 (-8.05 to -6.73) | -28.07 to 13.26 | 5.40 (4.80 to 5.90) | 0.505 (0.472 to 0.539) | 0.660 (0.620 to 0.696) | 0.959 (0.939 to 0.978) |
| A1-4g | 1007 | no reference 19 | 0.817 (0.791 to 0.840) | -13.88 (-14.60 to -13.13) | -37.68 to 9.91 | 10.80 (9.90 to 11.60) | 0.217 (0.193 to 0.244) | 0.284 (0.249 to 0.320) | 0.998 (0.993 to 1.000) |
| A2a | 1007 | no reference 19 | 0.836 (0.811 to 0.857) | -0.04 (-0.64 to 0.56) | -19.08 to 19.01 | 5.42 (4.92 to 5.74) | 0.577 (0.543 to 0.610) | 0.927 (0.905 to 0.947) | 0.647 (0.600 to 0.691) |
| A2b | 1007 | no reference 19 | 0.835 (0.810 to 0.855) | -2.60 (-3.24 to -1.96) | -22.86 to 17.66 | 5.18 (4.74 to 5.48) | 0.587 (0.551 to 0.618) | 0.861 (0.832 to 0.887) | 0.796 (0.756 to 0.832) |
| A2a-g | 1007 | no reference 19 | 0.858 (0.837 to 0.876) | 4.23 (3.64 to 4.78) | -13.52 to 21.99 | 6.83 (6.39 to 7.16) | 0.548 (0.513 to 0.578) | 0.971 (0.957 to 0.984) | 0.519 (0.471 to 0.566) |
| A2b-g | 1007 | no reference 19 | 0.866 (0.847 to 0.883) | -2.84 (-3.44 to -2.24) | -21.18 to 15.51 | 4.39 (3.99 to 4.72) | 0.618 (0.582 to 0.649) | 0.817 (0.785 to 0.847) | 0.882 (0.850 to 0.913) |
| A2c | 1007 | no reference 19 | 0.835 (0.810 to 0.855) | -2.61 (-3.24 to -1.96) | -22.87 to 17.66 | 5.18 (4.74 to 5.46) | 0.587 (0.551 to 0.618) | 0.860 (0.830 to 0.885) | 0.796 (0.756 to 0.832) |

| arm, against A1-3 | n (both arms) | left out | Spearman difference | median abs. error difference |
|---|---|---|---|---|
| A0 | 1007 | no reference 19 | -0.019 (-0.032 to -0.005) | 5.10 (4.50 to 5.80) |
| A1-4 | 1007 | no reference 19 | -0.056 (-0.069 to -0.045) | 4.70 (4.10 to 5.20) |
| A1-3g | 1007 | no reference 19 | 0.022 (0.011 to 0.034) | 0.40 (0.00 to 0.70) |
| A1-4g | 1007 | no reference 19 | -0.019 (-0.032 to -0.005) | 5.80 (5.00 to 6.40) |
| A2a | 1007 | no reference 19 | 0.000 (0.000 to 0.000) | 0.42 (-0.13 to 0.93) |
| A2b | 1007 | no reference 19 | -0.001 (-0.014 to 0.013) | 0.18 (-0.25 to 0.61) |
| A2a-g | 1007 | no reference 19 | 0.022 (0.011 to 0.034) | 1.83 (1.21 to 2.43) |
| A2b-g | 1007 | no reference 19 | 0.031 (0.017 to 0.046) | -0.61 (-1.03 to -0.19) |
| A2c | 1007 | no reference 19 | -0.001 (-0.014 to 0.013) | 0.18 (-0.25 to 0.60) |

### shhs1

| arm | n | left out | Spearman | bias | limits of agreement | median abs. error | band kappa | sens. at 15 | spec. at 15 |
|---|---|---|---|---|---|---|---|---|---|
| A0 | 5136 | 0 | 0.834 (0.824 to 0.844) | -11.23 (-11.53 to -10.96) | -31.59 to 9.12 | 8.48 (8.24 to 8.71) | 0.265 (0.252 to 0.278) | 0.249 (0.230 to 0.266) | 1.000 (1.000 to 1.000) |
| A1-3 | 5136 | 0 | 0.864 (0.855 to 0.872) | -4.62 (-4.82 to -4.41) | -19.52 to 10.27 | 3.83 (3.69 to 3.96) | 0.609 (0.596 to 0.624) | 0.679 (0.661 to 0.699) | 0.962 (0.955 to 0.969) |
| A1-4 | 5136 | 0 | 0.818 (0.808 to 0.828) | -10.26 (-10.52 to -10.00) | -29.24 to 8.73 | 7.84 (7.59 to 8.14) | 0.299 (0.286 to 0.313) | 0.278 (0.260 to 0.297) | 0.999 (0.998 to 1.000) |
| A1-3g | 5136 | 0 | 0.863 (0.854 to 0.872) | -6.66 (-6.91 to -6.42) | -24.13 to 10.82 | 4.68 (4.52 to 4.88) | 0.540 (0.526 to 0.555) | 0.572 (0.551 to 0.592) | 0.983 (0.978 to 0.988) |
| A1-4g | 5136 | 0 | 0.834 (0.824 to 0.844) | -11.84 (-12.15 to -11.56) | -32.96 to 9.28 | 8.96 (8.66 to 9.24) | 0.231 (0.219 to 0.242) | 0.215 (0.198 to 0.232) | 1.000 (1.000 to 1.000) |
| A2a | 5136 | 0 | 0.864 (0.855 to 0.872) | 0.08 (-0.11 to 0.27) | -13.93 to 14.08 | 3.61 (3.48 to 3.71) | 0.651 (0.638 to 0.666) | 0.888 (0.875 to 0.901) | 0.832 (0.818 to 0.845) |
| A2b | 5136 | 0 | 0.854 (0.845 to 0.862) | -0.48 (-0.70 to -0.28) | -16.04 to 15.07 | 3.78 (3.67 to 3.88) | 0.626 (0.612 to 0.641) | 0.861 (0.847 to 0.876) | 0.839 (0.826 to 0.854) |
| A2a-g | 5136 | 0 | 0.863 (0.854 to 0.872) | 2.65 (2.43 to 2.86) | -12.97 to 18.27 | 4.63 (4.50 to 4.81) | 0.616 (0.602 to 0.631) | 0.917 (0.906 to 0.928) | 0.752 (0.736 to 0.768) |
| A2b-g | 5136 | 0 | 0.873 (0.864 to 0.881) | -0.85 (-1.07 to -0.62) | -17.36 to 15.66 | 3.18 (3.09 to 3.29) | 0.664 (0.650 to 0.677) | 0.804 (0.788 to 0.820) | 0.911 (0.900 to 0.921) |
| A2c | 5136 | 0 | 0.854 (0.845 to 0.863) | -0.48 (-0.69 to -0.27) | -16.03 to 15.07 | 3.79 (3.68 to 3.88) | 0.626 (0.611 to 0.640) | 0.861 (0.847 to 0.876) | 0.839 (0.826 to 0.854) |

| arm, against A1-3 | n (both arms) | left out | Spearman difference | median abs. error difference |
|---|---|---|---|---|
| A0 | 5136 | 0 | -0.030 (-0.035 to -0.024) | 4.65 (4.45 to 4.84) |
| A1-4 | 5136 | 0 | -0.046 (-0.051 to -0.040) | 4.01 (3.79 to 4.25) |
| A1-3g | 5136 | 0 | -0.001 (-0.005 to 0.003) | 0.85 (0.73 to 0.96) |
| A1-4g | 5136 | 0 | -0.030 (-0.035 to -0.024) | 5.13 (4.88 to 5.34) |
| A2a | 5136 | 0 | 0.000 (0.000 to 0.000) | -0.22 (-0.41 to -0.05) |
| A2b | 5136 | 0 | -0.010 (-0.014 to -0.006) | -0.05 (-0.21 to 0.11) |
| A2a-g | 5136 | 0 | -0.001 (-0.005 to 0.003) | 0.80 (0.62 to 1.01) |
| A2b-g | 5136 | 0 | 0.009 (0.005 to 0.013) | -0.65 (-0.79 to -0.51) |
| A2c | 5136 | 0 | -0.010 (-0.014 to -0.006) | -0.04 (-0.21 to 0.10) |

### shhs2

| arm | n | left out | Spearman | bias | limits of agreement | median abs. error | band kappa | sens. at 15 | spec. at 15 |
|---|---|---|---|---|---|---|---|---|---|
| A0 | 2651 | 0 | 0.839 (0.825 to 0.852) | -10.47 (-10.87 to -10.10) | -30.50 to 9.56 | 7.64 (7.32 to 7.96) | 0.335 (0.316 to 0.354) | 0.324 (0.298 to 0.352) | 0.999 (0.998 to 1.000) |
| A1-3 | 2651 | 0 | 0.865 (0.852 to 0.877) | -2.94 (-3.25 to -2.65) | -18.28 to 12.41 | 3.44 (3.27 to 3.57) | 0.635 (0.614 to 0.656) | 0.767 (0.744 to 0.791) | 0.898 (0.883 to 0.913) |
| A1-4 | 2651 | 0 | 0.817 (0.801 to 0.831) | -9.41 (-9.80 to -9.04) | -28.76 to 9.94 | 6.93 (6.53 to 7.27) | 0.372 (0.352 to 0.393) | 0.352 (0.326 to 0.380) | 0.997 (0.994 to 0.999) |
| A1-3g | 2651 | 0 | 0.874 (0.862 to 0.885) | -5.29 (-5.63 to -4.98) | -22.36 to 11.77 | 3.82 (3.60 to 4.08) | 0.604 (0.582 to 0.624) | 0.661 (0.635 to 0.686) | 0.955 (0.944 to 0.966) |
| A1-4g | 2651 | 0 | 0.839 (0.825 to 0.852) | -11.20 (-11.63 to -10.81) | -32.07 to 9.66 | 8.24 (7.92 to 8.60) | 0.288 (0.269 to 0.306) | 0.280 (0.255 to 0.306) | 1.000 (1.000 to 1.000) |
| A2a | 2651 | 0 | 0.865 (0.852 to 0.877) | 2.25 (1.95 to 2.52) | -12.23 to 16.72 | 4.62 (4.45 to 4.80) | 0.585 (0.564 to 0.605) | 0.943 (0.930 to 0.956) | 0.679 (0.654 to 0.703) |
| A2b | 2651 | 0 | 0.859 (0.845 to 0.871) | 0.94 (0.63 to 1.25) | -14.93 to 16.81 | 4.37 (4.19 to 4.62) | 0.584 (0.562 to 0.603) | 0.915 (0.900 to 0.931) | 0.735 (0.710 to 0.757) |
| A2a-g | 2651 | 0 | 0.874 (0.862 to 0.885) | 5.20 (4.91 to 5.50) | -9.82 to 20.23 | 6.19 (5.95 to 6.49) | 0.537 (0.517 to 0.557) | 0.958 (0.947 to 0.970) | 0.603 (0.577 to 0.628) |
| A2b-g | 2651 | 0 | 0.882 (0.871 to 0.893) | 0.70 (0.40 to 1.00) | -14.27 to 15.66 | 3.52 (3.35 to 3.69) | 0.656 (0.636 to 0.675) | 0.880 (0.862 to 0.897) | 0.836 (0.816 to 0.854) |
| A2c | 2651 | 0 | 0.859 (0.845 to 0.871) | 0.95 (0.63 to 1.26) | -14.92 to 16.81 | 4.38 (4.20 to 4.61) | 0.583 (0.562 to 0.603) | 0.915 (0.900 to 0.931) | 0.735 (0.710 to 0.757) |

| arm, against A1-3 | n (both arms) | left out | Spearman difference | median abs. error difference |
|---|---|---|---|---|
| A0 | 2651 | 0 | -0.026 (-0.034 to -0.018) | 4.20 (3.96 to 4.49) |
| A1-4 | 2651 | 0 | -0.048 (-0.055 to -0.041) | 3.49 (3.14 to 3.80) |
| A1-3g | 2651 | 0 | 0.009 (0.004 to 0.014) | 0.38 (0.20 to 0.60) |
| A1-4g | 2651 | 0 | -0.026 (-0.034 to -0.018) | 4.80 (4.51 to 5.14) |
| A2a | 2651 | 0 | 0.000 (0.000 to 0.000) | 1.18 (0.96 to 1.43) |
| A2b | 2651 | 0 | -0.006 (-0.012 to 0.000) | 0.93 (0.74 to 1.20) |
| A2a-g | 2651 | 0 | 0.009 (0.004 to 0.014) | 2.75 (2.46 to 3.09) |
| A2b-g | 2651 | 0 | 0.017 (0.011 to 0.024) | 0.08 (-0.10 to 0.29) |
| A2c | 2651 | 0 | -0.006 (-0.012 to 0.000) | 0.94 (0.74 to 1.21) |

### pooled

| arm | n | left out | Spearman | bias | limits of agreement | median abs. error | band kappa | sens. at 15 | spec. at 15 |
|---|---|---|---|---|---|---|---|---|---|
| A0 | 14330 | no reference 58 | 0.828 (0.822 to 0.834) | -11.88 (-12.09 to -11.68) | -33.64 to 9.87 | 8.90 (8.70 to 9.09) | 0.288 (0.280 to 0.297) | 0.298 (0.286 to 0.309) | 0.999 (0.998 to 1.000) |
| A1-3 | 14330 | no reference 58 | 0.844 (0.838 to 0.850) | -4.77 (-4.93 to -4.61) | -22.13 to 12.59 | 4.30 (4.20 to 4.40) | 0.594 (0.585 to 0.604) | 0.718 (0.707 to 0.729) | 0.929 (0.923 to 0.935) |
| A1-4 | 14330 | no reference 58 | 0.799 (0.792 to 0.807) | -10.94 (-11.14 to -10.75) | -32.03 to 10.14 | 8.31 (8.13 to 8.54) | 0.313 (0.304 to 0.323) | 0.327 (0.315 to 0.339) | 0.996 (0.994 to 0.997) |
| A1-3g | 14330 | no reference 58 | 0.857 (0.852 to 0.863) | -6.88 (-7.06 to -6.71) | -25.84 to 12.07 | 4.86 (4.73 to 4.99) | 0.547 (0.538 to 0.557) | 0.623 (0.611 to 0.635) | 0.969 (0.965 to 0.973) |
| A1-4g | 14330 | no reference 58 | 0.828 (0.822 to 0.834) | -12.60 (-12.82 to -12.39) | -35.15 to 9.94 | 9.50 (9.27 to 9.71) | 0.248 (0.240 to 0.256) | 0.257 (0.246 to 0.268) | 0.999 (0.999 to 1.000) |
| A2a | 14330 | no reference 58 | 0.844 (0.838 to 0.850) | 0.27 (0.12 to 0.41) | -16.26 to 16.79 | 4.42 (4.34 to 4.50) | 0.611 (0.602 to 0.620) | 0.900 (0.893 to 0.907) | 0.748 (0.738 to 0.759) |
| A2b | 14330 | no reference 58 | 0.839 (0.832 to 0.845) | -0.74 (-0.91 to -0.59) | -18.35 to 16.86 | 4.41 (4.33 to 4.50) | 0.600 (0.591 to 0.609) | 0.872 (0.864 to 0.879) | 0.784 (0.774 to 0.794) |
| A2a-g | 14330 | no reference 58 | 0.857 (0.852 to 0.863) | 3.42 (3.27 to 3.57) | -13.46 to 20.30 | 5.61 (5.47 to 5.72) | 0.587 (0.578 to 0.596) | 0.935 (0.930 to 0.941) | 0.668 (0.656 to 0.679) |
| A2b-g | 14330 | no reference 58 | 0.867 (0.862 to 0.872) | -0.80 (-0.97 to -0.65) | -18.38 to 16.78 | 3.73 (3.66 to 3.80) | 0.650 (0.641 to 0.659) | 0.830 (0.821 to 0.838) | 0.873 (0.865 to 0.881) |
| A2c | 14327 | no estimate 3, no reference 58 | 0.839 (0.833 to 0.845) | -0.74 (-0.90 to -0.58) | -18.34 to 16.86 | 4.41 (4.33 to 4.50) | 0.600 (0.591 to 0.609) | 0.872 (0.864 to 0.880) | 0.784 (0.774 to 0.794) |

| arm, against A1-3 | n (both arms) | left out | Spearman difference | median abs. error difference |
|---|---|---|---|---|
| A0 | 14330 | no reference 58 | -0.016 (-0.019 to -0.012) | 4.60 (4.44 to 4.75) |
| A1-4 | 14330 | no reference 58 | -0.044 (-0.047 to -0.041) | 4.01 (3.87 to 4.18) |
| A1-3g | 14330 | no reference 58 | 0.014 (0.011 to 0.016) | 0.56 (0.47 to 0.64) |
| A1-4g | 14330 | no reference 58 | -0.016 (-0.019 to -0.012) | 5.20 (5.01 to 5.37) |
| A2a | 14330 | no reference 58 | 0.000 (0.000 to 0.000) | 0.12 (0.00 to 0.24) |
| A2b | 14330 | no reference 58 | -0.005 (-0.008 to -0.002) | 0.11 (-0.01 to 0.22) |
| A2a-g | 14330 | no reference 58 | 0.014 (0.011 to 0.016) | 1.31 (1.13 to 1.46) |
| A2b-g | 14330 | no reference 58 | 0.024 (0.020 to 0.027) | -0.57 (-0.67 to -0.47) |
| A2c | 14327 | no estimate (A2c) 3, no reference 58 | -0.005 (-0.008 to -0.002) | 0.11 (-0.01 to 0.22) |

## Splits, pooled, point figures

| split | arm | n | left out | Spearman | bias | median abs. error |
|---|---|---|---|---|---|---|
| reference under 5 | A0 | 2245 | 0 | 0.301 | -1.47 | 1.72 |
| reference under 5 | A1-3 | 2245 | 0 | 0.270 | 1.92 | 1.83 |
| reference under 5 | A1-4 | 2245 | 0 | 0.188 | -0.63 | 1.54 |
| reference under 5 | A1-3g | 2245 | 0 | 0.346 | 0.60 | 1.42 |
| reference under 5 | A1-4g | 2245 | 0 | 0.301 | -1.60 | 1.76 |
| reference under 5 | A2a | 2245 | 0 | 0.270 | 4.83 | 4.14 |
| reference under 5 | A2b | 2245 | 0 | 0.288 | 4.72 | 4.16 |
| reference under 5 | A2a-g | 2245 | 0 | 0.346 | 4.95 | 4.24 |
| reference under 5 | A2b-g | 2245 | 0 | 0.353 | 3.56 | 3.17 |
| reference under 5 | A2c | 2245 | 0 | 0.288 | 4.72 | 4.16 |
| reference 5 to under 15 | A0 | 5004 | 0 | 0.415 | -6.09 | 5.94 |
| reference 5 to under 15 | A1-3 | 5004 | 0 | 0.404 | -0.73 | 2.82 |
| reference 5 to under 15 | A1-4 | 5004 | 0 | 0.372 | -5.40 | 5.42 |
| reference 5 to under 15 | A1-3g | 5004 | 0 | 0.432 | -2.15 | 3.06 |
| reference 5 to under 15 | A1-4g | 5004 | 0 | 0.415 | -6.42 | 6.24 |
| reference 5 to under 15 | A2a | 5004 | 0 | 0.404 | 3.41 | 3.80 |
| reference 5 to under 15 | A2b | 5004 | 0 | 0.394 | 2.96 | 3.50 |
| reference 5 to under 15 | A2a-g | 5004 | 0 | 0.432 | 5.21 | 5.16 |
| reference 5 to under 15 | A2b-g | 5004 | 0 | 0.436 | 1.53 | 2.63 |
| reference 5 to under 15 | A2c | 5003 | no estimate 1 | 0.394 | 2.96 | 3.50 |
| reference 15 to under 30 | A0 | 4037 | 0 | 0.392 | -13.15 | 13.12 |
| reference 15 to under 30 | A1-3 | 4037 | 0 | 0.456 | -5.28 | 5.61 |
| reference 15 to under 30 | A1-4 | 4037 | 0 | 0.385 | -12.44 | 12.45 |
| reference 15 to under 30 | A1-3g | 4037 | 0 | 0.462 | -7.20 | 7.11 |
| reference 15 to under 30 | A1-4g | 4037 | 0 | 0.392 | -13.89 | 13.77 |
| reference 15 to under 30 | A2a | 4037 | 0 | 0.456 | 0.34 | 3.94 |
| reference 15 to under 30 | A2b | 4037 | 0 | 0.439 | -0.94 | 3.87 |
| reference 15 to under 30 | A2a-g | 4037 | 0 | 0.462 | 4.23 | 5.95 |
| reference 15 to under 30 | A2b-g | 4037 | 0 | 0.484 | -2.22 | 3.93 |
| reference 15 to under 30 | A2c | 4037 | 0 | 0.439 | -0.93 | 3.85 |
| reference 30 and over | A0 | 3044 | 0 | 0.537 | -27.42 | 25.55 |
| reference 30 and over | A1-3 | 3044 | 0 | 0.661 | -15.68 | 14.36 |
| reference 30 and over | A1-4 | 3044 | 0 | 0.564 | -25.68 | 24.42 |
| reference 30 and over | A1-3g | 3044 | 0 | 0.615 | -19.75 | 17.72 |
| reference 30 and over | A1-4g | 3044 | 0 | 0.537 | -29.18 | 27.07 |
| reference 30 and over | A2a | 3044 | 0 | 0.661 | -8.35 | 7.86 |
| reference 30 and over | A2b | 3044 | 0 | 0.624 | -10.60 | 10.19 |
| reference 30 and over | A2a-g | 3044 | 0 | 0.615 | -1.72 | 7.67 |
| reference 30 and over | A2b-g | 3044 | 0 | 0.666 | -5.97 | 9.53 |
| reference 30 and over | A2c | 3042 | no estimate 2 | 0.625 | -10.60 | 10.18 |
| measured share 95 % and over | A0 | 6439 | no reference 31 | 0.827 | -11.36 | 8.51 |
| measured share 95 % and over | A1-3 | 6439 | no reference 31 | 0.850 | -4.43 | 4.13 |
| measured share 95 % and over | A1-4 | 6439 | no reference 31 | 0.805 | -10.57 | 8.00 |
| measured share 95 % and over | A1-3g | 6439 | no reference 31 | 0.859 | -6.35 | 4.64 |
| measured share 95 % and over | A1-4g | 6439 | no reference 31 | 0.827 | -12.05 | 9.09 |
| measured share 95 % and over | A2a | 6439 | no reference 31 | 0.850 | 0.55 | 4.30 |
| measured share 95 % and over | A2b | 6439 | no reference 31 | 0.839 | -0.08 | 4.37 |
| measured share 95 % and over | A2a-g | 6439 | no reference 31 | 0.859 | 3.80 | 5.56 |
| measured share 95 % and over | A2b-g | 6439 | no reference 31 | 0.866 | -0.40 | 3.69 |
| measured share 95 % and over | A2c | 6436 | no estimate 3, no reference 31 | 0.839 | -0.08 | 4.38 |
| measured share under 95 % | A0 | 7891 | no reference 27 | 0.828 | -12.31 | 9.18 |
| measured share under 95 % | A1-3 | 7891 | no reference 27 | 0.839 | -5.05 | 4.43 |
| measured share under 95 % | A1-4 | 7891 | no reference 27 | 0.795 | -11.25 | 8.56 |
| measured share under 95 % | A1-3g | 7891 | no reference 27 | 0.856 | -7.31 | 5.01 |
| measured share under 95 % | A1-4g | 7891 | no reference 27 | 0.828 | -13.05 | 9.79 |
| measured share under 95 % | A2a | 7891 | no reference 27 | 0.839 | 0.04 | 4.53 |
| measured share under 95 % | A2b | 7891 | no reference 27 | 0.839 | -1.28 | 4.44 |
| measured share under 95 % | A2a-g | 7891 | no reference 27 | 0.856 | 3.11 | 5.66 |
| measured share under 95 % | A2b-g | 7891 | no reference 27 | 0.869 | -1.13 | 3.76 |
| measured share under 95 % | A2c | 7891 | no reference 27 | 0.839 | -1.27 | 4.44 |
| sex F | A0 | 5560 | 0 | 0.806 | -9.48 | 6.73 |
| sex F | A1-3 | 5560 | 0 | 0.807 | -3.57 | 3.40 |
| sex F | A1-4 | 5560 | 0 | 0.761 | -8.60 | 6.22 |
| sex F | A1-3g | 5560 | 0 | 0.831 | -5.37 | 3.74 |
| sex F | A1-4g | 5560 | 0 | 0.806 | -9.98 | 7.11 |
| sex F | A2a | 5560 | 0 | 0.807 | 0.79 | 3.82 |
| sex F | A2b | 5560 | 0 | 0.802 | 0.13 | 3.87 |
| sex F | A2a-g | 5560 | 0 | 0.831 | 2.95 | 4.53 |
| sex F | A2b-g | 5560 | 0 | 0.836 | -0.40 | 3.16 |
| sex F | A2c | 5560 | 0 | 0.802 | 0.13 | 3.87 |
| sex M | A0 | 8770 | no reference 58 | 0.816 | -13.41 | 10.61 |
| sex M | A1-3 | 8770 | no reference 58 | 0.843 | -5.53 | 4.99 |
| sex M | A1-4 | 8770 | no reference 58 | 0.794 | -12.43 | 9.97 |
| sex M | A1-3g | 8770 | no reference 58 | 0.853 | -7.84 | 5.72 |
| sex M | A1-4g | 8770 | no reference 58 | 0.816 | -14.26 | 11.30 |
| sex M | A2a | 8770 | no reference 58 | 0.843 | -0.06 | 4.85 |
| sex M | A2b | 8770 | no reference 58 | 0.839 | -1.30 | 4.90 |
| sex M | A2a-g | 8770 | no reference 58 | 0.853 | 3.72 | 6.36 |
| sex M | A2b-g | 8770 | no reference 58 | 0.868 | -1.05 | 4.25 |
| sex M | A2c | 8767 | no estimate 3, no reference 58 | 0.839 | -1.29 | 4.89 |
| age 18 to 39 | A0 | 202 | 0 | 0.755 | -6.72 | 2.43 |
| age 18 to 39 | A1-3 | 202 | 0 | 0.735 | -0.54 | 2.60 |
| age 18 to 39 | A1-4 | 202 | 0 | 0.592 | -4.18 | 2.06 |
| age 18 to 39 | A1-3g | 202 | 0 | 0.817 | -4.06 | 1.73 |
| age 18 to 39 | A1-4g | 202 | 0 | 0.755 | -7.02 | 2.44 |
| age 18 to 39 | A2a | 202 | 0 | 0.735 | 3.16 | 4.47 |
| age 18 to 39 | A2b | 202 | 0 | 0.752 | 3.52 | 4.68 |
| age 18 to 39 | A2a-g | 202 | 0 | 0.817 | 1.80 | 3.52 |
| age 18 to 39 | A2b-g | 202 | 0 | 0.834 | 2.32 | 3.32 |
| age 18 to 39 | A2c | 202 | 0 | 0.752 | 3.53 | 4.71 |
| age 40 to 64 | A0 | 4874 | 0 | 0.838 | -10.62 | 7.62 |
| age 40 to 64 | A1-3 | 4874 | 0 | 0.848 | -4.20 | 3.62 |
| age 40 to 64 | A1-4 | 4874 | 0 | 0.810 | -9.53 | 7.08 |
| age 40 to 64 | A1-3g | 4874 | 0 | 0.858 | -6.26 | 4.11 |
| age 40 to 64 | A1-4g | 4874 | 0 | 0.838 | -11.19 | 8.00 |
| age 40 to 64 | A2a | 4874 | 0 | 0.848 | 0.32 | 3.67 |
| age 40 to 64 | A2b | 4874 | 0 | 0.848 | -0.01 | 3.85 |
| age 40 to 64 | A2a-g | 4874 | 0 | 0.858 | 2.63 | 4.52 |
| age 40 to 64 | A2b-g | 4874 | 0 | 0.871 | -0.10 | 3.22 |
| age 40 to 64 | A2c | 4874 | 0 | 0.848 | -0.00 | 3.84 |
| age 65 and over | A0 | 9254 | no reference 58 | 0.803 | -12.66 | 9.83 |
| age 65 and over | A1-3 | 9254 | no reference 58 | 0.826 | -5.17 | 4.75 |
| age 65 and over | A1-4 | 9254 | no reference 58 | 0.774 | -11.84 | 9.21 |
| age 65 and over | A1-3g | 9254 | no reference 58 | 0.842 | -7.27 | 5.35 |
| age 65 and over | A1-4g | 9254 | no reference 58 | 0.803 | -13.47 | 10.54 |
| age 65 and over | A2a | 9254 | no reference 58 | 0.826 | 0.18 | 4.86 |
| age 65 and over | A2b | 9254 | no reference 58 | 0.819 | -1.22 | 4.81 |
| age 65 and over | A2a-g | 9254 | no reference 58 | 0.842 | 3.87 | 6.29 |
| age 65 and over | A2b-g | 9254 | no reference 58 | 0.853 | -1.24 | 4.14 |
| age 65 and over | A2c | 9251 | no estimate 3, no reference 58 | 0.819 | -1.22 | 4.80 |

## Against the secondary reference, point figures

| group | arm | n | left out | Spearman | bias | median abs. error | band kappa |
|---|---|---|---|---|---|---|---|
| cfs | A0 | 612 | 0 | 0.852 | -5.73 | 1.72 | 0.619 |
| cfs | A1-3 | 612 | 0 | 0.847 | 2.47 | 4.50 | 0.584 |
| cfs | A1-4 | 612 | 0 | 0.801 | -3.08 | 2.17 | 0.681 |
| cfs | A1-3g | 612 | 0 | 0.863 | -1.51 | 2.94 | 0.641 |
| cfs | A1-4g | 612 | 0 | 0.852 | -6.29 | 1.82 | 0.569 |
| cfs | A2a | 612 | 0 | 0.847 | 7.21 | 7.80 | 0.379 |
| cfs | A2b | 612 | 0 | 0.844 | 6.70 | 8.17 | 0.374 |
| cfs | A2a-g | 612 | 0 | 0.863 | 7.18 | 8.40 | 0.414 |
| cfs | A2b-g | 612 | 0 | 0.873 | 5.86 | 6.32 | 0.474 |
| cfs | A2c | 612 | 0 | 0.843 | 6.71 | 8.23 | 0.374 |
| mesa | A0 | 2056 | 0 | 0.905 | -5.94 | 3.10 | 0.615 |
| mesa | A1-3 | 2056 | 0 | 0.910 | -0.13 | 2.94 | 0.721 |
| mesa | A1-4 | 2056 | 0 | 0.912 | -5.92 | 3.28 | 0.610 |
| mesa | A1-3g | 2056 | 0 | 0.900 | -1.04 | 2.94 | 0.709 |
| mesa | A1-4g | 2056 | 0 | 0.905 | -6.75 | 3.50 | 0.561 |
| mesa | A2a | 2056 | 0 | 0.910 | 4.69 | 5.68 | 0.577 |
| mesa | A2b | 2056 | 0 | 0.901 | 4.19 | 5.45 | 0.575 |
| mesa | A2a-g | 2056 | 0 | 0.900 | 9.64 | 9.56 | 0.432 |
| mesa | A2b-g | 2056 | 0 | 0.908 | 6.23 | 5.68 | 0.586 |
| mesa | A2c | 2056 | 0 | 0.901 | 4.20 | 5.45 | 0.575 |
| mros1 | A0 | 2907 | 0 | 0.853 | -4.72 | 2.99 | 0.583 |
| mros1 | A1-3 | 2907 | 0 | 0.856 | 3.46 | 5.69 | 0.482 |
| mros1 | A1-4 | 2907 | 0 | 0.828 | -3.55 | 3.13 | 0.582 |
| mros1 | A1-3g | 2907 | 0 | 0.863 | 0.89 | 4.34 | 0.542 |
| mros1 | A1-4g | 2907 | 0 | 0.853 | -5.55 | 3.10 | 0.539 |
| mros1 | A2a | 2907 | 0 | 0.856 | 9.03 | 10.01 | 0.303 |
| mros1 | A2b | 2907 | 0 | 0.837 | 7.56 | 9.05 | 0.333 |
| mros1 | A2a-g | 2907 | 0 | 0.863 | 12.39 | 12.60 | 0.252 |
| mros1 | A2b-g | 2907 | 0 | 0.863 | 6.93 | 7.68 | 0.410 |
| mros1 | A2c | 2904 | no estimate 3 | 0.837 | 7.56 | 9.06 | 0.333 |
| mros2 | A0 | 1026 | 0 | 0.876 | -4.44 | 2.70 | 0.599 |
| mros2 | A1-3 | 1026 | 0 | 0.862 | 3.07 | 5.70 | 0.519 |
| mros2 | A1-4 | 1026 | 0 | 0.845 | -3.80 | 3.10 | 0.587 |
| mros2 | A1-3g | 1026 | 0 | 0.874 | 1.19 | 4.80 | 0.551 |
| mros2 | A1-4g | 1026 | 0 | 0.876 | -5.29 | 2.90 | 0.561 |
| mros2 | A2a | 1026 | 0 | 0.862 | 8.58 | 9.74 | 0.338 |
| mros2 | A2b | 1026 | 0 | 0.842 | 5.99 | 8.20 | 0.402 |
| mros2 | A2a-g | 1026 | 0 | 0.874 | 12.87 | 13.04 | 0.260 |
| mros2 | A2b-g | 1026 | 0 | 0.863 | 5.77 | 6.98 | 0.453 |
| mros2 | A2c | 1026 | 0 | 0.842 | 5.98 | 8.23 | 0.403 |
| shhs1 | A0 | 5136 | 0 | 0.878 | -3.56 | 1.79 | 0.650 |
| shhs1 | A1-3 | 5136 | 0 | 0.888 | 3.06 | 3.94 | 0.570 |
| shhs1 | A1-4 | 5136 | 0 | 0.867 | -2.58 | 1.83 | 0.677 |
| shhs1 | A1-3g | 5136 | 0 | 0.882 | 1.02 | 3.01 | 0.630 |
| shhs1 | A1-4g | 5136 | 0 | 0.878 | -4.16 | 1.89 | 0.607 |
| shhs1 | A2a | 5136 | 0 | 0.888 | 7.75 | 7.79 | 0.368 |
| shhs1 | A2b | 5136 | 0 | 0.872 | 7.19 | 7.44 | 0.362 |
| shhs1 | A2a-g | 5136 | 0 | 0.882 | 10.32 | 9.95 | 0.311 |
| shhs1 | A2b-g | 5136 | 0 | 0.884 | 6.83 | 6.41 | 0.427 |
| shhs1 | A2c | 5136 | 0 | 0.872 | 7.20 | 7.45 | 0.361 |
| shhs2 | A0 | 2651 | 0 | 0.881 | -3.74 | 2.03 | 0.658 |
| shhs2 | A1-3 | 2651 | 0 | 0.886 | 3.79 | 4.88 | 0.535 |
| shhs2 | A1-4 | 2651 | 0 | 0.866 | -2.68 | 2.16 | 0.671 |
| shhs2 | A1-3g | 2651 | 0 | 0.887 | 1.44 | 3.55 | 0.615 |
| shhs2 | A1-4g | 2651 | 0 | 0.881 | -4.47 | 2.29 | 0.610 |
| shhs2 | A2a | 2651 | 0 | 0.886 | 8.98 | 9.27 | 0.323 |
| shhs2 | A2b | 2651 | 0 | 0.868 | 7.67 | 8.34 | 0.340 |
| shhs2 | A2a-g | 2651 | 0 | 0.887 | 11.94 | 11.76 | 0.277 |
| shhs2 | A2b-g | 2651 | 0 | 0.882 | 7.43 | 7.12 | 0.412 |
| shhs2 | A2c | 2651 | 0 | 0.867 | 7.68 | 8.34 | 0.341 |
| pooled | A0 | 14388 | 0 | 0.878 | -4.32 | 2.26 | 0.632 |
| pooled | A1-3 | 14388 | 0 | 0.876 | 2.79 | 4.44 | 0.571 |
| pooled | A1-4 | 14388 | 0 | 0.858 | -3.38 | 2.38 | 0.644 |
| pooled | A1-3g | 14388 | 0 | 0.880 | 0.68 | 3.50 | 0.623 |
| pooled | A1-4g | 14388 | 0 | 0.878 | -5.04 | 2.47 | 0.586 |
| pooled | A2a | 14388 | 0 | 0.876 | 7.84 | 8.34 | 0.380 |
| pooled | A2b | 14388 | 0 | 0.861 | 6.82 | 7.76 | 0.390 |
| pooled | A2a-g | 14388 | 0 | 0.880 | 10.99 | 11.03 | 0.318 |
| pooled | A2b-g | 14388 | 0 | 0.881 | 6.76 | 6.72 | 0.454 |
| pooled | A2c | 14385 | no estimate 3 | 0.861 | 6.82 | 7.76 | 0.390 |
