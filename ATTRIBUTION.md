# Attribution

The two formulas of this study were fitted on the open sets below. Each set stays under its own licence. If you
use or redistribute the formula files, keep this file with them and cite the sets you rely on. The full citations
are in the reference list of the paper.

| set | licence | record | part in the study |
|---|---|---|---|
| UCD sleep apnoea database (St. Vincent's University Hospital / University College Dublin) | ODC-By 1.0 | physionet.org/content/ucddb, doi:10.13026/C26C7D | fit, one fold |
| iSLEEPS, first release | CC BY 4.0 | doi:10.5281/zenodo.14873844 | fit, one fold with the second release |
| iSLEEPS, second release | CC BY 4.0 | doi:10.6084/m9.figshare.29253068.v2 | fit, one fold with the first release |
| PSG-Audio | CC BY 4.0 | doi:10.11922/sciencedb.00345 | fit, one fold |

In no fit, read only for the spread between scorers: PSG-IPA (CC BY 4.0, doi:10.13026/esx0-nw71).

In no fit, read as a test set only, with no figure of it in the paper: APSAA (doi:10.5281/zenodo.14096541;
Gonzalez-Martinez et al., EURASIP J Audio Speech Music Process 2025, doi:10.1186/s13636-025-00410-9). Its record
carries an open licence field, and its description limits use to academic purposes with no redistribution; it is
treated under the narrower terms.

The Dublin database and PSG-IPA come from the PhysioNet archive: Goldberger AL, Amaral LAN, Glass L, et al.
PhysioBank, PhysioToolkit, and PhysioNet: components of a new research resource for complex physiologic signals.
Circulation 2000;101(23):e215-e220.

## Evaluated on, never fitted

The blind figures rest on four studies of the National Sleep Research Resource, which no formula was fitted on:
the Sleep Heart Health Study, the Multi-Ethnic Study of Atherosclerosis, the Osteoporotic Fractures in Men Sleep
Study and the Cleveland Family Study. Their data are not redistributed here. The funding statements that the
archive asks for are printed verbatim in the acknowledgements of the paper.

## Software that the study uses and cites

| software | licence | record | part in the study |
|---|---|---|---|
| Tepna | Apache-2.0 | doi:10.5281/zenodo.22068939 | the application whose estimate is tested; the dip detector is a port of its detector |
| Klimbat, version 0.4.6 | Apache-2.0 (code), CC BY 4.0 (coefficient tables) | doi:10.5281/zenodo.24862629 | its oximeter formula gives the estimated sleep hours of the sleep-time arms; its stamp tool is `pre-statements/stamp.py` |
