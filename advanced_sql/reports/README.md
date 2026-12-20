# Advanced SQL Analytics — visual portfolio report

> **Phases 1–7: synthetic test data only. Phase 8: verified official-source data.** Phases 1–7 visualize verified fixture outputs, not the historical Online Retail dataset or actual business performance. Phase 8 reports official-source aggregate results separately. Each phase has its own fixture; totals are not comparable or additive across phases. No customer-level data is included.

## Executive overview

PostgreSQL 16.16 implements a reproducible line-grain pipeline, independent raw validation, BI views, tie-aware RFM, cohort retention and financial analytics. Python reference checks and SQL assertions passed for the six fixture acceptance gates and the synthetic performance benchmark. The original Python/Spark module and historical reports remain separate.

![SQL pipeline architecture](figures/architecture.svg)

## Phase 1 — relational foundation

Five synthetic accepted facts, two customers, two countries, 1.602 source-currency units. Foreign keys, positive-value checks and repeat-load rejection passed. [CI evidence](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/50474866776).

## Phase 2 — data quality

![Data quality reason counts](figures/data-quality.svg)

30 input rows, 10 accepted, 14 invalid, 4 non-sale, 1 duplicate, 1 missing customer; accepted sales 14.868. Row-level decisions and accepted facts matched Python. [CI evidence](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/50549966987).

## Phase 3 — BI views and monthly sales

![Monthly and cumulative accepted sales](figures/monthly-sales.svg)

| Month | Accepted sales | Cumulative | MoM |
|---|---:|---:|---:|
| Jan 2024 | 10.000 | 10.000 | N/A |
| Feb 2024 | 0.000 | 10.000 | −100% |
| Mar 2024 | 5.000 | 15.000 | undefined (zero denominator) |
| Apr 2024 | 4.000 | 19.000 | −20% |

Eight views; six exported view results (30 rows) checked against Python. [CI evidence](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/50550384573).

## Phase 4 — RFM customer segmentation

![RFM segments](figures/rfm-segments.svg)

Mixed fixture: 10 customers, 28 accepted lines, 163.000 accepted-sales units. Tied and singleton populations tested separately. 14 customer rows and 15 segment summary rows compared across three independent populations. [CI evidence](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/50557174114). RFM labels are descriptive rules, not calibrated churn probabilities.

## Phase 5 — cohort retention

![Retention matrix](figures/cohort-retention.svg)

Cross-year fixture: 52 cells, including 40 censored cells. The one-month fixture adds 13 cells, for 65 compared in total. Reactivation causes monthly retention to increase after inactivity. First observed purchase is not verified acquisition; boundary months may be partial. [CI evidence](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/50557521719).

## Phase 6 — finance, Pareto and conditional customer value

![Finance KPI and value scenarios](figures/finance-kpi.svg)

![Customer value concentration](figures/customer-pareto.svg)

| Mixed fixture metric | Result |
| --- | ---: |
| Accepted-sales units | 19.000 |
| Customers | 4 |
| Purchase keys | 7 |
| AOV proxy (units) | 2.714286 |
| Sales per customer (units) | 4.750 |
| Repeat customers | 75% |
| Top-20%-with-ties customer share | 25% |
| Corresponding sales share | 36.842105% |

Conditional 12-month gross-sales scenarios: low 52.500, base 105.000, high 157.500 units. These are illustrative assumptions, not a forecast or profit-based CLV. Cross-month keys, zero denominators and tie handling were tested. Two fixture populations and 38 view rows independently matched Python. [CI evidence](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/50559812903) · [Metric contract](../phase6/README.md).

## Phase 7 — measured SQL performance

![Before and after query timing](figures/performance-timing.svg)

![Shared buffers and index storage](figures/performance-buffers.svg)

| Query | Baseline median ms | Indexed median ms | Before / after |
| --- | ---: | ---: | ---: |
| Customer lookup | 8.138 | 0.068 | 119.7x |
| Seven-day range | 8.085 | 0.208 | 38.9x |
| Country aggregation | 17.200 | 17.309 | 0.994x |

240,000 synthetic fact rows; 7 measurements per query per condition (42 total). All results equal an independent Python reference and preserve the before/after hashes. Broad aggregation did not benefit; the slight observed slowdown is not a robust regression estimate. Index storage increased from 5.16 to 21.70 MiB. [Method](../phase7/README.md) · [Measured JSON](../phase7/evidence/benchmark.json) · [Representative execution plans](../phase7/evidence/representative-plans.json) · [CI](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/50560230833). Single warm-cache runner; no claim about full retail data or production performance.

## Phase 8 — verified official UCI source

**Full-data SQL/Python integration passed.** Independent official workbook conversion; 541,909 ordered source records matched the historical CSV under documented normalization. Source: Chen, D. (2015). *Online Retail* [Dataset], UCI Machine Learning Repository, DOI [10.24432/C5BW33](https://doi.org/10.24432/C5BW33), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Figures are derived aggregate modifications of the licensed data. These are separate from synthetic phases 1–7.

![Full-source monthly sales and KPIs](figures/uci-monthly-sales.svg)

![Full-source data quality](figures/uci-data-quality.svg)

![Full-source RFM](figures/uci-rfm-segments.svg)

| Verified metric | Result |
| --- | ---: |
| Input rows | 541,909 |
| Accepted sale lines | 392,692 |
| Customers | 4,338 |
| Countries | 37 |
| Accepted sales (GBP) | 8,887,208.894 |
| Provisional purchase keys | 18,532 |
| AOV proxy (GBP) | 479.560160 |
| Repeat customers | 2,845 (65.58%) |
| Cohort cells verified | 169 |

[Full-data aggregate evidence](../phase8/evidence/uci-results.json) · [Provenance and hashes](../phase8/evidence/provenance.json) · [Final CI](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/50561411730) · [Acceptance and metric contract](../phase8/FINAL_REPORT.md). No row-level outputs newly published; no production performance, validated CLV or Power BI deployment claim.


## Release-candidate verification — product and invoice views

![Official-source stock-code revenue ranking](figures/uci-top-stock-codes.svg)

Independent Python comparison passed for all 45,104 additional view rows: 3,665 stock-code ranks, 18,532 invoice profiles, 18,532 customer-invoice groups, 37 country ranks, 4,338 customer summaries. Total units: 5,152,002; accepted sales unchanged at GBP 8,887,208.894. Within accepted data, no invoice IDs span distinct customers, dates or countries and no customer-invoice key spans calendar months. This is observed data behavior, not a verified universal order definition. Stock codes may represent service charges or postage, not only merchandise. The top-ten chart excludes codes with fewer than ten observed buyers; this is a conservative presentation rule, not formal anonymity certification. [Aggregate evidence](../phase8/evidence/dimension-results.json) · [CI](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/50562206854).

## Reproducibility and interpretation

- [Roadmap and exact verified revisions](../ROADMAP.md)
- [Aggregate source values](fixture-results.json) — manually transcribed from the cited successful CI logs and existing verified roadmap; not an automated export.
- Regenerate SVGs locally from the committed aggregate values: `node advanced_sql/reports/render.mjs` (Node.js, no dependencies). This only redraws the recorded values; to independently verify measurements, follow each phase README and run its fixture checks.
- No new source or customer-level records published. Production performance benchmarks, actual Power BI deployment and independent learner assessment remain pending. Monetary values are positive accepted sales, not net revenue or profit.
