# Phase 8 — Final integration and data provenance

The official UCI Online Retail record (Chen, D., 2015, DOI 10.24432/C5BW33, CC BY 4.0; https://archive.ics.uci.edu/dataset/352/online-retail) is the source for an independent full-data attempt. Download only from the publisher, convert the workbook locally with openpyxl 3.1.5, preserve order and fields, record file hashes and compare the old CSV using ordered semantic equivalence (Decimal for quantity, price, customer; parsed datetime; other text exact; empty distinct from nonempty). This does not establish historical acquisition or byte equivalence between workbook and CSV. No changes to the historical files. No raw or customer-level outputs uploaded; only aggregate evidence is printed. The full-data workflow fails if acquisition or parity fails; synthetic acceptance cannot substitute for full-data acceptance.

## Reproduce from a fresh clone
Python 3.12, Docker Compose v2, Linux/Bash or WSL. Run from repository root.
```bash
WORK="$(mktemp -d)"
python advanced_sql/phase5/fixture.py "$WORK/raw.csv" cross_year
bash advanced_sql/phase8/run.sh "$WORK" synthetic
python -m advanced_sql.phase8.check_evidence "$WORK" synthetic
```
For the official source use a new temporary directory:
```bash
WORK="$(mktemp -d)"
python -m pip install openpyxl==3.1.5 et-xmlfile==2.0.0
curl --fail --location --proto '=https' 'https://archive.ics.uci.edu/static/public/352/online%2Bretail.zip' -o "$WORK/uci.zip"
python -m advanced_sql.phase8.convert_uci "$WORK/uci.zip" "$WORK" data/raw/online_retail.csv
bash advanced_sql/phase8/run.sh "$WORK" uci
python -m advanced_sql.phase8.check_evidence "$WORK" uci
```
Inspect provenance.json and integration-summary.json; all other exports remain local and should be removed securely when no longer needed. The integration uses a fresh UUID-suffixed Compose project per run and removes only that project's volume; local exports remain in the supplied directory (CI removes its own temporary directory). Private output permissions are set by umask 077.

## Verification scope
One clean database executes phases 2–6 together, then compares ordered source decisions, accepted facts, quality counts, customer RFM, country totals, monthly finance, retention cells, historical customer values, global KPI, conditional scenarios and Pareto tiers with an independent Python reference. Phase 1 and benchmark remain separately tested. The additional dimension verifier compares every product rank, invoice profile, customer-invoice group, country rank and customer summary against Python from raw records. It emits aggregate-only evidence and top stock codes with at least ten buyers; this threshold is a conservative presentation choice, not a formal anonymity guarantee. The integration does not certify every possible CSV grammar. No Power BI deployment, predictive CLV, production performance or personal skill claim.

## Independent assessment (60 min)
Without copying project SQL, explain and implement one customer-month query, derive one retention cell, reconcile aggregate sales, explain a plan and index tradeoff, and reproduce one fixture. Submit code, output, explanation and limitations. Learner not assessed. Interview: Why compare row-level before aggregates? Aggregate equality can hide offsetting data errors. Why preserve data provenance? To make results reproducible and lawful and distinguish source conversions from original files. Why not report a synthetic benchmark as production performance? Workload, distribution, cache and infrastructure differ.

Both synthetic and official-source acceptance jobs [passed](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/50561411730). See [final report](FINAL_REPORT.md), [provenance evidence](evidence/provenance.json) and [full-data aggregate results](evidence/uci-results.json).

[RC1 dimension results](evidence/dimension-results.json) · [Release review](RELEASE_REVIEW.md) · [Successful integration CI](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/50562206854).

## Evidence drift guard
The committed JSON baselines are compared exactly with newly generated aggregate evidence (including source hashes). Any upstream archive change or changed metric must be investigated before a baseline is updated. This checks reproducibility, not a guarantee of upstream availability. Six unit checks cover matching evidence, source/aggregate/dimension drift and missing files.
