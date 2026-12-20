\set ON_ERROR_STOP on
BEGIN;
-- Retrospective snapshot matching the existing Python pipeline.
CREATE VIEW analytics.rfm_snapshot AS
SELECT max(sale_date) + 1 AS snapshot_date
FROM analytics.sale_detail;

CREATE VIEW analytics.rfm_metrics AS
WITH totals AS (
    SELECT customer_id, max(sale_date) AS last_purchase_date,
           count(DISTINCT invoice_no) AS frequency,
           sum(revenue_mills) AS monetary_mills
    FROM analytics.sale_detail
    GROUP BY customer_id
)
SELECT t.customer_id, s.snapshot_date, t.last_purchase_date,
       s.snapshot_date - t.last_purchase_date AS recency_days,
       t.frequency, t.monetary_mills
FROM totals t CROSS JOIN analytics.rfm_snapshot s;

-- rank() is 1 + number strictly below; peer count is number equal.
-- midrank_twice = 2 * (rank - 1) + peers; exact integer quotient.
CREATE VIEW analytics.rfm_scores AS
WITH ranks AS (
    SELECT *,
        count(*) OVER () AS population,
        rank() OVER (ORDER BY recency_days DESC) AS r_rank,
        count(*) OVER (PARTITION BY recency_days) AS r_peers,
        rank() OVER (ORDER BY frequency) AS f_rank,
        count(*) OVER (PARTITION BY frequency) AS f_peers,
        rank() OVER (ORDER BY monetary_mills) AS m_rank,
        count(*) OVER (PARTITION BY monetary_mills) AS m_peers
    FROM analytics.rfm_metrics
)
SELECT customer_id, snapshot_date, last_purchase_date, recency_days, frequency, monetary_mills,
       1 + div(5 * (2 * (r_rank::numeric - 1) + r_peers), 2 * population::numeric)::integer AS r_score,
       1 + div(5 * (2 * (f_rank::numeric - 1) + f_peers), 2 * population::numeric)::integer AS f_score,
       1 + div(5 * (2 * (m_rank::numeric - 1) + m_peers), 2 * population::numeric)::integer AS m_score
FROM ranks;

CREATE VIEW analytics.customer_rfm AS
SELECT *, CASE
    WHEN least(r_score, f_score, m_score) >= 4 THEN 'Champion'
    WHEN least(r_score, f_score, m_score) >= 3 THEN 'Loyal Customer'
    WHEN r_score >= 3 THEN 'Potential Loyalist'
    WHEN r_score <= 2 AND f_score >= 4 THEN 'At Risk'
    ELSE 'Regular Customer'
END AS segment
FROM analytics.rfm_scores;

CREATE VIEW analytics.rfm_segment_summary AS
WITH labels(segment, display_order) AS (
    VALUES ('Champion',1), ('Loyal Customer',2), ('Potential Loyalist',3),
           ('At Risk',4), ('Regular Customer',5)
), totals AS (
    SELECT segment, count(*) AS customers, sum(monetary_mills) AS monetary_mills
    FROM analytics.customer_rfm GROUP BY segment
), population AS (
    SELECT count(*) AS n, sum(monetary_mills) AS mills FROM analytics.customer_rfm
)
SELECT l.segment, l.display_order,
       coalesce(t.customers,0) AS customers,
       coalesce(t.monetary_mills,0::numeric) AS monetary_mills,
       round(coalesce(t.customers,0)::numeric * 100 / nullif(p.n,0),6) AS customer_pct,
       round(coalesce(t.monetary_mills,0::numeric) * 100 / nullif(p.mills,0),6) AS monetary_pct
FROM labels l LEFT JOIN totals t USING(segment) CROSS JOIN population p;

COMMENT ON VIEW analytics.customer_rfm IS 'Historical rule-based segmentation. Snapshot is last accepted sale date plus one day. Frequency is distinct invoice identifiers per customer; not verified orders. Customer-level output local only.';
COMMENT ON VIEW analytics.rfm_segment_summary IS 'Five predefined labels including zero-count segments. Shares rounded individually. Not a churn model.';
COMMIT;
