\set ON_ERROR_STOP on
BEGIN;
CREATE SCHEMA analytics;

-- Many-to-one joins: each dimension key is unique. Preserve line grain.
CREATE VIEW analytics.sale_detail AS
SELECT s.source_row, i.invoice_no, c.customer_id, p.stock_code, s.product_description,
       g.country_name, s.invoice_ts, s.invoice_ts::date AS sale_date,
       date_trunc('month', s.invoice_ts)::date AS month_start,
       s.quantity_units, s.unit_price, s.revenue_mills
FROM retail_v2.sale_line s
JOIN retail_v2.invoice i USING (invoice_no)
JOIN retail_v2.customer c USING (customer_id)
JOIN retail_v2.product p USING (stock_code)
JOIN retail_v2.country g USING (country_name);

-- Invoice identifiers are not presumed to uniquely identify customer/date/country.
CREATE VIEW analytics.invoice_profile AS
SELECT invoice_no, count(*) AS sale_lines,
       count(DISTINCT customer_id) AS distinct_customers,
       count(DISTINCT sale_date) AS distinct_dates,
       count(DISTINCT country_name) AS distinct_countries,
       sum(revenue_mills) AS revenue_mills
FROM analytics.sale_detail GROUP BY invoice_no;

-- Provisional purchase proxy: unique (customer_id, invoice_no).
CREATE VIEW analytics.customer_invoice AS
SELECT customer_id, invoice_no, min(invoice_ts) AS first_line_ts,
       max(invoice_ts) AS last_line_ts, count(*) AS sale_lines,
       count(DISTINCT country_name) AS distinct_countries,
       sum(revenue_mills) AS revenue_mills
FROM analytics.sale_detail GROUP BY customer_id, invoice_no;

CREATE VIEW analytics.country_rank AS
WITH totals AS (
    SELECT country_name, count(*) AS sale_lines, count(DISTINCT customer_id) AS customers,
           count(DISTINCT (customer_id, invoice_no)) AS purchase_keys, sum(revenue_mills) AS revenue_mills
    FROM analytics.sale_detail GROUP BY country_name
)
SELECT *, dense_rank() OVER (ORDER BY revenue_mills DESC) AS revenue_rank FROM totals;

CREATE VIEW analytics.product_rank AS
WITH totals AS (
    SELECT stock_code, count(*) AS sale_lines, sum(quantity_units) AS units,
           count(DISTINCT customer_id) AS customers, sum(revenue_mills) AS revenue_mills
    FROM analytics.sale_detail GROUP BY stock_code
)
SELECT *, dense_rank() OVER (ORDER BY revenue_mills DESC) AS revenue_rank FROM totals;

CREATE VIEW analytics.customer_summary AS
WITH totals AS (
    SELECT customer_id, count(*) AS purchase_keys, sum(sale_lines) AS sale_lines,
           sum(revenue_mills) AS revenue_mills
    FROM analytics.customer_invoice GROUP BY customer_id
)
SELECT *, revenue_mills > (SELECT avg(revenue_mills) FROM totals) AS above_mean,
       dense_rank() OVER (ORDER BY revenue_mills DESC) AS revenue_rank
FROM totals;

-- Calendar spans observed accepted-sale months, not the unknown full observation window.
CREATE VIEW analytics.monthly_sales AS
WITH bounds AS (
    SELECT min(month_start) AS first_month, max(month_start) AS last_month
    FROM analytics.sale_detail
), calendar AS (
    SELECT generate_series(first_month::timestamp, last_month::timestamp, interval '1 month')::date AS month_start
    FROM bounds
), totals AS (
    SELECT month_start, count(*) AS sale_lines, count(DISTINCT customer_id) AS customers,
           count(DISTINCT (customer_id, invoice_no)) AS active_purchase_keys,
           sum(revenue_mills) AS revenue_mills
    FROM analytics.sale_detail GROUP BY month_start
)
SELECT c.month_start, coalesce(t.sale_lines,0) AS sale_lines,
       coalesce(t.customers,0) AS customers, coalesce(t.active_purchase_keys,0) AS active_purchase_keys,
       coalesce(t.revenue_mills,0::numeric) AS revenue_mills
FROM calendar c LEFT JOIN totals t USING (month_start);

CREATE VIEW analytics.monthly_trends AS
WITH changes AS (
    SELECT *, lag(revenue_mills) OVER (ORDER BY month_start) AS previous_mills,
           lead(revenue_mills) OVER (ORDER BY month_start) AS next_mills,
           sum(revenue_mills) OVER (ORDER BY month_start ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_mills
    FROM analytics.monthly_sales
)
SELECT *, revenue_mills - previous_mills AS change_mills,
       round((revenue_mills - previous_mills) * 100.0 / nullif(previous_mills,0),6) AS mom_pct
FROM changes;

COMMENT ON VIEW analytics.monthly_sales IS 'One row per month between first and last observed accepted sale. Zero means no accepted lines in that month, not confirmed zero business activity. Distinct counts not additive.';
COMMENT ON VIEW analytics.customer_invoice IS 'Provisional purchase key (customer_id, invoice_no); not a verified business order ID.';
COMMENT ON VIEW analytics.sale_detail IS 'Local line-level view; contains customer identifiers. Do not publish without review.';
COMMIT;
