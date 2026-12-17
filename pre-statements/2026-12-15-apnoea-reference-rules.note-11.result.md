# Note 11, result: the check of the UCD reference against the subject table of the makers

Written 16 December 2026, 09:06 UTC, after the one run of the check. Author: Michal Planicka.

The note was stamped on 16 December 2026 at 09:04 UTC, before any index value of the subject table was read. The run was
made after that, once, with the program that the note names (SHA-256
`499ff04fd0c1fcdeb3fd83dd84176daa77072df557ff7a2fc1a6d2d905ad37a4`), on the table file that the note names. The run did
not stop. Its out file has the SHA-256 `3a8e78013c3dfabab77e30fb29f2c16c08d0f10ff5315dfa96b20664f52a92ac`.

## The outcome by the rule A11.5

DOES NOT AGREE. All 25 rows were joined to the 25 recordings and all 25 have a primary reference, but 15 of the 25 pairs
of variant a are within 1.0, and the rule needs at least 23.

## Every line of the run, as the program printed it

```
rows of the subject table: 25; recordings of the reference table (UCD, kept): 25
rows of the subject table with no recording: 0
recordings with no row of the subject table: 0
joined: 25
variant a (events in sleep, an hour of sleep (the primary reference)): n 25; study minus makers: median -0.94, least -9.76, most 0.27; median absolute 0.94; within 0.5: 3; within 1.0: 15; over 5.0: 2; rank correlation 0.995; band differs: 3
variant b (all events, an hour of recording): n 25; study minus makers: median -3.26, least -17.99, most -0.69; median absolute 3.26; within 0.5: 0; within 1.0: 1; over 5.0: 7; rank correlation 0.961; band differs: 10
variant c (all events, an hour of sleep): n 25; study minus makers: median 0.04, least -0.43, most 3.82; median absolute 0.27; within 0.5: 20; within 1.0: 23; over 5.0: 0; rank correlation 0.998; band differs: 1
nearer of the variants b and c, by the count within 1.0: c (b 1, c 23)
events in sleep of the study minus (makers index times duration times efficiency): median -5.0, median absolute 5.0
all events of the study minus (makers index times duration times efficiency): median 0.2, median absolute 1.5
hours of sleep, study against duration times efficiency: median absolute difference 0.03, most 0.07, over 0.25 h: 0
hours of recording, study against the duration cell: median absolute difference 0.03, most 0.06, over 0.25 h: 0
age of the joined rows: 28 to 68
sex cells of the joined rows: 'F' 4, 'M' 21
outcome by the rule of the note: DOES NOT AGREE
```

## What the lines that the note fixed beforehand show

These are readings of the lines above. They do not change the outcome.

- The line of the variants b and c names c: with all counted events divided by the hours of sleep, 23 of the 25 pairs are
  within 1.0 and the median difference is 0.04. With the hours of recording as the divisor (variant b), 1 pair is within
  1.0.
- The hours agree: for the hours of sleep and for the hours of recording, no recording differs by more than 0.25 h from
  the makers' cells.
- The count of all counted events of the study is near the count that the makers' index implies (median difference 0.2
  events). The count of the events in sleep is lower (median difference -5.0 events).

Read together: the makers' index is near to all the counted events of a recording divided by its hours of sleep. The
primary reference of the study counts only the events that start in scored sleep, by its stamped reference rules. The
difference of variant a is therefore mostly a difference of the definition: events outside scored sleep are in the
makers' index and are not in the reference of the study. The lines show no fault of the reader in the hours or in the
count of all events.

Not explained by these lines: 2 of the 25 pairs of variant c are not within 1.0 (the most is 3.82). By the note, a cause
outside the fixed lines is looked for only under a new note. None is written.

## What does not change

As the note fixed before the read: the reference table, the frozen objects and the stamped result of the fit side do not
change, and the blind read is not held back. The makers' index is not a reference of the study and no estimator is
scored against it. A reader who compares a figure of this study on the UCD set with a figure that uses the makers' index
must know that the two indices differ in this way: over the 25 recordings the primary reference of the study is lower
than the makers' index by a median of 0.94, and the band differs in 3 recordings.

For the paper, from the same run: the age of the 25 persons is 28 to 68 years; the sex cells are 21 `M` and 4 `F`.
