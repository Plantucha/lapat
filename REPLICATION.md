<!--
  REPLICATION.md — Lapat: how to repeat the study, and how to report it
  Copyright 2026 Michal Planicka
  SPDX-License-Identifier: CC-BY-4.0
-->

# Repeat the study

One author made this study, with two sessions of one AI assistant. The time stamps show that the texts, the code
and the formulas were fixed before the blind read. They cannot show that the read was honest. Only a second group
can show that, and no group has done it yet. This page is an invitation.

## What you can repeat, from the least work to the most

1. **The stamps and the tests** (minutes, no data). The commands are in [`README.md`](README.md), "Run the tests".
   Add `ots verify` for the Bitcoin proofs.
2. **The fit** (the three open corpora). "Repeat the fit from the open sets" in
   [`apnoea/README.md`](apnoea/README.md): `refit.py` fits every formula again from tables that you write
   yourself and compares the coefficients with the frozen files in `apnoea/objects/`.
3. **The blind read** (the four restricted studies). Ask the National Sleep Research Resource for the Sleep
   Heart Health Study, the Multi-Ethnic Study of Atherosclerosis, the Cleveland Family Study and the
   Osteoporotic Fractures in Men Study. The pre-statement of the read
   ([`pre-statements/2026-12-16-lapat-blind-read-prestatement.md`](pre-statements/2026-12-16-lapat-blind-read-prestatement.md))
   names the dataset file and the column of each reference (section 3), the input series (section 4), the
   table (section 5) and who enters (section 6). Write that table and the series files with your own code, then
   run `apnoea/blind/run_blind.py check` and `real`. Your pooled tables should equal the tables of the result
   text; the one place where they need not is named there (the pulse channel of one study).
4. **A cohort that this study never read.** This is worth the most. The formula files are frozen: score them
   once, with the reference under the 3 % rule, and report the measures of section 7 of the study text. The
   gated four-term formula (`A2b-g.json`) was the best arm of our read and no rule chose it; a read on new
   persons is the test that it still needs.

## What not to do

- Do not fit anything on a restricted study, and do not choose a formula after you have seen its score.
- Do not publish a line of one recording or a figure of a group with fewer than 10 recordings. The data use
  agreements of the studies forbid it.
- Write down what you will compute before you compute it. A time stamp costs nothing: `pre-statements/stamp.py`.

## How to report

Open an issue in this repository, or write to the author through it. Give: which step, the commit or the release
that you used, your pooled figures with their intervals, and every difference from the texts here. The README
will list each repetition with its outcome, whether it agrees with this study or not.
