# Phase 5 — Cohort analysis and customer retention
Five additive views. Cohort is first observed accepted purchase month, not verified acquisition date. A customer is active once per month if at least one accepted sale line exists, independent of invoice identity, repeat lines or country changes. Retention is monthly active cohort customers / initial cohort size; reactivated customers count, so rates can rise. Not continuous survival or churn. All money is exact integer mills of source currency, positive accepted sales only.

## Coverage and BI contract
Fixed horizon M0 through M12 inclusive (13 cells per cohort); later ages intentionally outside this reporting horizon. No invented cohorts for months without first purchases. A cell beyond the last observed accepted-sale month is censored: counts, money and retention are NULL, never zero. In-span months without accepted activity are zero, not evidence of no business activity. First and last observed months are conservatively flagged boundary_month (even if dates coincide with calendar endpoints); they may be partial. Interior within_span does not establish complete source coverage. Rejected future/earlier rows do not shift these bounds. First observed acquisition can be left-censored. All rates rounded to 6 decimals, not additive. Do not average cohort percentages without a defined weighting and maturity/coverage policy. In Power BI use cohort_month rows, month_age columns, retention_pct values (one row per cell; do not sum across cohorts), preserve BLANK for censored periods, display coverage_status. Customer-level views local only; aggregate publication requires privacy review and small-cell controls. No Power BI execution claimed.

| View | Grain |
|---|---|
| cohort_bounds | one row |
| customer_month_activity | customer + activity month |
| customer_cohort | customer |
| cohort_size | cohort month |
| cohort_retention | cohort month + age M0..M12 |

## Reproduce (Bash, Docker Compose v2)
```bash
export SQL_INPUT_DIR="$(mktemp -d)"
for case in cross_year single; do
  mkdir -p "$SQL_INPUT_DIR/$case"
  python advanced_sql/phase5/fixture.py "$SQL_INPUT_DIR/$case/raw.csv" "$case"
  python advanced_sql/phase2/stage.py "$SQL_INPUT_DIR/$case/raw.csv" "$SQL_INPUT_DIR/$case/staged.csv"
done
docker compose -p retail-sql-p5 -f advanced_sql/compose.yml up -d --wait
psql_db() { docker compose -p retail-sql-p5 -f advanced_sql/compose.yml exec -T db psql -X -v ON_ERROR_STOP=1 -U retail "$@"; }
for case in cross_year single; do
  cp "$SQL_INPUT_DIR/$case/staged.csv" "$SQL_INPUT_DIR/staged.csv"
  psql_db -d retail -c "CREATE DATABASE cohort_$case"
  db() { psql_db -d "cohort_$case" "$@"; }
  db -f /project/phase2/004_raw_clean.sql
  db -f /project/phase3/005_analytics.sql
  db -f /project/phase4/006_rfm.sql
  db -f /project/phase5/007_cohort.sql
  db -f /project/phase5/check.sql
  for view in cohort_retention customer_month_activity customer_cohort; do
    db -c "COPY (SELECT * FROM analytics.$view) TO STDOUT CSV HEADER" > "$SQL_INPUT_DIR/$case/$view.csv"
  done
  python -m advanced_sql.phase5.verify "$SQL_INPUT_DIR/$case/raw.csv" "$SQL_INPUT_DIR/$case" "$case"
done
docker compose -p retail-sql-p5 -f advanced_sql/compose.yml down
```
Fresh dedicated project per run; only disposable CI volume is deleted. Generated CSVs local only. Independent Python reference uses original raw pipeline and sets/dictionaries, not SQL-produced facts. Tests include year boundary, empty month, reactivation, multi-line invoice, same invoice across customers/months, rejected dates beyond bounds, partial edge months and one-month dataset.

## Learning (40 min)
Exercise: derive first purchase month and distinct active customers per cohort month without copying SQL. Build a three-month example with reactivation, explain why rates can increase, then demonstrate the difference between zero and NULL in a matrix. Explain why averaging retention rates across different cohort sizes is misleading. Submit SQL and actual fixture results. Learner not assessed.
Interview: What is a cohort? A group sharing an observed starting event or period. Why use distinct customer-month activity? Multiple purchases in a month must count as one active customer. What is right censoring? Later periods cannot be evaluated with available data and must not be encoded as zero. Can cohort retention increase? Yes, monthly activity allows customers to return after inactivity; survival is a different metric.
Synthetic acceptance [passed in CI](../ROADMAP.md#phase-5-evidence--adv-sql-phase-05); original data and performance remain unverified.
