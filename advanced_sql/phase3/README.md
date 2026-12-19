# Phase 3 — Advanced SQL and BI views
Builds on retail_v2 without modifying its tables. No data from the original dataset is newly processed by this SQL workflow. Synthetic edge cases: repeated exact raw record, different raw descriptions yielding the same projected fact, reused invoice ID across customers/countries/dates, tied product ranks, empty intervening month, cancellations and missing customer IDs.

## Metric and grain contract
All revenue_mills values are integer thousandths of source currency, aggregated exactly as numeric; divide by 1000 only for display. Positive accepted sales only, excluding returns and unidentified customers; not net revenue or profit. Purchase key = (customer_id, invoice_no), a provisional analytical proxy until source order identity is profiled. It can span dates/countries/months. Active purchase keys and distinct customers within a country/month are non-additive across groups. No AOV or lifetime forecast is claimed. Dates are source local naive times. Month spine from first to last observed accepted month; zeros indicate no accepted rows, not proven zero business activity. First/last months may be partial; MoM is descriptive, not necessarily comparable. MoM undefined for no prior month or zero denominator (NULL). LAG and LEAD use calendar months. DENSE_RANK preserves ties; consumers sort by rank and stable dimension key. No default row order guaranteed.

| View | Grain | SQL technique |
|---|---|---|
| sale_detail | source row | many-to-one joins |
| invoice_profile | invoice identifier | cardinality profiling |
| customer_invoice | customer + invoice | composite aggregation |
| country_rank | country | CTE and dense rank |
| product_rank | stock code | CTE and dense rank |
| customer_summary | customer | scalar subquery and dense rank |
| monthly_sales | calendar month | CTE and left join |
| monthly_trends | calendar month | lag, lead, explicit running frame |

BI integration: aggregate country/product/month views are candidate sources, not a deployed dashboard. Customer and invoice level views stay local; do not publish identifiers or new data extracts. No cross-filter additivity for distinct counts. See phase 2 for provenance and input limits.

## Reproduce (Bash, Docker Compose v2)
```bash
export SQL_INPUT_DIR="$(mktemp -d)"
python advanced_sql/phase3/fixture.py "$SQL_INPUT_DIR/raw.csv"
python advanced_sql/phase2/stage.py "$SQL_INPUT_DIR/raw.csv" "$SQL_INPUT_DIR/staged.csv"
docker compose -p retail-sql-p3 -f advanced_sql/compose.yml up -d --wait
db() { docker compose -p retail-sql-p3 -f advanced_sql/compose.yml exec -T db psql -X -v ON_ERROR_STOP=1 -U retail -d retail "$@"; }
db -f /project/phase2/004_raw_clean.sql
db -f /project/phase3/005_analytics.sql
db -f /project/phase3/check.sql
for view in country_rank product_rank invoice_profile customer_invoice customer_summary monthly_trends; do
  db -c "COPY (SELECT * FROM analytics.$view) TO STDOUT CSV HEADER" > "$SQL_INPUT_DIR/$view.csv"
done
python -m advanced_sql.phase3.verify "$SQL_INPUT_DIR/raw.csv" "$SQL_INPUT_DIR"
docker compose -p retail-sql-p3 -f advanced_sql/compose.yml down
```
Use a fresh dedicated Compose project for each run; schema creation intentionally fails on repeat. Never delete an unrelated volume. CSVs local only.

## Learning (40 min)
Why: a fact-to-dimension join should preserve cardinality; CTEs document stages; dense rank does not invent an ordering among ties; zero-denominator percentage is undefined. Independent exercise: (1) write a CTE identifying invoice IDs with multiple customers or countries, then explain the purchase-key limitation; (2) calculate monthly share of observed accepted sales using a window total without copying monthly_trends; (3) compare ranks RANK/DENSE_RANK/ROW_NUMBER for equal revenue; (4) explain why summing country customer counts overstates unique customers. Submit SQL and actual fixture results.
Interview Q: Why use a calendar spine before LAG? A: Without a row for February, March would compare against January instead of the previous calendar month.
Interview Q: How do you validate JOIN cardinality? A: Verify dimension keys are unique and compare fact row count, distinct fact IDs and exact sums before and after the join.
Interview Q: When use DENSE_RANK? A: When equal values should share a rank and following distinct values should receive consecutive ranks.
Interview Q: What is a non-additive measure? A: Distinct customers cannot be summed across groups because the same customer can belong to several groups.
Learner status: not assessed. Synthetic fixture acceptance passed; [verified CI evidence](../ROADMAP.md#phase-3-evidence--adv-sql-phase-03). Full-data SQL, performance and Power BI execution remain pending.
