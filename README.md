<!--
  README.md — Lapat: apnoea severity from one-hertz oximetry
  Copyright 2026 Michal Planicka
  SPDX-License-Identifier: Apache-2.0
-->

<div align="center">

# Lapat — apnoea severity from one-hertz oximetry

**An estimate of the apnoea-hypopnoea index of one night, from blood oxygen once a second. Fitted on open
recordings only, tested once on research cohorts that no fit saw.**

*"Lapat po dechu" is Czech for "to gasp for breath".* Lapat is a study, and the name of its estimator.

[![Code: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-2a6fdb?style=for-the-badge)](LICENSE)
[![Formulas, texts and paper: CC BY 4.0](https://img.shields.io/badge/formulas_·_texts_·_paper-CC_BY_4.0-2a6fdb?style=for-the-badge)](LICENSE-CC-BY-4.0.txt)
[![Not a medical device](https://img.shields.io/badge/not_a-medical_device-b3261e?style=for-the-badge)](model-cards/lapat.md)

[![Fitted on open recordings](https://img.shields.io/badge/fitted_on-open_recordings-1f8a5b)](ATTRIBUTION.md)
[![Blind test](https://img.shields.io/badge/one_blind_read-14%2C388_recordings_no_fit_saw-1f8a5b)](#the-two-questions)
[![Fixed before any score](https://img.shields.io/badge/pre--stated-time--stamped_texts-8a5cf6)](pre-statements/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25344371.svg)](https://doi.org/10.5281/zenodo.25344371)
[![Checks](https://github.com/Plantucha/lapat/actions/workflows/check.yml/badge.svg)](https://github.com/Plantucha/lapat/actions/workflows/check.yml)
[![Built with Claude Code](https://img.shields.io/badge/built_with-Claude_Code-D97757?logo=anthropic&logoColor=white)](https://claude.com/claude-code)

A byproduct project of **[Tepna](https://tepna.net)**  ·  [github.com/Plantucha/Tepna](https://github.com/Plantucha/Tepna)  ·  [doi:10.5281/zenodo.22068939](https://doi.org/10.5281/zenodo.22068939)

</div>

**Not a medical device. The estimate is a band for one night, not a diagnosis.**

## The two questions

The questions, the formulas and the tests were fixed in a time-stamped text before any formula was scored. The
formulas were fitted on 405 recordings of three open sets. A scoring session that fitted nothing then read them
once, on 14,388 recordings of four restricted research studies.

| Question | Answer |
|---|---|
| Does a formula of four oximetry terms rank nights by severity better than the plain count of 3 % dips? | **No.** Rank correlation of the formula minus that of the dip count: -0.005 (-0.008 to -0.002). A negative result. |
| Does a dip count with a refitted constant come closer to the laboratory index than the estimate that the application printed before this study? | **Yes.** Median absolute error of the printed estimate minus that of the refitted count: 4.48 (4.22 to 4.72) events per hour. |

The two intervals are at 97.5 %. The rule that was fixed beforehand recommends the **refitted dip count**:

    estimate = exp(0.6433 + 0.8761·log(1 + d3)) − 1

`d3` is the number of 3 % dips per hour of measured oximetry, with no artifact gate. On the pool its median
absolute error is 4.42 events per hour (4.34 to 4.50), its bias is 0.27, and its agreement with the four severity
bands is kappa 0.611 (0.602 to 0.620). It reads high where there is little apnoea (bias 4.83 with a reference
under 5) and low in severe apnoea (bias -8.35 with a reference of 30 or over). It estimates the index of one
scoring rule: against an index under the 4 % rule it reads high (pooled bias 7.84).

Four things that the two answers do not say:

- **The refit moves the bias, not the rank.** The refitted count is a rising function of the plain count of
  3 % dips, so the two rank nights in the same order. Its pooled median absolute error is not smaller than that
  of the plain count: the difference is 0.12 (0.00 to 0.24). The rule compared the refitted count with the
  estimate that the application printed, which counts 4 % dips; it holds no test against the plain 3 % count.
- **The recommended formula is not the best arm of the read.** A secondary arm, the four-term formula with the
  artifact gate, had the largest pooled rank correlation and the smallest pooled median absolute error of the
  ten arms. Against the plain count: rank difference 0.024 (0.020 to 0.027), error difference -0.57 (-0.67 to
  -0.47). No rule chose it, and it was seen after the read, so it is not recommended. It is a question for a
  study with its own pre-statement.
- **"Blind" is a separation of sessions, not of persons.** One author directed both sessions. The session that
  fitted the formulas never loaded an index of a restricted cohort. The scoring session was a second session of
  the same AI assistant: it ran the code from a clean checkout and fitted nothing. The stamps show that the
  texts, the code and the formula files were fixed before the read. They cannot show what a person looked at
  before it; section 0 of the study pre-statement lists what had been read. No other group has repeated the
  read.
- **One of the four studies is not blind for the plain dip count.** Before this study, two reads by the author
  had set a dip rate beside a scored index on the Sleep Heart Health Study, and their pooled figures are public.
  That study gives more than half of the recordings. No formula of this study was fitted or chosen on it. With
  it left out, 6,543 recordings stay: the answer to the first question is still no, but its interval holds zero
  (-0.002 (-0.007 to 0.003)), so on the three studies that no earlier read touched the formula ranks neither
  better nor worse than the plain count. The answer to the second question stays yes (4.74 (4.39 to 5.20)).

The fit and the test used the oximeters of sleep laboratories, and adults only. No figure here is for a ring or a
wrist device.

## What is in this repository

| Folder | What it holds |
|---|---|
| [`paper/`](paper/) | The paper of the study, with its two figures. Not peer reviewed. The Markdown file is the source; [`paper/html/lapat-paper.html`](paper/html/lapat-paper.html) is the same text as a page, and [`paper/lapat-paper.pdf`](paper/lapat-paper.pdf) is that page printed. |
| [`model-cards/lapat.md`](model-cards/lapat.md) | The card: what the estimate is, what it needs, where it is wrong, what not to conclude. |
| [`apnoea/`](apnoea/README.md) | The code: the readers of the reference index, the dip detector and the terms, the fit, the six frozen formula files, the runner of the one blind read, and known-answer tests with lists of planted faults. |
| [`pre-statements/`](pre-statements/) | The stamped texts: the reference rules with their notes 1 to 11, the pre-statement of the study with the result of the fit side, the pre-statement of the blind read with its result. Each has two time stamps of time-stamp services and a proof in the Bitcoin chain. `stamp.py` checks them. |
| [`tools/`](tools/) | `joined_root.py`, which two tests of the start gates need (see below). `corpus_digest.py`, which tells whether a copy of an open set has the bytes of the study. |

No recording is in this repository, and no row of a single recording. The open sets are fetched from their
makers ([`ATTRIBUTION.md`](ATTRIBUTION.md)). The restricted cohorts come from their archive under its agreement;
the blind figures here are figures of the pool and of whole cohorts only.

The folder is named `apnoea/` and the texts are in `pre-statements/` because the stamped texts name these paths.
Where a stamped text says "the
repository" or "the release", it means these same folders. A stamped text is never edited.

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
all. `stamp.py verify` checks the time stamps of the 17 texts. For the two signed stamps of each text that is a
full check, with no network. For the Bitcoin proof it is a part: the tool checks that the proof belongs to the
text and names a block, and it does not ask the chain whether that block holds the value. Neither does the
workflow. That last step needs the OpenTimestamps client and a Bitcoin node or a block explorer:

    pip install opentimestamps-client
    ots verify pre-statements/2026-12-16-lapat-blind-read-prestatement.md.ots

The fit from the open sets needs the three corpora and the reference tables that the loader writes;
`apnoea/estimator/refit.py` then repeats the final fit and compares it with the frozen formula files
(see "Repeat the fit from the open sets" in [`apnoea/README.md`](apnoea/README.md)). The blind
read cannot be repeated without the restricted cohorts; its runner, its pre-statement and its pooled tables are
here.

`tools/corpus_digest.py` holds one digest for each open set, over the files that the loaders read. It tells
whether a copy has the same bytes; `sources` prints the record and the layout of each set. It fetches nothing
and it prints no file name. On 17 December 2026 each of these files of UCD and of PSG-IPA had the SHA-256 that
PhysioNet lists, and each of these files of APSAA and of the two iSLEEPS releases had the MD5 that its host
lists. The files of PSG-Audio were not compared with a list of its host.

## History of this repository

The study was built in a private working repository and moved here on 16 December 2026. The result of the blind
read names two commits of that working repository, `212725d` and `85335db`. They are not in this history and
nobody outside can check them. What binds the code of the read is the SHA-256 of each file: the pre-statement of
the read names them, and the files here have them. On 17 December 2026, before the repository became public, its
history was written again to replace an author address in the commits; no file changed, and the tag `v0.1.0` was
made again on the same files.

The result of the blind read gives two hashes that are easy to mix up: `7b0718…` is the file of pooled tables
that the read wrote, and `2349e7…`, inside those tables, is the input table of recordings.

## Repeat it

No other group has repeated a figure of this study. [`REPLICATION.md`](REPLICATION.md) says what a repetition
needs and how to report one; a result that disagrees will be listed here like one that agrees.

## Cite

Planicka M. Lapat: apnoea severity from one-hertz oximetry. Open-data fit, blind test. Version 0.2.1, 2026.
[doi:10.5281/zenodo.25344371](https://doi.org/10.5281/zenodo.25344371).

This DOI names all versions and leads to the newest; its page lists the DOI of each version. The record holds the
repository as one archive and the paper as a PDF file beside it.

[`CITATION.cff`](CITATION.cff) holds the same for a reference manager. Cite the sets too:
[`ATTRIBUTION.md`](ATTRIBUTION.md) lists them.

## Licences

Code: Apache-2.0 ([`LICENSE`](LICENSE)). The formula files, the stamped texts, the paper and its figures:
CC BY 4.0 ([`LICENSE-CC-BY-4.0.txt`](LICENSE-CC-BY-4.0.txt)). Each corpus stays under its own licence.

## Notice

Michal Planicka built and scored everything here, with an AI coding assistant (Claude Code); the paper declares
how. No other group has repeated a figure yet.
