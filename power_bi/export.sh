#!/usr/bin/env bash
# Local-only exports. Run from repository root with a fresh destination.
set -euo pipefail
umask 077
[[ $# == 3 ]] || { echo "Usage: bash power_bi/export.sh RAW_CSV NEW_OUTPUT_DIR synthetic|uci"; exit 2; }
raw="$(realpath "$1")"
scope="$3"
case "$scope" in synthetic|uci) ;; *) exit 2;; esac
[[ -f "$raw" ]]
mkdir -- "$2"
out="$(realpath "$2")"
work="$(mktemp -d)"
export SQL_INPUT_DIR="$work"
project="retail-bi-$(python -c 'import uuid; print(uuid.uuid4().hex)')"
compose=(docker compose -p "$project" -f advanced_sql/compose.yml)
cleanup() { "${compose[@]}" down -v >/dev/null 2>&1 || echo "Cleanup failed: $project" >&2; rm -rf -- "$work"; }
trap cleanup EXIT
db() { "${compose[@]}" exec -T db psql -X -v ON_ERROR_STOP=1 -U retail -d retail "$@"; }
python advanced_sql/phase2/stage.py "$raw" "$work/staged.csv" > "$out/staging.log" 2>&1
"${compose[@]}" up -d --wait
for script in phase2/004_raw_clean.sql phase3/005_analytics.sql phase4/006_rfm.sql phase5/007_cohort.sql phase6/008_value.sql; do
  db -f "/project/$script" >> "$out/load.log" 2>&1 || { echo "Load failed; inspect local log privately" >&2; exit 1; }
done
copy() { db -c "COPY ($2) TO STDOUT CSV HEADER" > "$out/$1.csv" 2>> "$out/export.log"; }
# Hex-encoded UTF-8 keys preserve case-sensitive identity in Power BI's case-insensitive model.
copy FactSales "SELECT source_row, customer_id::text AS customer_key, encode(convert_to(stock_code,'UTF8'),'hex') AS product_key, encode(convert_to(country_name,'UTF8'),'hex') AS country_key, customer_id::text || ':' || encode(convert_to(invoice_no,'UTF8'),'hex') AS purchase_key, sale_date, quantity_units, revenue_mills FROM analytics.sale_detail ORDER BY source_row"
copy DimCustomer "SELECT customer_id::text AS customer_key, snapshot_date, recency_days, frequency, monetary_mills, r_score, f_score, m_score, segment FROM analytics.customer_rfm ORDER BY customer_id"
copy DimProduct "SELECT encode(convert_to(stock_code,'UTF8'),'hex') AS product_key, stock_code, coalesce(min(nullif(btrim(product_description),'') COLLATE \"C\"),'(No description)') AS description FROM analytics.sale_detail GROUP BY stock_code ORDER BY product_key"
copy DimCountry "SELECT encode(convert_to(country_name,'UTF8'),'hex') AS country_key, country_name FROM retail_v2.country ORDER BY country_key"
copy CohortRetention "SELECT * FROM analytics.cohort_retention ORDER BY cohort_month,month_age"
copy FinanceReference "SELECT * FROM analytics.finance_kpi"
copy MonthlyReference "SELECT * FROM analytics.monthly_finance_kpi ORDER BY month_start"
copy QualityReference "SELECT * FROM retail_v2.quality_report"
python power_bi/validate.py "$out" "$scope"
# Marker written only after reconciliation succeeds.
printf '%s\n' "$scope" > "$out/READY"
echo "Export reconciled; keep all CSVs and logs local."
