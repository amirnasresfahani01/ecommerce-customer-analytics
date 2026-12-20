\set ON_ERROR_STOP on
BEGIN;
CREATE VIEW analytics.purchase_key_profile AS
SELECT count(*) AS invoice_ids,
       count(*) FILTER (WHERE distinct_customers > 1) AS multi_customer_invoice_ids,
       count(*) FILTER (WHERE distinct_dates > 1) AS multi_date_invoice_ids,
       count(*) FILTER (WHERE distinct_countries > 1) AS multi_country_invoice_ids,
       (SELECT count(*) FROM analytics.customer_invoice) AS purchase_keys,
       (SELECT count(*) FROM analytics.customer_invoice
        WHERE date_trunc('month',first_line_ts) <> date_trunc('month',last_line_ts)) AS multi_month_purchase_keys
FROM analytics.invoice_profile;

CREATE VIEW analytics.finance_kpi AS
WITH sales AS (
    SELECT count(*) AS sale_lines, sum(quantity_units) AS units,
           sum(revenue_mills) AS accepted_sales_mills
    FROM analytics.sale_detail
), buyers AS (
    SELECT count(*) AS customers, sum(purchase_keys) AS purchase_keys,
           count(*) FILTER (WHERE purchase_keys > 1) AS repeat_customers
    FROM analytics.customer_summary
)
SELECT s.*, b.*,
       round(s.accepted_sales_mills / nullif(b.purchase_keys,0),6) AS aov_proxy_mills,
       round(s.accepted_sales_mills / nullif(b.customers,0),6) AS sales_per_customer_mills,
       round(b.repeat_customers::numeric * 100 / nullif(b.customers,0),6) AS repeat_customer_pct
FROM sales s CROSS JOIN buyers b;

CREATE VIEW analytics.monthly_finance_kpi AS
SELECT month_start, sale_lines, customers, active_purchase_keys, revenue_mills AS accepted_sales_mills,
       round(revenue_mills / nullif(active_purchase_keys,0),6) AS active_key_value_mills,
       round(revenue_mills / nullif(customers,0),6) AS sales_per_customer_mills,
       running_mills, mom_pct
FROM analytics.monthly_trends;

CREATE VIEW analytics.historical_customer_value AS
WITH totals AS (
    SELECT customer_id, min(month_start) AS first_month, max(month_start) AS last_active_month,
           count(DISTINCT month_start) AS active_months,
           count(DISTINCT invoice_no) AS purchase_keys,
           sum(revenue_mills) AS observed_sales_mills
    FROM analytics.sale_detail GROUP BY customer_id
), exposures AS (
    SELECT t.*, b.last_month AS observation_end_month,
           (extract(year FROM b.last_month)::integer-extract(year FROM t.first_month)::integer)*12
           + extract(month FROM b.last_month)::integer-extract(month FROM t.first_month)::integer+1 AS exposure_months
    FROM totals t CROSS JOIN analytics.cohort_bounds b
)
SELECT *, round(observed_sales_mills / exposure_months,6) AS monthly_run_rate_mills
FROM exposures;

-- Simple conditional gross-sales scenario, not predictive or profit-based CLV.
CREATE VIEW analytics.customer_value_scenario AS
WITH assumptions(scenario, multiplier) AS (
    VALUES ('low',0.5::numeric),('base',1.0::numeric),('high',1.5::numeric)
)
SELECT h.customer_id, a.scenario, a.multiplier, 12 AS horizon_months,
       round(h.observed_sales_mills * 12 * a.multiplier / h.exposure_months,6) AS projected_sales_mills
FROM analytics.historical_customer_value h CROSS JOIN assumptions a;

CREATE VIEW analytics.value_scenario_summary AS
SELECT scenario, multiplier, horizon_months, count(*) AS customers,
       sum(projected_sales_mills) AS projected_sales_mills
FROM analytics.customer_value_scenario
GROUP BY scenario,multiplier,horizon_months;

-- Equal-value customers remain in one tier, so no arbitrary tie split.
CREATE VIEW analytics.customer_value_pareto AS
WITH tiers AS (
    SELECT observed_sales_mills AS tier_customer_sales_mills,
           count(*) AS customers, sum(observed_sales_mills) AS tier_sales_mills
    FROM analytics.historical_customer_value GROUP BY observed_sales_mills
), cumulative AS (
    SELECT *, sum(customers) OVER () AS total_customers,
           sum(tier_sales_mills) OVER () AS total_sales_mills,
           sum(customers) OVER (ORDER BY tier_customer_sales_mills DESC ROWS UNBOUNDED PRECEDING) AS cumulative_customers,
           sum(tier_sales_mills) OVER (ORDER BY tier_customer_sales_mills DESC ROWS UNBOUNDED PRECEDING) AS cumulative_sales_mills
    FROM tiers
)
SELECT *, round(cumulative_customers*100/total_customers,6) AS cumulative_customer_pct,
       round(cumulative_sales_mills*100/total_sales_mills,6) AS cumulative_sales_pct,
       (cumulative_customers-customers)*5 < total_customers AS in_top20_with_ties
FROM cumulative;

COMMENT ON VIEW analytics.finance_kpi IS 'Positive accepted sales only. Purchase key=(customer_id,invoice_no), provisional proxy not proven order identity.';
COMMENT ON VIEW analytics.monthly_finance_kpi IS 'Monthly revenue per active purchase key, not completed order AOV. A purchase key can span months. Zero-denominator ratios NULL.';
COMMENT ON VIEW analytics.customer_value_scenario IS 'Illustrative 12-month gross sales run-rate scenario, no estimated survival, discount, margin, costs or validated prediction. Customer level local only.';
COMMENT ON VIEW analytics.customer_value_pareto IS 'Descending equal-value tiers. Top 20 percent includes the entire tier crossing the threshold, potentially exceeding 20 percent.';
COMMIT;
