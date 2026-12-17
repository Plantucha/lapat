<!--
  README.md — Lapat: apnoea severity from one-hertz oximetry
  Copyright 2026 Michal Planicka
  SPDX-License-Identifier: Apache-2.0
-->

# Lapat — apnoea severity from one-hertz oximetry

**An estimate of the apnoea-hypopnoea index of one night, from blood oxygen once a second. Fitted on open
recordings only, tested once on research cohorts that no fit saw.**

*"Lapat po dechu" is Czech for "to gasp for breath".* Lapat is a study, and the name of its estimator. It is a
study of its own: it is not a part of the Klimbat stagers, and it cites Klimbat and Tepna where it uses them
([Relation to Klimbat and Tepna](#relation-to-klimbat-and-tepna)).

**Not a medical device. The estimate is a band for one night, not a diagnosis.**

## The two questions

The questions, the formulas and the tests were fixed in a time-stamped text before any formula was scored. The
formulas were fitted on 405 recordings of three open sets. A scoring session that fitted nothing then read them
once, on 14,388 recordings of four restricted research studies.

| Question | Answer |
|---|---|
| Does a formula of four oximetry terms rank nights by severity better than the plain count of 3 % dips? | **No.** Rank correlation of the formula minus that of the dip count: -0.005 (-0.008 to -0.002). A negative result. |
| Does a dip count with a refitted constant come closer to the laboratory index than the estimate that the Tepna application printed? | **Yes.** Median absolute error of the printed estimate minus that of the refitted count: 4.48 (4.22 to 4.72) events per hour. |

The two intervals are at 97.5 %. The rule that was fixed beforehand recommends the **refitted dip count**:

    estimate = exp(0.6433 + 0.8761·log(1 + d3)) − 1

`d3` is the number of 3 % dips per hour of measured oximetry, with no artifact gate. On the pool its median
absolute error is 4.42 events per hour (4.34 to 4.50), its bias is 0.27, and its agreement with the four severity
bands is kappa 0.611 (0.602 to 0.620). It reads high where there is little apnoea (bias 4.83 with a reference
under 5) and low in severe apnoea (bias -8.35 with a reference of 30 or over). It estimates the index of one
scoring rule: against an index under the 4 % rule it reads high (pooled bias 7.84).

The fit and the test used the oximeters of sleep laboratories, and adults only. No figure here is for a ring or a
wrist device.

## What is in this repository

| Folder | What it holds |
|---|---|
| [`paper/`](paper/) | The paper of the study, with its two figures. A private draft: not published, no DOI yet. |
| [`model-cards/lapat.md`](model-cards/lapat.md) | The card: what the estimate is, what it needs, where it is wrong, what not to conclude. |
| [`apnoea/`](apnoea/README.md) | The code: the readers of the reference index, the dip detector and the terms, the fit, the six frozen formula files, the runner of the one blind read, and known-answer tests with lists of planted faults. |
| [`pre-statements/`](pre-statements/) | The stamped texts: the reference rules with their notes 1 to 11, the pre-statement of the study with the result of the fit side, the pre-statement of the blind read with its result. Each has two time stamps of time-stamp services and a proof in the Bitcoin chain. `stamp.py` checks them. |
| [`tools/`](tools/) | `joined_root.py`, which two tests of the start gates need (see below). |

No recording is in this repository, and no row of a single recording. The open sets are fetched from their
makers ([`ATTRIBUTION.md`](ATTRIBUTION.md)). The restricted cohorts come from their archive under its agreement;
the blind figures here are figures of the pool and of whole cohorts only.

The folder is named `apnoea/` and the texts are in `pre-statements/` because the stamped texts name these paths.
The stamped texts were written while the study was kept beside the Klimbat stagers. Where one of them says "the
repository" or "the release", it means these same folders. A stamped text is never edited.

## Relation to Klimbat and Tepna

- **Tepna** ([tepna.net](https://tepna.net), [doi:10.5281/zenodo.22068939](https://doi.org/10.5281/zenodo.22068939))
  is the open application whose printed estimate this study tests. The dip detector of the study is a port of the
  detector of Tepna, and a check proves the port equal to it on every stored series (`apnoea/estimator/`).
- **Klimbat** ([github.com/Plantucha/klimbat](https://github.com/Plantucha/klimbat),
  [doi:10.5281/zenodo.24862629](https://doi.org/10.5281/zenodo.24862629)) is a set of small sleep stagers. The
  sleep-time arms of this study run the oximeter formula of Klimbat **version 0.4.6**, unchanged, to get the
  estimated sleep hours of a night. The four files of that stager are not copied here: the code reads them from a
  Klimbat checkout and stops if one of them is not the pinned file. The stamp tool `pre-statements/stamp.py` is
  the tool of Klimbat 0.4.6, byte for byte, because the start gates of the runs pin its checksum.

Both are cited in [`CITATION.cff`](CITATION.cff) and in the paper.

## Check it

Python 3.12 or newer with numpy, and Node.js 20 or newer. Every test runs on made-up files. A work folder must
be new.

    git clone --branch v0.4.6 https://github.com/Plantucha/klimbat klimbat
    python3 tools/joined_root.py . klimbat /tmp/lapat-root

    python3 -I -B apnoea/tests/est_kat.py apnoea/estimator/est.py
    python3 -I -B apnoea/tests/gate_kat.py apnoea/estimator /tmp/lapat-root /tmp/lapat-g1
    python3 -I -B -u apnoea/tests/sarm_node_kat.py apnoea/estimator/sarm.mjs klimbat /tmp/lapat-sn
    python3 -I -B apnoea/tests/blind_kat.py apnoea/blind
    python3 pre-statements/stamp.py verify

[`apnoea/README.md`](apnoea/README.md) lists every test and every file. `.github/workflows/check.yml` runs them
all. `stamp.py verify` checks the time stamps of the 17 texts; the block of each Bitcoin proof is checked with the
OpenTimestamps client when it is installed.

The fit from the open sets needs the three corpora and the reference tables that the loader writes;
`apnoea/estimator/refit.py` then repeats the final fit and compares it with the frozen formula files
(see "Repeat the fit from the open sets" in [`apnoea/README.md`](apnoea/README.md)). The blind
read cannot be repeated without the restricted cohorts; its runner, its pre-statement and its pooled tables are
here.

## Licences

Code: Apache-2.0 ([`LICENSE`](LICENSE)). The formula files, the stamped texts, the paper and its figures:
CC BY 4.0 ([`LICENSE-CC-BY-4.0.txt`](LICENSE-CC-BY-4.0.txt)). Each corpus stays under its own licence.

## Notice

Michal Planicka built and scored everything here, with an AI coding assistant (Claude Code); the paper declares
how. No other group has repeated a figure yet.
