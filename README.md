# Extreme Weather Events Detector

Exploratory analysis of 15 years (2010–2024) of daily weather data from Kabupaten Fakfak to check whether extreme-weather parameters relevant to **maritime and agricultural** activity are present.

**Work period:** June 6, 2025 – June 15, 2025

## Tools
Python · pandas · NumPy · matplotlib · seaborn · Jupyter

## Extreme-weather criteria
| Parameter | Column | Criterion |
|---|---|---|
| High max temperature | `TX` | above the 2010–2024 average for the same month |
| Heavy rain | `RR` | ≥ 50 mm/day (BMKG heavy-rain threshold) |
| Very high humidity | `RH_AVG` | > 90% |
| Strong wind | `FF_X` | > 10 m/s |

## Workflow
1. **Cleaning:** check duplicates; convert placeholder codes `-`, `8888`, `9999` to `NaN`; fill gaps with backward fill; export `Kabupaten fak fak new.csv`.
2. **Aggregation:** monthly mean per year for `TX`, `TN`, `TAVG`, `RR`, `RH_AVG`, `FF_X`.
3. **Visualisation:** one monthly-trend subplot per year (2010–2024) for each variable.
4. **Reports:** monthly-per-year tables in `laporan/`.
5. **Detection:** flag and count days meeting each extreme criterion per year.

## Files
| File | Description |
|---|---|
| `825230014.ipynb` | Analysis notebook |
| `Kabupaten fak fak.csv` / `... new.csv` | Raw / cleaned data |
| `laporan/*.csv` | Monthly-per-year summaries (FF_X, RH_AVG, TN, RR, TAVG, TX) |

## Key findings
5,478 days analysed (2010–2024):

| Criterion | Days | Share | Notes |
|---|---|---|---|
| High max temperature | 2,849 | 52.0% | 2024 has the most (299 days) |
| Heavy rain (≥ 50 mm) | 285 | 5.2% | 2024 highest (33 days), 2014–2015 lowest (5 days each). Wettest months June–July |
| Very high humidity (> 90%) | 829 | 15.1% | Concentrated in 2010–2012 and 2024 |
| Strong wind (> 10 m/s) | 42 | 0.8% | 1–5 days per year; peak gust 24 m/s |

Mean yearly temperature rises from 25.4 °C (2011) to 26.6 °C (2024), and 2024 tops both the high-temperature and heavy-rain counts.

Conclusion: extreme parameters relevant to maritime and agricultural activity are present in every year of the period. Heavy rain and strong wind are infrequent but recurring, while hot days and heavy rain both peak in 2024.

## Data quality notes
- 7,804 cells were `-` and 376 rainfall values were `8888` (BMKG code for "not measured"); all were back-filled, so long gaps copy the next available value.
- Zero days above 90% humidity in 2013–2014 looks like a gap-filling artifact rather than real weather.
- Row 2 of the raw CSV is dated `2/2/2025`; it is most likely January 2, 2010 and is excluded by the 2010–2024 filter.
