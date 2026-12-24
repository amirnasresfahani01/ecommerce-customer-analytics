# E-Commerce Customer Analytics

[Portfolio](https://amirnasresfahani01.github.io/amirnasresfahani01/) · [Interactive report](https://amirnasresfahani01.github.io/amirnasresfahani01/report-1.html) · [Download PDF](docs/project-report.pdf)

**What can half a million transactions tell us about how customers behave?** This project follows retail data from raw invoices to customer segments, repeat purchases and monthly sales. PostgreSQL and Python independently check which rows qualify.

Python · PostgreSQL · Apache Spark · Hadoop · MongoDB · Docker · Jupyter

[![Python/Spark checks (main)](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/workflows/tests.yml)

[Quick review](docs/employer-review.md) · [Results](#verified-results) · [SQL analytics](#postgresql-analytics) · [Code & notebooks](#code-notebooks-and-reports) · [Run locally](#run-locally) · [Evidence gallery](docs/portfolio-evidence.md)

[![149,217 excluded lines   •   UCI Online Retail. Missing customer 135,080  (90.5%), Non-sale 8,945  (6.0%), Duplicate 5,192  (3.5%)](assets/results-summary.svg)](advanced_sql/phase8/evidence/uci-results.json)

Missing customer IDs account for 90.5% of excluded lines. Customer segments therefore describe identifiable buyers.

## In 30 seconds

- **Question:** who are the shop's customers, and how many come back?
- **Data:** 541,909 lines from the public UCI Online Retail dataset. After cleaning, 392,692 lines and 4,338 customers remain.
- **Findings:** 65.58% of identified customers bought more than once. [RFM segmentation](advanced_sql/reports/figures/uci-rfm-segments.svg) labels 911 as champions and 210 as at risk.
- **How it was checked:** PostgreSQL and Python apply the same rules separately, and the defined comparisons match.

## Verified results

| Source rows | Accepted rows | Customers | Countries |
| ---: | ---: | ---: | ---: |
| 541,909 | 392,692 | 4,338 | 37 |

**GBP 8,887,208.894** accepted sales · **18,532** provisional purchase keys · **65.58%** observed repeat customers. Not net revenue or profit.

![Verified official-source SQL monthly sales](advanced_sql/reports/figures/uci-monthly-sales.svg)

[Measured report and CI evidence](docs/verified-retail-dashboard.md) · [Aggregate JSON](docs/verified-retail-summary.json) · [Data provenance and rights](docs/data-provenance.md)

Python and Spark agreed on country and customer aggregates over the same accepted facts. Cleaning and scoring were performed by Python; the final official-source PostgreSQL integration now independently verifies the defined SQL/Python comparisons. No full-data performance speedup is claimed. Missing customer IDs are the largest exclusion category and may introduce selection bias.

[**SQL release v1.0.0**](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/releases/tag/sql-v1.0.0) · [Release review](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/pull/12) · [Release acceptance checklist](advanced_sql/phase8/RELEASE_REVIEW.md)

## PostgreSQL analytics

![Advanced SQL architecture — synthetic module](advanced_sql/reports/figures/architecture.svg)

The additive SQL module implements raw staging, deterministic validation, dimensional joins, BI views, tie-aware RFM, cohort retention and financial analytics. Seven development gates passed on synthetic fixtures/benchmark, and the final full-source integration passed.

<details>
<summary>SQL modules, reference checks and CI runs</summary>

| Module | Implementation | Evidence |
| --- | --- | --- |
| Relational foundation | [Schema](advanced_sql/sql/001_schema.sql) / [Loader](advanced_sql/sql/002_load.sql) | [CI](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/50474866776) |
| Data quality | [SQL](advanced_sql/phase2/004_raw_clean.sql) / [Reference check](advanced_sql/phase2/verify.py) | [CI](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/50549966987) |
| BI views | [SQL](advanced_sql/phase3/005_analytics.sql) / [Reference check](advanced_sql/phase3/verify.py) | [CI](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/50550384573) |
| RFM | [SQL](advanced_sql/phase4/006_rfm.sql) / [Reference check](advanced_sql/phase4/verify.py) | [CI](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/50557174114) |
| Cohort retention | [SQL](advanced_sql/phase5/007_cohort.sql) / [Reference check](advanced_sql/phase5/verify.py) | [CI](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/50557521719) |
| Finance and customer value | [SQL](advanced_sql/phase6/008_value.sql) / [Reference check](advanced_sql/phase6/verify.py) | [CI](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/50559812903) |
| Performance benchmark | [SQL and benchmark harness](advanced_sql/phase7/) | [CI](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/50560230833) |
| Final full-data integration | [Verification harness](advanced_sql/phase8/) / [Final report](advanced_sql/phase8/FINAL_REPORT.md) | [CI](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/50561411730) |

</details>

[Official UCI comparison and hashes](advanced_sql/phase8/evidence/provenance.json) · [Measured full-source SQL results](advanced_sql/phase8/evidence/uci-results.json)

![Verified stock-code revenue ranking](advanced_sql/reports/figures/uci-top-stock-codes.svg)

[Full-source dimension and invoice verification](advanced_sql/phase8/evidence/dimension-results.json) — 45,104 additional view rows matched Python.

[Synthetic cohort heatmap](advanced_sql/reports/figures/cohort-retention.svg) · [Finance scenario](advanced_sql/reports/figures/finance-kpi.svg) · [Measured synthetic benchmark](advanced_sql/reports/figures/performance-timing.svg)

[Full visual SQL report](advanced_sql/reports/README.md) · [SQL setup and ERD](advanced_sql/README.md) · [Acceptance roadmap](advanced_sql/ROADMAP.md)

Conditional customer-value scenarios are implemented; predictive CLV is not validated. Synthetic performance benchmarking and defined full-data correctness verification are measured. No production performance is claimed. A Power BI model is in development on a separate branch; there is no finished dashboard yet. Fixture totals are not the real retail dataset.

## Original analytics and engineering work

These are original historical notebook visuals (different cleaning/scoring rules from the verified reference).

| Revenue by geography | Customer segment distribution |
| --- | --- |
| ![Historical top countries](images/top_10_countries_by_revenue.png) | ![Historical segment distribution](images/customer_segment_distribution.png) |

The original EDA also investigates product revenue, customer value and segment revenue. Historical execution screenshots document VS Code, Ubuntu/HDFS, Hadoop mapper/reducer outputs, Spark aggregation and MongoDB queries. They do not prove a current production deployment or distributed performance.

[**Open the complete evidence gallery**](docs/portfolio-evidence.md) — all original charts, screenshots, notebooks, PDF report links and their limitations.

## Code, notebooks and reports

| Analysis | Original notebook | Historical PDF export |
| --- | --- | --- |
| Cleaning | [Notebook](notebooks/01_data_cleaning.ipynb) | [Report](reports/01_data_cleaning.pdf) |
| Exploratory analysis | [Notebook](notebooks/02_exploratory_data_analysis.ipynb) | [Report](reports/02_exploratory_data_analysis.pdf) |
| Segmentation | [Notebook](notebooks/03_customer_segmentation.ipynb) | [Report](reports/03_customer_segmentation.pdf) |
| Dashboard and summary | [Notebook](notebooks/04_dashboard_and_summary.ipynb) | [Report](reports/04_dashboard_and_summary.pdf) |

| Engineering component | Source |
| --- | --- |
| Reproducible reference | [Python pipeline](retail_pipeline.py) · [Tests](tests/) |
| Spark | [Historical aggregation](spark/pyspark_analysis.py) · [Parity check](spark/verify_pipeline.py) |
| Hadoop | [Mapper](hadoop/country-revenue/mapper.py) · [Reducer](hadoop/country-revenue/reducer.py) |
| MongoDB | [Historical aggregate example](mongodb/sales.json) |
| PostgreSQL | [SQL module](advanced_sql/) · [Docker Compose](advanced_sql/compose.yml) |
| Automation | [GitHub Actions](.github/workflows/) |

## Run locally

The Python RFM snapshot falls one day after the last accepted sale. The pipeline counts records dated 9999-12-31 as invalid because the following day falls outside Python’s date range.

Clone the repository:

```bash
git clone https://github.com/amirnasresfahani01/ecommerce-customer-analytics.git
cd ecommerce-customer-analytics
```

With Python 3.11+ (use a new output directory):

```bash
python -B -m unittest discover -s tests -v
python -B -m retail_pipeline --output-dir outputs/retail
```

The Python command uses the existing checked-in CSV; verify applicable data terms before reuse and keep customer-level outputs local. For the Spark reference check, use Java 17 and the repository's Spark version:

```bash
python -m pip install pyspark==3.5.1
python -B -m retail_pipeline --output-dir outputs/retail-spark --verify-spark
```

For PostgreSQL 16, Docker Compose v2 and Python 3.12 (Linux/Bash or WSL), run the integrated synthetic example in a fresh temporary directory:

```bash
WORK="$(mktemp -d)"
python advanced_sql/phase5/fixture.py "$WORK/raw.csv" cross_year
bash advanced_sql/phase8/run.sh "$WORK" synthetic
python -m advanced_sql.phase8.check_evidence "$WORK" synthetic
```

The integration removes its isolated database volume; the local exports remain private. See [full-source reproduction](advanced_sql/phase8/README.md) and [phase-specific commands](advanced_sql/README.md). Historical notebook and tool environments may differ; see [the preserved previous README](README.legacy.md).

## Repository guide

```text
advanced_sql/    SQL schemas, analytics, fixtures, tests, visual reports
notebooks/       Original exploratory and business analysis
reports/         Historical notebook PDF exports
images/          Original charts and execution screenshots
hadoop/          Country-revenue mapper and reducer
spark/           Aggregation and independent parity check
mongodb/         Historical aggregate example
tests/           Reference pipeline regression tests
docs/            Evidence, data provenance and interpretation
.github/         Automated verification workflows
```

## Limitations and responsible interpretation

The canonical UCI dataset is attributed in [data provenance](docs/data-provenance.md); ordered normalized content equivalence with the official workbook is verified; historical acquisition and byte equivalence remain unverified. Historical and current filtering rules differ. Accepted sales exclude returns and unidentified customers, so they are not profit. RFM labels do not predict churn. Customer-level extracts, historic notebooks, screenshots and PDFs require review before broader redistribution; see [publication review](docs/publication-review.md). Original files are preserved, not re-published as new copies. No new raw data is introduced by this SQL extension.

**Author:** Amir Nasr Esfahani · Original project June 2026; SQL development December 2026.

[Software licence](LICENSE) · [Citation](CITATION.cff) · [Previous README (historical context)](README.legacy.md)
