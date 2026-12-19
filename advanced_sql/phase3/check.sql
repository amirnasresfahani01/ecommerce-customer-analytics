\set ON_ERROR_STOP on
DO $$
BEGIN
    IF (SELECT count(*) FROM analytics.sale_detail) <> (SELECT count(*) FROM retail_v2.sale_line)
       OR (SELECT sum(revenue_mills) FROM analytics.sale_detail) IS DISTINCT FROM
          (SELECT sum(revenue_mills) FROM retail_v2.sale_line)
       OR (SELECT count(DISTINCT source_row) FROM analytics.sale_detail) <> (SELECT count(*) FROM analytics.sale_detail)
    THEN RAISE EXCEPTION 'Join fan-out or missing rows'; END IF;
    IF (SELECT count(*) FROM analytics.sale_detail) <> 10
       OR (SELECT sum(revenue_mills) FROM analytics.sale_detail) <> 19000
       OR (SELECT count(*) FROM analytics.customer_invoice) <> 7
       OR (SELECT distinct_customers FROM analytics.invoice_profile WHERE invoice_no = 'A1') <> 2
       OR (SELECT distinct_countries FROM analytics.invoice_profile WHERE invoice_no = 'A1') <> 2
       OR (SELECT distinct_dates FROM analytics.invoice_profile WHERE invoice_no = 'A1') <> 3
       OR (SELECT revenue_mills FROM analytics.monthly_sales WHERE month_start = '2024-02-01') IS DISTINCT FROM 0::numeric
       OR (SELECT mom_pct FROM analytics.monthly_trends WHERE month_start = '2024-03-01') IS NOT NULL
       OR (SELECT running_mills FROM analytics.monthly_trends WHERE month_start = '2024-04-01') <> 19000
       OR NOT EXISTS (SELECT 1 FROM analytics.product_rank WHERE revenue_rank IN (
            SELECT revenue_rank FROM analytics.product_rank GROUP BY revenue_rank HAVING count(*) > 1))
    THEN RAISE EXCEPTION 'Golden fixture failed'; END IF;
END $$;
SELECT * FROM analytics.monthly_trends ORDER BY month_start;
