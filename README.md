# Analysis code: district geography of suspected diabetes and hypertension flagged at Korean general health screening, 2011-2024

Code-only repository (version 1.0.0).

This repository contains the data-processing and analysis code for an ecological spatio-temporal analysis of approximately sex- and age-standardised counts of attendees flagged as suspected diabetes or hypertension at general health screening in 229 districts of the Republic of Korea, 2011-2024. No data, results or manuscript files are included. All inputs are publicly released aggregate statistics.

## Software
Python 3.9 (pandas, numpy, geopandas, statsmodels, pymannkendall), R 4.x with INLA, sf and spdep.

## Environment variables

- `ST_REF_DATASET`: path to the reference SQLite dataset of district-year indicators (public statistics compiled by district and year)
- `ST_KOSIS_RAW`: folder with the KOSIS general health screening tables DT_35007_N098, N103 (district by sex) and N099, N104 (national by sex and age), as downloaded
- `ST_FBDZIP`: folder with resident registration population by district, sex and 5-year age group, one CSV per year
- `ST_SHP`: district boundary shapefile (229 districts)
- `ST_GRAPH`: INLA graph file of the 593-edge contiguity graph
- `ST_DATA_ROOT`: folder holding auxiliary public files referenced by the shared scripts
- `ST_THREADS`: INLA threads (1 used)
- `SK_RSLOTS`: parallel R jobs (1 used)

## Order of execution

| Step | Script | Purpose |
|---|---|---|
| 1 | `01_스크립트/99U_build_Estd_undx.py (and _undxh, _undxd)` | Flagged attendee counts (first-stage judgement, suspected hypertension or diabetes; and each condition) and attendees by district and sex, reconciliation with national totals, approximately sex- and age-standardised expected counts |
| 2 | `04_분석/UNDX/gate/code/06_village_corrections.py` | Corrections of village sports facility counts with verified source-table row errors |
| 3 | `04_분석/UNDX/build_pool_from_sqlite_undx.py, 04_분석/UNDX/build_pool_undx_additions.py` | District-year covariate pool from the reference dataset |
| 4 | `04_분석/UNDX/gate/code/10_undx_cell_gate.py, 13_judgement_composition_gate.py` | Cell-level checks (year jumps, boundary changes, unit breaks) and judgement-composition check |
| 5 | `04_분석/UNDX/make_pool_sets_undx.py, make_pool_sets_undx_v2.py, make_component_sets_undx.py` | Model settings sets_<TAG>_<version>.json and hypothesis tables, hashed before fitting |
| 6 | `ST_VER=<version> python3 01_스크립트/80_build_disease_panel_v.py <TAG>` | Analytic panels for the combined outcome (UNDX) and the two conditions (UNDXH, UNDXD) |
| 7 | `04_분석/UNDX/make_nco_perio.py` | Negative-control outcome panel used by 88g |
| 8 | `bash 04_분석/UNDX/run_undx_S3.sh, then VER_MAIN=std3 bash 04_분석/UNDX/run_undx_chain.sh` | Main model, sensitivity versions, likelihoods, period models and maps, extra analyses, Knorr-Held models, multiverse, sensitivity suite, posterior predictive checks |
| 9 | `bash 04_분석/UNDX/run_undx_components.sh, run_undx_components_sens.sh, run_undx_components_kh.sh` | Main, sensitivity and Knorr-Held models for the two conditions |
| 10 | `python3 04_분석/UNDX/91_undx_moran_components.py, 90_undx_summary_numbers.py, 92_undx_components_numbers.py` | Yearly Moran's I and trends, robustness verdicts, E-values, false discovery rates and the numbers files used for all reported values |
| 11 | `05_figures/figs_undx.py` | Figures 1-2 from the results files |

## Data sources
National Health Insurance Service general health screening statistics on KOSIS (tables DT_35007_N098, N099, N103 and N104), Korea Community Health Survey district estimates, resident registration population (Statistics Korea, KOSIS) and other national district indicators.

## Korean identifiers
Folder names (`01_스크립트/` scripts, `02_패널/` panels created by the code, `04_분석/` analysis), some column and region names, variable labels and console messages are in Korean because the source tables and the shared pipeline are Korean; they are left unchanged so that the code runs on the original files. Comments are in English or were removed.

## Licence
MIT (see LICENSE).

## Citation
See CITATION.cff.
