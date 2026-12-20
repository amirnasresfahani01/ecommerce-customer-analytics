\set ON_ERROR_STOP on
DO $$
BEGIN
    IF (SELECT count(*) FROM analytics.customer_rfm) <> (SELECT count(DISTINCT customer_id) FROM analytics.sale_detail)
       OR (SELECT sum(monetary_mills) FROM analytics.customer_rfm) IS DISTINCT FROM
          (SELECT sum(revenue_mills) FROM analytics.sale_detail)
       OR EXISTS (SELECT 1 FROM analytics.customer_rfm WHERE recency_days < 1 OR frequency < 1 OR monetary_mills < 1
                   OR r_score NOT BETWEEN 1 AND 5 OR f_score NOT BETWEEN 1 AND 5 OR m_score NOT BETWEEN 1 AND 5)
       OR (SELECT count(*) FROM analytics.rfm_segment_summary) <> 5
       OR (SELECT sum(customers) FROM analytics.rfm_segment_summary) <> (SELECT count(*) FROM analytics.customer_rfm)
       OR (SELECT sum(monetary_mills) FROM analytics.rfm_segment_summary) <>
          (SELECT sum(monetary_mills) FROM analytics.customer_rfm)
       THEN RAISE EXCEPTION 'RFM reconciliation failed'; END IF;
    IF EXISTS (SELECT 1 FROM analytics.customer_rfm GROUP BY recency_days HAVING count(DISTINCT r_score) > 1)
       OR EXISTS (SELECT 1 FROM analytics.customer_rfm GROUP BY frequency HAVING count(DISTINCT f_score) > 1)
       OR EXISTS (SELECT 1 FROM analytics.customer_rfm GROUP BY monetary_mills HAVING count(DISTINCT m_score) > 1)
       THEN RAISE EXCEPTION 'Inconsistent scores within ties'; END IF;
END $$;
SELECT * FROM analytics.rfm_segment_summary ORDER BY display_order;
