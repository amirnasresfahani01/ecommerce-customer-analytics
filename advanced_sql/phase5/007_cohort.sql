\set ON_ERROR_STOP on
BEGIN;
CREATE VIEW analytics.cohort_bounds AS
SELECT min(sale_date) AS first_sale_date, max(sale_date) AS last_sale_date,
       min(month_start) AS first_month, max(month_start) AS last_month
FROM analytics.sale_detail;

-- A customer contributes once per active calendar month, regardless of lines.
CREATE VIEW analytics.customer_month_activity AS
SELECT customer_id, month_start AS activity_month,
       count(*) AS sale_lines, sum(revenue_mills) AS revenue_mills
FROM analytics.sale_detail GROUP BY customer_id, month_start;

CREATE VIEW analytics.customer_cohort AS
SELECT customer_id, min(activity_month) AS cohort_month
FROM analytics.customer_month_activity GROUP BY customer_id;

CREATE VIEW analytics.cohort_size AS
SELECT cohort_month, count(*) AS cohort_customers
FROM analytics.customer_cohort GROUP BY cohort_month;

-- Fixed reporting horizon M0..M12; complete rectangular BI grid.
CREATE VIEW analytics.cohort_retention AS
WITH cells AS (
    SELECT s.cohort_month, s.cohort_customers, a.month_age,
           (s.cohort_month + a.month_age * interval '1 month')::date AS activity_month
    FROM analytics.cohort_size s CROSS JOIN generate_series(0,12) AS a(month_age)
), active AS (
    SELECT c.cohort_month, m.activity_month, count(*) AS active_customers,
           sum(m.revenue_mills) AS revenue_mills
    FROM analytics.customer_cohort c
    JOIN analytics.customer_month_activity m USING (customer_id)
    GROUP BY c.cohort_month, m.activity_month
), classified AS (
    SELECT g.*, b.first_sale_date, b.last_sale_date,
           CASE WHEN g.activity_month > b.last_month THEN 'censored'
                WHEN g.activity_month = b.first_month OR g.activity_month = b.last_month
                THEN 'boundary_month'
                ELSE 'within_span' END AS coverage_status,
           a.active_customers, a.revenue_mills
    FROM cells g CROSS JOIN analytics.cohort_bounds b
    LEFT JOIN active a USING (cohort_month, activity_month)
)
SELECT cohort_month, month_age, activity_month, cohort_customers,
       first_sale_date, last_sale_date, coverage_status,
       CASE WHEN coverage_status <> 'censored' THEN coalesce(active_customers,0) END AS active_customers,
       CASE WHEN coverage_status <> 'censored' THEN coalesce(revenue_mills,0::numeric) END AS revenue_mills,
       CASE WHEN coverage_status <> 'censored'
            THEN round(coalesce(active_customers,0)::numeric * 100 / cohort_customers,6)
       END AS retention_pct
FROM classified;

COMMENT ON VIEW analytics.customer_cohort IS 'First observed accepted purchase month, not verified acquisition date. Customer level local only.';
COMMENT ON VIEW analytics.cohort_retention IS 'M0-M12 rectangular grid. NULL means beyond last observed accepted month; zero means no accepted activity within dataset span. Boundary months may be incomplete; even interior coverage is not externally verified. Month activity retention permits reactivation; not survival or churn probability.';
COMMIT;
