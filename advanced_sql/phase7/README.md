# Phase 7 — PostgreSQL performance benchmark

## Method
A deterministic 240,000-row synthetic fact projection in isolated schema bench, matching the relevant sale-line types. It is not the original retail dataset, full relational schema, or end-to-end ETL benchmark. No phase 2–6 tables are altered. Initially only the primary key exists; after measurements create two covering B-tree candidates (customer_id, invoice_ts) INCLUDE (revenue_mills), and (invoice_ts) INCLUDE (revenue_mills). VACUUM ANALYZE before baseline; ANALYZE after index creation. Same data and query text, default planner (no forced scans), two warmups and seven measured EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON, TIMING OFF) executions per query per condition. Report median server execution and planning time, root shared buffer accesses/reads/hits, index storage, index setup wall time (includes client and ANALYZE), actual plan node types and raw samples. Result rows are separately checked against a Python reference and SHA-256 compared between conditions.

Queries: selective customer/date lookup; seven-day date range; full country aggregation as a broad-scan control. Warm-cache, sequential before/after, single hosted runner; not cold-cache, concurrency, production SLA, or statistically controlled causal estimate. Planner settings, PostgreSQL version, image identity, host CPU/memory and kernel recorded. Report any slowdown; no speedup threshold required. Index write overhead is not measured; storage and build cost are measured. Data distribution is artificial and not representative of actual retail. Indexes are candidates only; not applied to retail_v2.

## Run locally
From repository root, Docker Compose v2 and Python 3.11+:
```bash
docker compose -p retail-sql-p7 -f advanced_sql/compose.yml up -d --wait
docker compose -p retail-sql-p7 -f advanced_sql/compose.yml exec -T db psql -X -v ON_ERROR_STOP=1 -U retail -d retail -f /project/phase7/009_benchmark_setup.sql
python advanced_sql/phase7/benchmark.py /tmp/retail-sql-benchmark-new
docker compose -p retail-sql-p7 -f advanced_sql/compose.yml down
```
Fresh disposable project/volume and output directory required. CI deletes only its dedicated volume. Full JSON plans and samples saved as CI artifact (30-day retention) and representative plans in logs; curated evidence will be versioned separately. No customer data used.

## Learning (45 min)
Compare sequential and index-only scans, actual vs estimated row counts, shared hits/reads, and the difference between planning and execution time. Explain why a broad aggregation may not benefit from a selective index. Run an alternate customer ID and date window and compare plans; record the exact environment and samples. Explain write amplification and index size tradeoffs. Learner not assessed.
Interview: When is an index useful? Selective access patterns where it avoids scanning much of the table; optimizer chooses based on estimated cost. What does EXPLAIN ANALYZE do? Executes the statement and reports actual runtime and row counts; use care with mutations. Why median? Reduces influence of isolated timing spikes; still report all samples and environment. What is a covering index? Includes required output columns so an index-only scan may be possible, subject to visibility map and optimizer.
Synthetic acceptance [passed in CI](../ROADMAP.md#phase-7-evidence--adv-sql-phase-07). [Measured summary](evidence/benchmark.json), [representative plans](evidence/representative-plans.json), [visual report](../reports/README.md#phase-7--measured-sql-performance). No real-data performance claim.
