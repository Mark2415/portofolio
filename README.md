# Extreme Weather Events Detector

Exploratory analysis of 15 years (2010–2024) of daily weather data from Kabupaten Fakfak to check whether extreme-weather parameters relevant to **maritime and agricultural** activity are present.

**Work period:** June 6, 2025 – June 15, 2025

## Tools
Python · pandas · NumPy · matplotlib · seaborn · Jupyter

## Extreme-weather criteria
| Parameter | Column | Criterion |
|---|---|---|
| Max temperature | `TX` | above monthly average |
| Rainfall | `RR` | < 50 mm/day |
| Humidity | `RH_AVG` | between 80% and 90% |
| Wind gust | `FF_X` | > 10 m/s |

## Workflow
1. **Cleaning:** check duplicates; convert placeholder codes `-`, `8888`, `9999` to `NaN`; fill gaps with backward fill; export `Kabupaten fak fak new.csv`.
2. **Aggregation:** monthly mean per year for `TX`, `TN`, `TAVG`, `RR`, `RH_AVG`, `FF_X`.
3. **Visualisation:** one monthly-trend subplot per year (2010–2024) for each variable.
4. **Reports:** monthly-per-year tables in `laporan/`.

## Files
| File | Description |
|---|---|
| `825230014.ipynb` | Analysis notebook |
| `Kabupaten fak fak.csv` / `... new.csv` | Raw / cleaned data |
| `laporan/*.csv` | Monthly-per-year summaries (FF_X, RH_AVG, TN, RR, TAVG, TX) |

> TODO: add 2–3 key findings and a sample chart. The notebook title says 2014–2024 in places but the filter is 2010–2024, so align the wording.
