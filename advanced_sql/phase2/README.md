# Phase 2 — Raw staging and data quality
This additive schema is independent of phase 1; the Python pipeline and historical outputs remain unchanged. The CSV adapter only parses transport, records SHA-256 and logical record order (blank records skipped), and marks malformed widths. PostgreSQL decides business validity, exact raw-row duplicates, product details and financial value. Raw row JSON preserves all parsed fields, not original byte formatting; the digest identifies the original byte stream. One input per schema; an existing schema or failure is not overwritten. Read input only with permission; do not commit generated files.

## Contract and limitations
Canonical input: UTF-8 (optional BOM), required headers exactly once, conventional integer/decimal ASCII syntax (decimal exponent supported), max 100 characters for numeric fields, ISO calendar date or local timestamp with T/space separator, hours/minutes and optional seconds and up to six fractional digits. No timezone. ASCII whitespace trimmed for validation; exact raw fields retained for deduplication. PostgreSQL numeric bounds and Python Decimal/fromisoformat grammars differ on exotic formats (Unicode digits/whitespace, alternate date syntax, extreme exponents and numeric contexts). Full semantic parity is NOT claimed; out-of-contract fields are invalid, and fixture parity is checked per row. CSV syntax errors fail the adapter rather than silently dropping data. Data is positive accepted sales, not net revenue; missing customer exclusion biases totals. Descriptions stay at line grain because stock codes may have multiple descriptions. Source record order and digest are lineage, not permanent business keys. Schema constraints protect load-time invariants; not designed for arbitrary direct updates.

## Reproduce
From repository root (Bash, Docker Compose v2):
```bash
export SQL_INPUT_DIR="$(mktemp -d)"
python advanced_sql/phase2/fixture.py "$SQL_INPUT_DIR/raw.csv"
python advanced_sql/phase2/stage.py "$SQL_INPUT_DIR/raw.csv" "$SQL_INPUT_DIR/staged.csv"
docker compose -p retail-sql-p2 -f advanced_sql/compose.yml up -d --wait
db() { docker compose -p retail-sql-p2 -f advanced_sql/compose.yml exec -T db psql -X -v ON_ERROR_STOP=1 -U retail -d retail "$@"; }
db -f /project/phase2/004_raw_clean.sql
db -f /project/phase2/check.sql
db -c "COPY (SELECT source_row,reason FROM retail_v2.decision ORDER BY source_row) TO STDOUT CSV HEADER" > "$SQL_INPUT_DIR/decisions.csv"
db -c "COPY (SELECT invoice_no AS invoice, invoice_ts::date AS invoice_date, customer_id, country_name AS country, revenue_mills FROM retail_v2.sale_line ORDER BY source_row) TO STDOUT CSV HEADER" > "$SQL_INPUT_DIR/facts.csv"
db -c "COPY (SELECT * FROM retail_v2.quality_report) TO STDOUT CSV HEADER" > "$SQL_INPUT_DIR/quality.csv"
python -m advanced_sql.phase2.verify "$SQL_INPUT_DIR/raw.csv" "$SQL_INPUT_DIR/decisions.csv" "$SQL_INPUT_DIR/facts.csv" "$SQL_INPUT_DIR/quality.csv"
docker compose -p retail-sql-p2 -f advanced_sql/compose.yml down
```
For a new disposable run use a new Compose project/volume; down -v deletes that project's data. No ports exposed.

## Learning (35–45 min)
Why: stage text before casting; validation separates bad input from valid types; ROW_NUMBER partitions by exact original fields, not the reduced projection. Store price as exact numeric and revenue as integer mills. A transaction makes failed imports atomic.
Independent exercise: write a query returning each rejection reason, its count and percentage of all input rows; then reconcile totals, and find stock codes with multiple distinct descriptions using GROUP BY/HAVING. Do not copy the quality view. Submit SQL and actual output. Explain why customer-less records can bias business revenue.
Interview: How do you handle dirty CSV data? Answer: stage immutable raw records, retain lineage, validate before type conversion, assign mutually exclusive outcomes, preserve rejects, deduplicate using the documented source grain, reconcile totals and compare with an independent implementation.
Interview: Why use ROW_NUMBER rather than DISTINCT on the cleaned projection? Answer: ROW_NUMBER keeps a deterministic first raw occurrence and a reason for every duplicate; different raw records may share cleaned values.
Learner status: not assessed.
Acceptance: CI must pass fixture row-level decisions, exact projected facts, reason counts, exact financial total, product preservation, and repeat-load rejection. Full-data SQL parity and benchmark pending. See phase 1 roadmap.

## Verified fixture
[Successful CI and recorded evidence](../ROADMAP.md#phase-2-evidence--adv-sql-phase-02). Verified fixture only; no full-data or learner skill claim.
