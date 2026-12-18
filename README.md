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

## Run locally
```bash
pip install pandas streamlit plotly
streamlit run code.py
```

## Files
| File | Description |
|---|---|
| `code.py` | Streamlit app |
| `data.csv` | Source data |

> TODO: add a screenshot and the live app link if deployed.

## Related
Power BI + SQL version: branch `Interactive_E-commerce_Sales_Analysis_with_Power_BI`.
