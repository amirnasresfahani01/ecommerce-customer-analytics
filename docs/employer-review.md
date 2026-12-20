# Employer review guide

## Two-minute overview
This portfolio combines historical big-data demonstrations with a newer, reproducible PostgreSQL analytics module. The official Online Retail source contains 541,909 rows; 392,692 accepted lines cover 4,338 customers and 37 countries, with GBP 8,887,208.894 accepted sales (not net revenue or profit). Independent SQL/Python checks match the defined full-data projections, metrics and dimension outputs. The historical Spark check is a separate aggregation test. Performance figures come from a synthetic benchmark, not production.

| Review topic | Where to look |
| --- | --- |
| Architecture and data model | [SQL README / ERD](../advanced_sql/README.md) |
| Measured results | [Visual reports](../advanced_sql/reports/README.md) |
| Data engineering | [Raw SQL decisions](../advanced_sql/phase2/004_raw_clean.sql) |
| BI / advanced queries | [Analytics views](../advanced_sql/phase3/005_analytics.sql), [RFM](../advanced_sql/phase4/006_rfm.sql), [Cohort](../advanced_sql/phase5/007_cohort.sql) |
| Financial analysis | [Financial views](../advanced_sql/phase6/008_value.sql) |
| Query optimization | [Benchmark methodology and evidence](../advanced_sql/phase7/README.md) |
| Reproducibility | [Full-source integration](../advanced_sql/phase8/README.md) |
| Historical work | [Evidence gallery](portfolio-evidence.md) |
| Attribution and limitations | [Data provenance](data-provenance.md), [Publication review](publication-review.md) |

## Five-minute technical walkthrough
Start with line-grain data validation and dimensional joins; explain exact integer-mill money, provisional purchase keys and deduplication. Then demonstrate RFM tie handling, cohort zero versus NULL, and the difference between historical value and a conditional scenario. Finish by comparing EXPLAIN plans and index storage, including the broad-scan query that did not improve. Reproduce the synthetic integration using the commands in the phase 8 README. The development is AI-assisted; independent learner assessment is pending.

**Current publication status:** SQL release candidate on the development branch, [draft PR #12](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/pull/12), not merged to main. No Power BI deployment or predictive CLV claim.
