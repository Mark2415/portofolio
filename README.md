# Interactive E-commerce Sales Analysis with Power BI

An interactive sales dashboard built on top of a SQL Server database, answering: *which countries and customers drive revenue?*

**Work period:** October 15, 2025 – October 17, 2025

## Tools
- SQL Server Management Studio (SSMS) – database creation, bulk loading, validation queries
- Microsoft Power BI – data model and interactive dashboard

## Data
[E-Commerce Data (Kaggle)](https://www.kaggle.com/datasets/carrie1/ecommerce-data), downloaded October 15, 2025.
Columns: `InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country`.

## Workflow
1. Create database `FOTOFOLIO` and a typed `transactions` table (`DECIMAL` price, `DATETIME` date).
2. Load the CSV with `BULK INSERT`.
3. Validate with SQL: top 10 countries by revenue and top 10 customers by spending. Cancelled/invalid rows are excluded (`Quantity > 0 AND UnitPrice > 0`).
4. Build the interactive dashboard in Power BI.

Revenue = `Quantity × UnitPrice`.

## Files
| File | Description |
|---|---|
| `Interactive_E-commerce_Sales_Analysis_with_Power_BI.sql` | Database, table, load and validation queries |
| `Interactive_E-commerce_Sales_Analysis_with_Power_BI.pbix` | Power BI dashboard |
| `Interactive_E-commerce_Sales_Analysis_with_Power_BI.pdf` | Dashboard export |
| `Dashboard_Interactive_E-commerce_Sales_Analysis_with_Power_BI_Demo.mp4` | Demo video |
| `data.csv` | Source data |

## Preview
Watch `Dashboard_Interactive_E-commerce_Sales_Analysis_with_Power_BI_Demo.mp4`.

> TODO: add 2–3 dashboard screenshots and 2–3 key findings (e.g. top country share of revenue).

## Related
Same dataset rebuilt in Python/Streamlit: branch `Interactive_E-commerce_Sales_Analysis_with_Python`.
