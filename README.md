# Missing Data Filler

A web tool that simplifies imputing missing values in raw datasets. I built it to speed up the data preparation phase of my research.

**Live app:** https://data-filler-made-by-mark5412.streamlit.app/
**Work period:** October 18, 2025 – October 21, 2025

## Tools
Python · pandas · NumPy · scikit-learn · Streamlit

## How it works
1. Upload a CSV or Excel (`.xlsx`/`.xls`) file.
2. Tell the app which symbol marks empty data (default `(null)`, e.g. `?`, `N/A`, `-`).
3. Choose a method, preview before/after, and view a missing-data summary.
4. Download the imputed data as CSV.

## Imputation methods
| Data type | Methods |
|---|---|
| Numeric | Mean, Median, Mode, **KNN Imputer** (adjustable K, 1–15), Fill with 0, Do not impute |
| Categorical | Mode, Fill with `MISSING`, Do not impute |

## Screenshot
![Missing Data Filler](missing-data-filler.png)

## Run locally
```bash
pip install -r requirements.txt
streamlit run Missing_data_filler.py
```
On Windows, if `streamlit` is not recognised: `py -3.10 -m streamlit run Missing_data_filler.py`.

Tested on Python 3.10 (Streamlit 1.65, pandas 2.3, scikit-learn 1.7) with the sample file in both CSV and Excel format, all 18 method combinations.

Note: KNN Imputer uses the other numeric columns to find similar rows, so it works best when the file has two or more numeric columns. With a single numeric column it gives results close to Mean.

## Files
| File | Description |
|---|---|
| `Missing_data_filler.py` | Streamlit app |
| `Sample for use.csv` | Example data with missing values |
| `requirements.txt` | Dependencies |

## Example
`Sample for use.csv` has two columns, `date_str` and `rth_hectares`, with 114 of 180 values missing in `rth_hectares`. Keep the default `(null)` symbol (empty cells are always treated as missing), pick **Median** or **Mean**, and compare the before/after preview.
