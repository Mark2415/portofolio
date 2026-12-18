# Decision Support System: AHP, SAW, WP and MFEP

An interactive Streamlit app that ranks alternatives with four multi-criteria decision-making (MCDM) methods and shows every calculation step.

**Work period:** September 25, 2025 – October 5, 2025

## Tools
Python · pandas · NumPy · Streamlit

## Methods
| Method | Idea |
|---|---|
| **AHP** | Criteria weights from a pairwise-comparison matrix, with Saaty consistency check (CI/CR using the RI table). Ranking: column normalisation, cost criteria inverted (1/x) first |
| **SAW** | Normalise scores (benefit/cost), then weighted sum |
| **WP** | Weighted product: scores raised to the criteria weights |
| **MFEP** | Weighted factor evaluation; cost criteria are reversed on the same scale (max + min − x) |

## Features
- Input data **manually** or by **uploading two CSVs**: a criteria comparison matrix and an alternative score table.
- Step-by-step formulas (LaTeX) and intermediate tables.
- Final score and rank per alternative.

## Screenshot
![SPK app](spk-app.png)

## Run locally
```bash
pip install -r requirements.txt
streamlit run main.py
```
On Windows, if `streamlit` is not recognised: `py -3.10 -m streamlit run main.py`.

## Sample case result
`sample_case/1.csv` is a 6×6 pairwise comparison matrix for criteria `FL, FR, RA, MDA, FDM, FA`; `sample_case/2.csv` has scores of 50 students (`ST0001`–`ST0050`).

- AHP weights: MDA 0.327, FDM 0.327, FL 0.144, FA 0.091, FR 0.056, RA 0.056.
- Consistency: λmax = 6.077, **CR = 0.012** (< 0.10, consistent).
- All criteria as Benefit: all four methods give the same top 5, **ST0016, ST0026, ST0027, ST0029, ST0022**.
- With FA set as Cost: all four methods agree on **ST0033, ST0016, ST0027, ST0026, ST0022**.

Tested on Python 3.10 (Streamlit 1.65, pandas 2.3) with CSV upload and manual input.

## Structure
```
├── main.py          # Streamlit UI
├── Fungsi/          # AHP, SAW, WP, MFEP, Bobot (weights), baca_data (CSV reader)
└── sample_case/     # example inputs
```
