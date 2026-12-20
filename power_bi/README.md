# Power BI | SQL-backed semantic model — development gate 01

**Status: source implementation; Desktop acceptance pending.** Based on SQL release [sql-v1.0.0](../advanced_sql/README.md), commit `75ad6529afa937b796be561f71269cb5dfd07730`. Existing SQL, Python, notebooks, figures and reports are unchanged. Earlier local Python-based BI prototypes are superseded for the current model, not deleted. No PBIX, deployed dashboard or Desktop screenshot is claimed.

## Reproduce locally (free tools)
Use WSL/Linux with Python 3.12 and Docker Compose v2; from repository root. Start with a synthetic fixture:
```bash
WORK="$(mktemp -d)"
python advanced_sql/phase5/fixture.py "$WORK/raw.csv" cross_year
bash power_bi/export.sh "$WORK/raw.csv" "$WORK/bi" synthetic
```
For the checked-in conversion (official-source equivalence was established within SQL phase 8):
```bash
WORK="$(mktemp -d)"
bash power_bi/export.sh data/raw/online_retail.csv "$WORK/bi" uci
```
For independent publisher acquisition, follow [SQL phase 8](../advanced_sql/phase8/README.md) conversion steps and supply its raw.csv. The exporter reuses SQL phases 2–6 in a fresh Compose project, never a production DB. Scope 'uci' checks selected pinned aggregate baselines; it is not an independent provenance certification. Keep output local; no customer-level files, logs, PBIX or credentials in Git. A failed export lacks READY; choose a fresh destination rather than overwrite. Inspect errors privately. Transfer CSVs and READY to a private Windows folder if needed.

## Power BI Desktop — manual acceptance
1. Install free Desktop on Windows. Create a blank report; disable Auto date/time under current file data load options.
2. Transform data > Manage parameters > New parameter: Text, name pExportFolder, value absolute Windows path of the validated export.
3. Create a blank query ReadCsv, open Advanced Editor and paste its M code. Disable load for the helper. Create one blank query for each other .m file, with matching file stem, paste its code. Close & Apply.
4. Model view: create the four active one-to-many relationships below, single-direction from dimension to fact. Disable or remove unintended automatic relationships. Mark DimDate as date table using Date. Hide internal keys and raw mills. CohortRetention and QualityReference remain disconnected; do not imply slicers affect them.
5. Create each measure separately via New measure. Use GBP currency formatting for the UCI scope, percentage for rates, whole numbers for counts. Fixed full-history RFM attributes do not recompute under date filters; label them as retrospective. Purchase Keys is a provisional customer/invoice proxy; counts across slices are not additive.
6. In DAX Query View paste check_totals.dax; compare against FinanceReference.csv (mills / 1000 and percent / 100). Check monthly results against MonthlyReference.csv; restrict date slicer to observed sales dates; use complete month selections for MoM and flag boundary months. Record actual test outcomes, including filtered cases. SQL/Python checks do not execute M or DAX.
7. Import theme.json via View > Themes > Browse. Build report pages using [report specification](docs/report-spec.md). Save PBIX locally; never publish customer-level rows or identifiable drill-through screenshots.
8. Preserve source, export validation status, Desktop version, screenshot review and manual acceptance results. Publish aggregate screenshots only after review.

## Relationships
| One side | Many side |
|---|---|
| DimDate[Date] | FactSales[sale_date] |
| DimCustomer[customer_key] | FactSales[customer_key] |
| DimProduct[product_key] | FactSales[product_key] |
| DimCountry[country_key] | FactSales[country_key] |

Fact grain: one accepted source line. Numeric customer identifiers are imported as text; product/country/invoice identities use hex-encoded UTF-8 keys to avoid case-fold collisions. Descriptions use a deterministic nonblank representative, not a historical product master. Revenue is positive accepted sales, not net sales/profit. Missing customer IDs are excluded. Cohort is first observed purchase month, not confirmed acquisition. Censored cells are null, not zero. Scope labels must be visible. No cost, predictive CLV or current-market claims.

## Evidence and learning
[SQL baseline](../advanced_sql/phase8/evidence/uci-results.json) contains 392,692 accepted lines, 4,338 customers, 18,532 provisional purchase keys, 2,845 repeat customers and GBP 8,887,208.894 accepted sales. These are SQL/Python evidence, not newly executed BI results.
Explain why row-grain matters, why DISTINCTCOUNT is nonadditive, why SQL snapshot segmentation differs from dynamic DAX, and why future cohort cells must remain blank. Reproduce independently before claiming skill.
