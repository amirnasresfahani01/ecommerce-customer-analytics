# Advanced SQL Analytics | PostgreSQL

[**Visual portfolio report — verified synthetic fixtures**](reports/README.md)

![Cohort retention preview](reports/figures/cohort-retention.svg)

Phase 1: relational foundation. Synthetic fixture CI passed on the implementation commit; see [acceptance evidence](ROADMAP.md#phase-1-evidence). Full-data integration now passed within the phase 8 scope; learner assessment remains pending.
This additive module preserves the Python/Spark/Hadoop/MongoDB project. See [audit and roadmap](ROADMAP.md), [data provenance](../docs/data-provenance.md), and [training](LEARNING.md).

## Data contract
Consume the existing Python pipeline's accepted_facts.csv (invoice, invoice_date, customer_id, country, revenue_mills). Phase 1 does not independently clean raw data. One fact is one accepted source line, NOT one invoice; repeated identical projected facts can come from different raw records and must not be deduplicated. Invoice identifiers alone are not assumed to determine customer, date or country. Product, quantity, unit price, timestamp and returns are unavailable in this projection; these require a later raw staging design. Revenue is positive accepted-sales value, not net sales/profit. Integer mills preserve exact source-currency arithmetic; SUM(bigint) returns numeric in PostgreSQL. The reference dataset is UK retail; canonical currency is GBP, subject to provenance confirmation for the checked-in conversion.

## Run locally (Docker Compose v2)
From repository root, using a fresh dedicated project/volume (not a production database):
```sh
docker compose -p retail-sql-p1 -f advanced_sql/compose.yml up -d --wait
docker compose -p retail-sql-p1 -f advanced_sql/compose.yml exec -T db psql -X -v ON_ERROR_STOP=1 -U retail -d retail -f /project/sql/001_schema.sql
docker compose -p retail-sql-p1 -f advanced_sql/compose.yml exec -T db psql -X -v ON_ERROR_STOP=1 -U retail -d retail -f /project/sql/002_load.sql
docker compose -p retail-sql-p1 -f advanced_sql/compose.yml exec -T db psql -X -v ON_ERROR_STOP=1 -U retail -d retail -f /project/tests/phase1.sql
docker compose -p retail-sql-p1 -f advanced_sql/compose.yml exec -T db psql -X -v ON_ERROR_STOP=1 -U retail -d retail -f /project/sql/003_examples.sql
```
Default input is a tiny synthetic fixture; test expectations only apply to that fixture. Schema creation and load intentionally fail on repeat rather than silently overwrite. To stop: `docker compose -p retail-sql-p1 -f advanced_sql/compose.yml down`. Only to reset this disposable database, use down -v (deletes its volume). No host database port is exposed. Local demo credential only, not for deployment. Image major version pinned (not immutable digest; record actual version for benchmarks).

After confirming data rights, generate accepted_facts.csv locally with the existing pipeline and set SQL_INPUT_DIR to the absolute output directory before starting a separate fresh Compose project. Do not commit generated customer-level data. Full-data SQL/Python parity is now demonstrated for the phase 8 defined comparisons; do not run phase-specific golden fixture assertions against full data.

## ERD
```mermaid
erDiagram
    CUSTOMER ||--o{ SALE_LINE : identifies
    COUNTRY ||--o{ SALE_LINE : occurs_in
    INVOICE ||--o{ SALE_LINE : references
    CUSTOMER {
        bigint customer_id PK
    }
    COUNTRY {
        text country_name PK
    }
    INVOICE {
        text invoice_no PK
    }
    SALE_LINE {
        bigint line_id PK
        bigint customer_id FK
        text country_name FK
        text invoice_no FK
        date invoice_date
        bigint revenue_mills
    }
```
Invoice date and customer/country are recorded at line grain until functional dependencies are profiled. A line ID is a load-local ordinal, not a durable source transaction ID.

## Phase 2
[Raw staging, data quality and independent Python parity](phase2/README.md) — synthetic CI passed; see [evidence](ROADMAP.md#phase-2-evidence--adv-sql-phase-02).

## Phase 3
[Advanced SQL and BI views](phase3/README.md) — synthetic CI passed; see [evidence](ROADMAP.md#phase-3-evidence--adv-sql-phase-03).

## Phase 4
[RFM customer segmentation](phase4/README.md) — three synthetic populations passed; see [evidence](ROADMAP.md#phase-4-evidence--adv-sql-phase-04).

## Phase 5
[Cohort retention analysis](phase5/README.md) — two synthetic populations passed; see [evidence](ROADMAP.md#phase-5-evidence--adv-sql-phase-05).

## Phase 6
[Revenue and customer value](phase6/README.md) — two synthetic populations passed; [evidence](ROADMAP.md#phase-6-evidence--adv-sql-phase-06).

## Phase 7
[SQL performance benchmark](phase7/README.md) — measured on synthetic data; [evidence](ROADMAP.md#phase-7-evidence--adv-sql-phase-07).

## Phase 8
[Final integration and provenance](phase8/README.md) — synthetic and official-source checks passed; [final release-candidate report](phase8/FINAL_REPORT.md) · [evidence](ROADMAP.md#phase-8-evidence--adv-sql-phase-08).
