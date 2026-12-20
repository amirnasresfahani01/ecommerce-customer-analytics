\set ON_ERROR_STOP on
DO $$
BEGIN
    IF (SELECT count(*) FROM analytics.customer_cohort) <>
       (SELECT count(DISTINCT customer_id) FROM analytics.sale_detail)
       OR (SELECT sum(cohort_customers) FROM analytics.cohort_size) <>
          (SELECT count(*) FROM analytics.customer_cohort)
       OR (SELECT count(*) FROM analytics.cohort_retention) <>
          (SELECT count(*) * 13 FROM analytics.cohort_size)
       OR EXISTS (SELECT 1 FROM analytics.cohort_retention GROUP BY cohort_month,month_age HAVING count(*)<>1)
       OR EXISTS (SELECT 1 FROM analytics.cohort_retention WHERE month_age=0 AND
          (active_customers IS DISTINCT FROM cohort_customers OR retention_pct IS DISTINCT FROM 100::numeric))
       OR EXISTS (SELECT 1 FROM analytics.cohort_retention WHERE
          (coverage_status='censored' AND (active_customers IS NOT NULL OR revenue_mills IS NOT NULL OR retention_pct IS NOT NULL))
          OR (coverage_status<>'censored' AND
              (active_customers IS NULL OR revenue_mills IS NULL OR retention_pct IS NULL
               OR active_customers<0 OR active_customers>cohort_customers OR retention_pct NOT BETWEEN 0 AND 100)))
       THEN RAISE EXCEPTION 'Cohort grid invariants failed'; END IF;
    IF (SELECT sum(revenue_mills) FROM analytics.customer_month_activity) IS DISTINCT FROM
       (SELECT sum(revenue_mills) FROM analytics.sale_detail)
       THEN RAISE EXCEPTION 'Customer-month revenue reconciliation failed'; END IF;
END $$;
SELECT cohort_month, month_age, coverage_status, active_customers, retention_pct
FROM analytics.cohort_retention WHERE month_age<=5 ORDER BY cohort_month,month_age;
