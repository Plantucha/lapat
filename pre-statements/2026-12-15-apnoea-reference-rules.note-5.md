# Note 5: the APSAA table and the PSG-IPA table

Written 15 December 2026, after the two tables and before any estimator was scored against them. The rules of these tables
(note 4) were stamped before the tables were written. Author: Michal Planicka.

## What ran

Two writers (`apnoea/loader/reftable_apsaa.py` with the loader `apnoea/loader/apsaa.py`, and `apnoea/loader/reftable_ipa.py`
with the loader `apnoea/loader/ipa.py`) read the APSAA archive and the breathing subset of PSG-IPA on 15 December 2026 at
20:48 (UTC). Before they ran, the loaders and the writers passed their known-answer test on synthetic files only (169
checks), and the test was checked with 80 faults put into the four files one at a time: it failed for each of them. A first
try of the writers on 3 APSAA recordings and on 1 PSG-IPA recording ran before the full run; only its count lines were read.

## Choices of the code that note 4 does not state

They were fixed in the code before the full run. None was changed after a figure was seen.

1. A4.2: every annotation row is checked for its form (three cells, a time with minutes and seconds under 60, a length that
   is a number), also a row whose name is not counted.
2. A4.3: the test against the end of the oximetry series is made for the counted events. A row that is not counted may lie
   after the end.
3. A4.1: a folder that lacks one of the three files is dropped ("a file of the recording is absent").
4. A5.7: the standard deviation is the sample one (divisor: scorings minus 1). A recording enters a measure with 2 scorings
   or more. The range as a share of the median index is taken where the median index is above zero.
5. A5.5: the series of a recording is stored once, at the length of its signal file.

## APSAA

| entered | used | dropped |
|---|---|---|
| 32 | 32 | 0 |

| reference | recordings | under 5 | 5 to under 15 | 15 to under 30 | 30 and over | median index |
|---|---|---|---|---|---|---|
| secondary | 32 | 1 | 1 | 13 | 17 | 31.9 |

- There is no primary reference (no staging). These figures are per hour of valid oximetry and are not pooled with the
  per-sleep-hour figures of notes 1 and 3.
- 8707 events are counted; 99.6 % of them start on a second with a valid oximetry value. No counted event is shorter than
  10 s.
- 99.6 % of the 235 recording hours have a valid oximetry value and 99.5 % a valid pulse value. Every recording has 2 h or
  more of both.
- APSAA is mostly moderate and severe, like PSG-Audio. It adds a second home-type test set and no recording to the lower
  bands.

## PSG-IPA: the spread between scorers

5 recordings; 12 manual scorings and 12 corrected scorings of each; all 120 scorings are used, and each has both references.
The sleep time of a recording is the same for all its scorers (the scorers marked breathing events on a given staging), so
the spread below comes from the events alone. Index figures are events per hour.

| measure | manual, primary | manual, secondary | corrected, primary | corrected, secondary |
|---|---|---|---|---|
| range between scorers: median of the 5 recordings | 6.2 | 4.4 | 5.3 | 4.3 |
| range between scorers: highest | 10.9 | 10.3 | 9.7 | 9.5 |
| range as a share of the median index: median | 1.13 | 1.09 | 0.73 | 0.74 |
| range as a share of the median index: highest | 1.61 | 1.61 | 1.19 | 1.20 |
| standard deviation between scorers (root mean square) | 2.3 | 2.1 | 1.8 | 1.7 |
| recordings whose scorers do not all give one band | 4 of 5 | 3 of 5 | 3 of 5 | 4 of 5 |
| scorer pairs of one recording with the same band | 241 of 330 (73.0 %) | 257 of 330 (77.9 %) | 248 of 330 (75.2 %) | 235 of 330 (71.2 %) |

- The median primary index of the manual scorers is under 5 in 2 recordings, 5 to under 15 in 2, and 30 or over in 1. The
  subset is mostly mild, so the relative spread is large.
- Read with care: 5 recordings, one laboratory, no confidence interval. The figures say that two trained scorers of the same
  night give a different severity band in about one pair of four, and that a difference of about 2 events per hour (one
  standard deviation) between an estimate and one scorer's index is inside the noise of the reference at these index levels.
- Scored sleep is 86 % of the staged time, and 99.7 % of the staged time has a valid oximetry value. 0.5 % of the counted
  events of the manual scorings and 1.0 % of those of the corrected scorings start outside scored sleep.

## Hashes (SHA-256)

- `apnoea/loader/apsaa.py`: `7c929a1d66035e388494859563997a7a003df1a8d4f359b6fa6fe29f1ddc9050`
- `apnoea/loader/ipa.py`: `f92323df6d899c7c73606ac2042f668e05265e6e34aa4e6a3663f1683e55740c`
- `apnoea/loader/reftable_apsaa.py`: `73d4a3190809882178490ea2579bde1228f07f8d09591e682a0f2229e7f582ca`
- `apnoea/loader/reftable_ipa.py`: `e0c6aa32f4dd583e7fed8265740a7881015c5958f2394ff72f96f6803a865769`
- `apnoea/tests/apsaa_ipa_kat.py`: `69a6c24e328c25d021cb146b178889c6f64c48a34885a6fa13d84c285898def7`
- the APSAA table of the run: `56c290e87547de98567229637468f0becaa04446c61ba2b919b8f1e5b9ed73c0`
- the PSG-IPA table of the run: `94551cfd7579d97128364fd3b256ae513178defd378ed32aea02c2ad723bc652`
- the PSG-IPA measures of the run: `9ddcf30420df9652a5c5d99882dfdce859f4af31c4cde6096c0b295c7ddaa1c3`

The run used these five files as they are in this repository, with the files `ahiref.py` and `oxiread.py` of the first table
without their two licence lines.
