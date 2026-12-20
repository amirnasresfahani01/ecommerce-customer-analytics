\set ON_ERROR_STOP on
DO $$
BEGIN
    IF (SELECT accepted_sales_mills FROM analytics.finance_kpi) IS DISTINCT FROM
       (SELECT sum(observed_sales_mills) FROM analytics.historical_customer_value)
       OR (SELECT accepted_sales_mills FROM analytics.finance_kpi) IS DISTINCT FROM
       (SELECT sum(accepted_sales_mills) FROM analytics.monthly_finance_kpi)
       OR (SELECT purchase_keys FROM analytics.finance_kpi) IS DISTINCT FROM
       (SELECT count(*)::numeric FROM analytics.customer_invoice)
       OR (SELECT count(*) FROM analytics.customer_value_scenario) <>
          (SELECT count(*)*3 FROM analytics.historical_customer_value)
       OR EXISTS (SELECT 1 FROM analytics.historical_customer_value WHERE exposure_months < active_months OR active_months<1)
       OR EXISTS (SELECT 1 FROM analytics.monthly_finance_kpi WHERE active_purchase_keys=0 AND
          (active_key_value_mills IS NOT NULL OR sales_per_customer_mills IS NOT NULL))
       OR NOT EXISTS (SELECT 1 FROM analytics.customer_value_pareto WHERE cumulative_customer_pct=100 AND cumulative_sales_pct=100)
    THEN RAISE EXCEPTION 'Finance invariants failed'; END IF;
END $$;
SELECT * FROM analytics.finance_kpi;
SELECT * FROM analytics.value_scenario_summary ORDER BY multiplier;
