#!/usr/bin/env bash
# Requires fresh temp directory and isolated Compose project. Exports stay local.
set -euo pipefail
umask 077
export SQL_INPUT_DIR="$(realpath "$1")"
scope="$2"
case "$scope" in synthetic|uci) ;; *) echo "Invalid scope" >&2; exit 2;; esac
[[ -f "$SQL_INPUT_DIR/raw.csv" ]] || { echo "Missing raw.csv" >&2; exit 2; }
project="retail-sql-p8-$scope-$(python -c 'import uuid; print(uuid.uuid4().hex)')"
compose=(docker compose -p "$project" -f advanced_sql/compose.yml)
db() { "${compose[@]}" exec -T db psql -X -v ON_ERROR_STOP=1 -U retail -d retail "$@"; }
cleanup() { "${compose[@]}" down -v; }
python advanced_sql/phase2/stage.py "$SQL_INPUT_DIR/raw.csv" "$SQL_INPUT_DIR/staged.csv"
trap cleanup EXIT
"${compose[@]}" up -d --wait
db -c 'SELECT version();'
for script in phase2/004_raw_clean.sql phase3/005_analytics.sql phase4/006_rfm.sql phase5/007_cohort.sql phase6/008_value.sql; do
  # Do not log potential row-level SQL error details for source data.
  if ! db -f "/project/$script" > "$SQL_INPUT_DIR/sql-load.log" 2>&1; then
    echo "SQL load failed at $script; inspect local log privately" >&2; exit 1
  fi
done
export_query() { db -c "COPY ($2) TO STDOUT CSV HEADER" > "$SQL_INPUT_DIR/$1.csv" 2>> "$SQL_INPUT_DIR/sql-export.log"; }
export_query decisions "SELECT source_row,reason FROM retail_v2.decision ORDER BY source_row"
export_query facts "SELECT invoice_no AS invoice,invoice_ts::date AS invoice_date,customer_id,country_name AS country,revenue_mills FROM retail_v2.sale_line ORDER BY source_row"
export_query quality "SELECT * FROM retail_v2.quality_report"
export_query rfm "SELECT customer_id,recency_days,frequency,(monetary_mills/1000)::numeric(24,3) AS monetary,r_score,f_score,m_score,segment FROM analytics.customer_rfm"
export_query country "SELECT country_name AS country,(revenue_mills/1000)::numeric(24,3) AS revenue FROM analytics.country_rank"
export_query monthly "SELECT * FROM analytics.monthly_finance_kpi ORDER BY month_start"
export_query cohort "SELECT * FROM analytics.cohort_retention"
export_query finance "SELECT * FROM analytics.finance_kpi"
export_query history "SELECT * FROM analytics.historical_customer_value"
export_query scenario "SELECT * FROM analytics.customer_value_scenario"
export_query scenario_summary "SELECT * FROM analytics.value_scenario_summary"
export_query pareto "SELECT * FROM analytics.customer_value_pareto ORDER BY tier_customer_sales_mills DESC"
python -m advanced_sql.phase8.verify "$SQL_INPUT_DIR/raw.csv" "$SQL_INPUT_DIR" "$scope"

export_query product_rank "SELECT * FROM analytics.product_rank ORDER BY stock_code"
export_query invoice_profile "SELECT * FROM analytics.invoice_profile ORDER BY invoice_no"
export_query customer_invoice "SELECT * FROM analytics.customer_invoice ORDER BY customer_id, invoice_no"
export_query country_rank "SELECT * FROM analytics.country_rank ORDER BY country_name"
export_query customer_summary "SELECT * FROM analytics.customer_summary ORDER BY customer_id"
python -m advanced_sql.phase8.verify_dimensions "$SQL_INPUT_DIR/raw.csv" "$SQL_INPUT_DIR" "$scope"
