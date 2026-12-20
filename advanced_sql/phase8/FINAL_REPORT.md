# Final verification & portfolio release candidate

**Status: technical acceptance passed for the documented scope; independent learner assessment pending.** Development branch only; no merge to main.

## Employer-facing evidence

| Deliverable | Result |
| --- | --- |
| Relational database and raw validation | PostgreSQL, exact integer mills and row lineage; phase 1–2 CI |
| Advanced analysis | JOIN, CTE, windows, views, RFM, cohort, financial KPIs and scenario analysis |
| Source verification | Official UCI workbook; 541,909 ordered normalized rows equal historical CSV |
| Cross-engine correctness | All defined full-data comparisons passed against Python |
| Performance | 240,000-row synthetic benchmark; 42 samples, original plans and storage tradeoff |
| Reproducibility | Clean Compose integration, separate fixtures, automated workflows |
| Presentation | Original notebooks, reports and screenshots retained; versioned aggregate graphics |

![Full-source sales](../reports/figures/uci-monthly-sales.svg)

[Full visual report](../reports/README.md) · [Final CI](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/50561411730) · [Provenance](../../docs/data-provenance.md)

## Metric contract and interpretation

| Metric | Definition / caveat |
| --- | --- |
| Accepted sales | Sum of positive accepted sale lines in exact integer mills; excludes unidentified customers, non-sales and duplicates; not net revenue or profit |
| Purchase key / AOV proxy | Distinct customer + invoice; observed order identity not verified; monthly active key counts non-additive |
| Repeat customer rate | Customers with >1 distinct accepted invoice / observed customers; not a time-to-repeat or retention measure |
| RFM | Day after last accepted sale, distinct invoices, monetary sum, tie-aware relative midrank; not churn prediction |
| Retention | Active customers / initial first-observed cohort size per calendar month; future NULL, in-span no accepted activity zero, boundary months potentially partial |
| Historical value | Accepted sales to date, observed acquisition left-censored |
| Forward scenarios | Historical monthly run rate × 12 × 0.5/1/1.5; conditional gross sales, no predictive economic CLV |
| Pareto | Equal-value tiers kept intact; top-20% threshold may include >20% of customers |
| Performance | Warm-cache server execution median from one synthetic runner; no production guarantee |

## Acceptance boundaries

Official-source comparison is of the documented projections and metrics, not all conceivable inputs. RC1 independently checks all product ranks, invoice profiles, customer-invoice groups, country ranks and customer summaries on the full source. Python and Spark agreement in the pre-existing pipeline used accepted facts, not independent cleaning. Existing historic screenshots and customer-level files remain as historical material; review before redistribution, no new row-level outputs. Power BI is not deployed. Data licence does not replace privacy review. Local-only Compose credentials; the final integration uses a fresh UUID-suffixed disposable project. Docker image major tag is not immutable; verified benchmark records actual image identity. No personal skill certification. The project is suitable for technical review as AI-assisted development; the candidate should demonstrate personal implementation and understanding before claiming skills on CV.

## Interview / independent assessment

Reproduce the synthetic pipeline from a clean clone, write an independent customer-month and retention query, reconcile sales, inspect one EXPLAIN plan, explain cost/benefit and demonstrate the provenance check. Record the code, output, reasoning and limitations. Do not claim completion until assessed.

[Release candidate review](RELEASE_REVIEW.md) · [Full-source dimension results](evidence/dimension-results.json).
