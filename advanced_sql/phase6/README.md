# Phase 6 — Revenue and customer value
Seven additive views. All money in source-currency mills; accepted positive sales only (not net revenue/profit). A purchase proxy is the pair (customer_id, invoice_no). Profile shared identifiers, dates, countries and cross-month keys before treating it as an order. Global AOV proxy = total accepted sales / distinct purchase keys. Monthly value per active key is not global order AOV: a key can appear in multiple months, and revenue is assigned to line month. Monthly zero denominators return NULL. Repeat rate is the share of observed customers with >1 distinct invoice; not a time-to-repeat or retention measure.

Historical customer value = observed accepted sales. Exposure = calendar months from first observed accepted month through last accepted month of the dataset, inclusive, including inactive months. Boundary months may be partial, coverage and first acquisition unknown. The forward scenario uses exact historical revenue / exposure months * 12 * multiplier (0.5, 1, 1.5); per-customer rounding to 6 decimal mills, then summation. Constant activity/run rate conditional on chosen multiplier, no new customers, no costs, margin, discount, churn probabilities or validation; not predictive or profit-based CLV. Do not use for decisions without model validation. Pareto tiers group equal customer values; include the entire tier crossing 20% of customers, so selected share can exceed 20%. No arbitrary splitting of ties. All rates/ratios rounded to 6 decimal places, not additive. Customer-level views stay local.

| View | Grain |
|---|---|
| purchase_key_profile | overall |
| finance_kpi | overall |
| monthly_finance_kpi | month |
| historical_customer_value | customer |
| customer_value_scenario | customer + scenario |
| value_scenario_summary | scenario |
| customer_value_pareto | tied monetary tier |

## Reproduce
Use fresh Docker Compose project retail-sql-p6; see the [workflow](../../.github/workflows/advanced-sql-phase6.yml) for exact shell commands. Reuses phase 3 mixed and phase 4 single synthetic fixtures; staging and phases 2–5 installed first. Run check.sql, export the seven views locally as CSV, and run `python -m advanced_sql.phase6.verify RAW OUTPUT CASE` with case mixed or single. The verifier derives results independently from original raw Python pipeline facts; unit quantities are specific to these fixtures. No new customer-level outputs are committed.

## Learning (40 min)
Calculate global AOV proxy and monthly active-key value for an invoice spanning two months. Build customer exposure and compare active-month vs elapsed-month denominators. Calculate top-20% revenue share including ties, then explain why gross-sales scenarios cannot be called predictive CLV. Submit SQL and actual outputs. Learner not assessed.
Interview: Why is monthly AOV not additive? Cross-month keys and distinct denominators differ; ratios require recomputation. What is historical vs predictive customer value? Observed sales are measured; forward values require assumptions and validation, and true economic CLV needs future net cash flows and discounting. How do you handle ties in Pareto analysis? Group equal values, report cumulative share and include the threshold-crossing tier explicitly.
Synthetic acceptance [passed in CI](../ROADMAP.md#phase-6-evidence--adv-sql-phase-06). Original data and performance remain unverified. [Visual report](../reports/README.md#phase-6--finance-pareto-and-conditional-customer-value).
