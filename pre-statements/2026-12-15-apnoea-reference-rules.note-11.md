# Note 11: one check of the UCD reference against the subject table of the makers

Written 16 December 2026, after the fit-side run of the study (its result text is stamped) and before any index value of
the subject table was read. Author: Michal Planicka.

The result text of the fit side names this check as not made yet. This note fixes it before the table is read.

What was read for it: the form of the table only. One sheet, 25 data rows and no row after them, 14 columns. The header
cells: `S/No`, `Study Number`, `Height (cm)`, `Weight (kg)`, `Gender`, `PSG Start Time`, `PSG AHI`, `BMI`, `Age`,
`Epworth Sleepiness Score`, `Study Duration (hr)`, `Sleep Efficiency (%)`, one empty header, `No of data blocks in EDF`.
The program needs this header row as it is here: these 14 cells in this order, each compared after the space characters at
its ends are taken away, and no cell after them.
The kind of each cell: in all 25 rows the cells of `PSG AHI`, `Age`, `Study Duration (hr)` and `Sleep Efficiency (%)`
are number cells, and the cells of `Study Number` and `Gender` are text cells. The pooled form of the study-number
cells: five letters and three digits, 25 different values. All 25 cells of `PSG AHI` are whole numbers. The names of the
UCD recordings in the id map of the study have the form of five small letters and three digits. No value of a data row
was read. The file has the SHA-256 `6229a4ceb2f25d3c785f43d1ec4534c3ef80d1fbdcf4900c6ee78d48e8ef9baf`. The reference
table of the study holds 25 UCD recordings, all kept.

## A11.1 What the check is

A check of the reader of the UCD reference (which events are counted, which hours divide them). The index of the makers
is not a reference of the study: it is used nowhere else, and no estimator is scored against it.

## A11.2 The join

A row of the subject table and a recording of the reference table are joined if the study number, with its letters made
small and with no space character at an end, is the name of the recording as the id map of the study has it. The name of
the recording is not changed in any way, and nothing else of the study number is changed. A row with no recording and a
recording with no row are counted and reported.

The run stops, with no figure, if after this change a study number comes twice, if a recording name comes twice in the id
map, or if a recording comes twice in the reference table.

## A11.3 The figures (pooled; no recording is named)

For each of three variants of the index of the study, against `PSG AHI`:

- a: events in sleep, divided by the hours of sleep (the primary reference of the study);
- b: all counted events, divided by the hours of recording;
- c: all counted events, divided by the hours of sleep.

The figures of each variant: how many pairs; the median, the least and the most of (study minus makers); the median of
the absolute difference; how many pairs are within 0.5, within 1.0 and over 5.0; the rank correlation; in how many pairs
the band differs (under 5; 5 to under 15; 15 to under 30; 30 and over). A difference of exactly 0.5 is within 0.5, and
a difference of exactly 1.0 is within 1.0.

One line that is always printed: which of the variants b and c is nearer to the makers, by the count of pairs within
1.0. With equal counts the line says that they are equal, and neither is named as nearer.

The side of the counted events: the makers' index times `Study Duration (hr)` times `Sleep Efficiency (%)` / 100 is the
count of events that their index implies if it is by the hour of sleep. Against it: the events in sleep of the study,
and all counted events of the study. For each: the median of the difference and the median of the absolute difference.

Two more comparisons, to find the side of a difference: the hours of sleep of the study against
`Study Duration (hr)` times `Sleep Efficiency (%)` / 100; the hours of recording of the study against
`Study Duration (hr)`. For each: the median and the most of the absolute difference, and how many are over 0.25 h.

For the paper: the least and the most of `Age`, and the count of each value of `Gender` as the cell has it (no character
taken away), over the joined rows. No estimator measure is split by them.

The least and the most of a difference are figures of one recording each. They are printed, without a name, for two
reasons: the set is open and the makers' table is public with it, so the figures add nothing that a reader of the set
cannot compute; and without them a rounding difference cannot be told from a fault of the reader in one recording.

## A11.4 What is expected, said before the read

The makers' index comes from the same scored events, so most pairs of variant a should be within 1.0 (the makers' cell
is a whole number). Not known: the divisor of the makers (sleep or recording), whether they count the rows marked as
possible events or periodic breathing (the study counts neither, by its reference rules), and whether their sleep time is the sleep
time of the stage file. A difference is therefore not by itself a fault of the reader.

## A11.5 The rule of the outcome

- AGREES: all 25 rows are joined to the 25 recordings, every joined recording has a primary reference (25 pairs of
  variant a), and at least 23 of the 25 pairs of variant a are within 1.0 (exactly 1.0 counts as within).
- DOES NOT AGREE: anything else.

The program prints the outcome word. The line of the variants b and c, the two lines of the counted events and the two
comparisons of hours are printed with either outcome, so no choice is left after the read. Only where no row at all is
joined is there nothing to compute them from: one line then says that there is no joined row, in the place of the lines
of the counted events, the hours, the age and the sex cells, and each variant line says that it has no pair. A cause
outside these is looked for only under a new note.

Whatever the outcome: the reference table, the frozen objects and the stamped result of the fit side do not change, and
the blind read is not held back. If a fault of the reader is found, it is reported with its size beside the fit-side
result; a refit would be a new study text.

## A11.6 The run

One run of `apnoea/checks/ucd_check.py`, mode `real`. Its out file is `ucd_check_result.txt` in the folder of the
subject table. The path of the out file is not an argument, and the mode does not start where that file is, whole or
not: a second run on the same table file is refused before the table is opened. It prints pooled figures only; the
joined rows are not written. Its self-test (77 checks on made-up rows, a made-up sheet and made-up files) passes.
SHA-256 of the program as it runs, with its two licence lines: `499ff04fd0c1fcdeb3fd83dd84176daa77072df557ff7a2fc1a6d2d905ad37a4`.

The program stops, with no figure and no out file, if an input does not have the form that this note states (the
headers, the 25 data rows, the kinds of the cells, the columns and the line form of the two tables of the study). Such a
stop is not the run: its cause is written into the result line, and the form is put right under a new note before the
one run.

The outcome is a result line under this note, with every figure of A11.3.
