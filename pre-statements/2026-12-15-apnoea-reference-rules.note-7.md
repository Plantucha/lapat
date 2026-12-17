# Note 7: the sensitivity read of the PSG-Audio reference on the cleaned annotation files

Written 15 December 2026, after the read and before any estimator was scored. The rule of the read (note 6) was stamped
before the read. Author: Michal Planicka.

## What ran

The reader `apnoea/loader/psga_clean.py` read the 194 cleaned annotation files once, on 15 December 2026 at 21:14 (UTC),
with the loader of the first table and the oximetry series that the first table run stored. A first try on 5 files ran
before it; only its count lines were read. The files of the run are those named in note 6, with the same hashes.

## Outcome

| entered | used | left out |
|---|---|---|
| 194 | 189 | 5 |

Left out: 2 recordings that the first table dropped, and 3 cleaned files on which the loader stops ("no session
duration"; these are the 3 files that lack their acquisition part).

| measure | primary reference | secondary reference |
|---|---|---|
| pairs | 189 | 189 |
| pairs whose index differs | 157 | 157 |
| pairs whose severity band differs | 8 (4.2 %) | 4 (2.1 %) |
| of these: lower band with the cleaned file | 8 | 4 |
| of these: higher band with the cleaned file | 0 | 0 |
| absolute difference of the index: median | 1.0 | 1.0 |
| absolute difference of the index: highest | 32.1 | 25.7 |
| ratio, cleaned over first: median | 0.981 | 0.981 |
| median index: first set | 58.7 | 54.5 |
| median index: cleaned set | 57.8 | 53.0 |
| bands of the first set (under 5, 5 to under 15, 15 to under 30, 30 and over) | 2 / 2 / 16 / 169 | 2 / 3 / 22 / 162 |
| bands of the cleaned set | 2 / 4 / 20 / 163 | 2 / 4 / 24 / 159 |

Index figures are events per hour.

- The cleaned files of the 189 recordings hold 42653 counted events against 44410 in the first files: 4.0 % fewer. 157
  recordings have fewer events, none has more. The sleep time is the same in all 189.
- The index is lower by about 2 % for a typical recording. For a few recordings the difference is large (highest: 32.1
  events per hour).

## What follows, by rule A6.6

The band of the primary reference differs in 4.2 % of the pairs. This is under the limit of 11.3 %. The paper gives these
measures in one paragraph, and no estimator table is made against the cleaned reference. The fit and all tables use the
first set.

## Hashes (SHA-256)

- the pair table of the run: `dd8bb051d2f7e0ff7f3c38a7782dfb2ab2ba733d89bcbf4c6725f12624ff4c07`
- the measures of the run: `2f36df2383ff3f61e46be37f4d74ef6fba375a62c80bb94aee29885306221738`
