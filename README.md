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

## Dashboard
![Power BI dashboard](assets/powerbi-dashboard.png)

Dashboard (3 pages in the PDF export):
- **Overview:** KPI cards (total monthly sales, total customers, total transactions), customer-segment donut, country slicer, monthly sales trend and a gauge.
- **RFM table:** recency, frequency and monetary value per customer and country, used to flag *Lost Customers*.
- **Products:** top 100 products by total monthly sales.

Demo video: `Dashboard_Interactive_E-commerce_Sales_Analysis_with_Power_BI_Demo.mp4`.

## Key findings
Computed from the dataset after excluding cancelled/invalid rows (`Quantity > 0` and `UnitPrice > 0`, 530,104 rows, Dec 2010 – Dec 2011):

| Metric | Value |
|---|---|
| Total revenue | £10.67M |
| Orders / customers (with ID) | 19,960 / 4,338 |
| Average order value | £534 |
| Top country | United Kingdom, **84.6%** of revenue (£9.03M), then Netherlands, EIRE, Germany, France |
| Peak month | November 2011 (£1.51M), sales climb from September |
| Customer concentration | Top 20% of customers = **74.6%** of revenue |
| Top customer | ID 14646 (£280K) |

Notes: about 132K rows have no `CustomerID`; non-product lines such as `DOTCOM POSTAGE` are included in revenue.

## Related
Same dataset rebuilt in Python/Streamlit: branch `Interactive_E-commerce_Sales_Analysis_with_Python`.
