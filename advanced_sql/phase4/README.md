# Phase 4 — RFM customer segmentation
Five additive views in the existing analytics schema. Retrospective snapshot equals the day after the last accepted sale, not today's date. R = days from last accepted sale to snapshot, F = distinct invoice identifiers within customer, M = exact sum of positive accepted sales in integer mills (not profit or predictive CLV). Same contract as unchanged retail_pipeline.py. Shared invoice IDs across customers do not merge customers; multiple lines for one invoice count once. Rejected future dates do not extend the snapshot. No independent proof of source order identity. A customer with no accepted sales is absent.

## Tie-aware scores
For an ascending desirability metric (use negative R, positive F and M), let L be the number of customers with a strictly lower value, E the number with the same value, and N total customers. Score = 1 + floor(5*(2L+E)/(2N)). SQL uses RANK()-1 for L, COUNT partition for E, and exact numeric DIV for the integer quotient. No arbitrary customer-ID tie-break; all tied customers score 3, including a singleton. NTILE(5) can split peers, so it is not equivalent. These are relative scores within the observed population, not calibrated risk. Segment priority exactly matches the Python baseline: Champion if all >=4, Loyal Customer if all >=3, Potential Loyalist if R>=3, At Risk if R<=2 and F>=4, otherwise Regular Customer. The summary shows all five labels including zeros; percentages rounded to six decimal places and may not sum to exactly 100 after rounding.

| View | Grain |
|---|---|
| rfm_snapshot | one row |
| rfm_metrics | customer |
| rfm_scores | customer |
| customer_rfm | customer |
| rfm_segment_summary | segment |

Customer-level exports are local only. Do not publish identifiers or original dataset extracts. Aggregate outputs require review; small cells can be identifying in real datasets. No real-data parity, churn prediction, performance or Power BI deployment claimed.

## Reproduce (Bash, Docker Compose v2)
From repository root, use a fresh dedicated project and temp directory:
```bash
export SQL_INPUT_DIR="$(mktemp -d)"
for case in mixed tied single; do
  mkdir -p "$SQL_INPUT_DIR/$case"
  python advanced_sql/phase4/fixture.py "$SQL_INPUT_DIR/$case/raw.csv" "$case"
  python advanced_sql/phase2/stage.py "$SQL_INPUT_DIR/$case/raw.csv" "$SQL_INPUT_DIR/$case/staged.csv"
done
docker compose -p retail-sql-p4 -f advanced_sql/compose.yml up -d --wait
psql_db() { docker compose -p retail-sql-p4 -f advanced_sql/compose.yml exec -T db psql -X -v ON_ERROR_STOP=1 -U retail "$@"; }
for case in mixed tied single; do
  cp "$SQL_INPUT_DIR/$case/staged.csv" "$SQL_INPUT_DIR/staged.csv"
  psql_db -d retail -c "CREATE DATABASE rfm_$case"
  db() { psql_db -d "rfm_$case" "$@"; }
  db -f /project/phase2/004_raw_clean.sql
  db -f /project/phase3/005_analytics.sql
  db -f /project/phase4/006_rfm.sql
  db -f /project/phase4/check.sql
  db -c "COPY (SELECT * FROM analytics.customer_rfm ORDER BY customer_id) TO STDOUT CSV HEADER" > "$SQL_INPUT_DIR/$case/customer_rfm.csv"
  db -c "COPY (SELECT * FROM analytics.rfm_segment_summary ORDER BY display_order) TO STDOUT CSV HEADER" > "$SQL_INPUT_DIR/$case/rfm_segment_summary.csv"
  python -m advanced_sql.phase4.verify "$SQL_INPUT_DIR/$case/raw.csv" "$SQL_INPUT_DIR/$case" "$case"
done
docker compose -p retail-sql-p4 -f advanced_sql/compose.yml down
```
For fresh runs use a fresh project or intentionally remove only the dedicated disposable volume. CI performs this cleanup. No port exposed. Python reference uses original run() independently from raw fixture, not SQL-produced metrics.

## Learning (40 min)
Exercise: construct a four-customer example with a monetary tie, calculate scores by hand and in SQL, then compare NTILE to tie-aware scoring. Write a query checking segment revenue and customer reconciliation without copying check.sql. Explain why a large recency means a lower R score, why a fixed snapshot matters, and why RFM is not a churn probability. Submit SQL and actual outputs; learner not assessed.
Interview: Why not NTILE? It may split customers with equal metric values into different buckets. Why distinct invoices? Each invoice can have multiple line items; counting lines inflates frequency. Why snapshot after last accepted date? Reproducible retrospective results; rejected dates do not define activity. Does At Risk mean churned? No: it is a rule-based relative grouping without a validated outcome or predictive model.
Acceptance: SQL/Python customer-by-customer parity plus five-label aggregate parity on mixed, tied and singleton synthetic populations; [passed in CI](../ROADMAP.md#phase-4-evidence--adv-sql-phase-04).
