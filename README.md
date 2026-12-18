# Interactive E-commerce Sales Analysis with Python (Streamlit)

A Streamlit dashboard for exploring e-commerce sales, rebuilt in Python from the Power BI version so both approaches can be compared on the same data.

**Work period:** January 23, 2026

## Tools
Python · pandas · Streamlit · Plotly

## Data
[E-Commerce Data (Kaggle)](https://www.kaggle.com/datasets/carrie1/ecommerce-data), downloaded October 15, 2025.

## Features
- **Data cleaning:** removes rows with `Quantity <= 0` or `UnitPrice <= 0`; computes `sales = Quantity × UnitPrice`.
- **Sidebar filters:** date range, country, number of top products, number of top countries.
- **KPI cards:** Total Sales, Total Orders, Total Customers, Average Order Value.
- **Charts (Plotly):** monthly sales trend, top products by sales, top countries by sales.
- Cached data loading with `st.cache_data`.

## Screenshot
![Streamlit dashboard](streamlit-dashboard.png)

## Run locally
```bash
pip install -r requirements.txt
streamlit run code.py
```
On Windows, if `streamlit` is not recognised, run it through Python from the project folder:
```powershell
py streamlit run code.py
```
Run the command from the project folder, because the app reads `data.csv` from the current directory.

Tested on Python 3.10 (pandas 2.3, Streamlit 1.65) and Python 3.13 (pandas 3.1, Streamlit 1.68).

## Files
| File | Description |
|---|---|
| `code.py` | Streamlit app |
| `requirements.txt` | Dependencies |
| `data.csv` | Source data |

## Key findings
Same cleaning as the Power BI version (530,104 valid rows, Dec 2010 – Dec 2011):
- Revenue £10.67M from 19,960 orders and 4,338 customers (average order value £534).
- United Kingdom contributes 84.6% of revenue; Netherlands, EIRE, Germany and France follow.
- Sales peak in November 2011 (£1.51M) after rising from September.
- Top products by sales include `REGENCY CAKESTAND 3 TIER`, `PAPER CRAFT, LITTLE BIRDIE` and `WHITE HANGING HEART T-LIGHT HOLDER`.
- The December 2011 drop in the monthly chart is because the data ends on December 9, 2011, not a real decline.

## Related
Power BI + SQL version: branch `Interactive_E-commerce_Sales_Analysis_with_Power_BI`.
