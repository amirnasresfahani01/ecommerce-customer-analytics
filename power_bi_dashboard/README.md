# E-Commerce Customer Analytics: Power BI dashboard

Who are the shop's customers, and how many come back? This one-page dashboard shows monthly sales, customer segments and data quality.

**Status:** the project files pass Microsoft's published schemas. The dashboard has not yet been checked in Power BI Desktop.

## Open it

1. Install the free Power BI Desktop on Windows.
2. Open `RetailCustomers.pbip`.
3. Select **Refresh**. The data is stored inside the project, so no connection or login is needed.

## Check the numbers

With no filters selected, the dashboard should show:

| Measure | Value |
| --- | ---: |
| Accepted Sales | £8,887,209 |
| Total Customers | 4,338 |
| Repeat Customer Rate | 65.6% |
| Average Purchase Value | £479.56 |
| Accepted Line Share | 72.5% |

## Source

Aggregated results from [`uci-results.json`](../advanced_sql/phase8/evidence/uci-results.json). No customer-level records are included. Data: Chen, D. (2015), Online Retail, UCI Machine Learning Repository, CC BY 4.0, https://doi.org/10.24432/C5BW33.
