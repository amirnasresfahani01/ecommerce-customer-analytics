# Portfolio evidence gallery

[Back to project overview](../README.md) · [Verified Python results](verified-retail-dashboard.md) · [New SQL visual report](../advanced_sql/reports/README.md)

This index preserves and organizes original project material, not a re-execution of historical experiments. The 12 original PNG files (five charts, seven screenshots) were visually inspected in the portfolio review. The four notebooks were opened and their stored code/output structure inspected. PDF exports were inventoried by path and Git blob, not reviewed page by page. No files were altered.

## Original analytical visuals

Historical notebook workflow; its filtering and scoring differ from the current reference. These figures are not new SQL outputs.

### Geographic revenue
![Top 10 countries by revenue](../images/top_10_countries_by_revenue.png)
[EDA notebook](../notebooks/02_exploratory_data_analysis.ipynb) · [Dashboard notebook](../notebooks/04_dashboard_and_summary.ipynb)

### Product revenue
![Top 10 products by revenue](../images/top_10_products_by_revenue.png)
[EDA notebook](../notebooks/02_exploratory_data_analysis.ipynb)

### Customer segments
![Customer segment distribution](../images/customer_segment_distribution.png)
[Segmentation notebook](../notebooks/03_customer_segmentation.ipynb)

### Revenue by segment
![Revenue by customer segment](../images/revenue_by_customer_segment.png)

### Average observed customer value
![Average customer value by segment](../images/average_customer_value_by_segment.png)

Historical observed revenue is not profit or predictive CLV.

## Original engineering screenshots

All originals remain at their existing paths. Open the linked screenshots to inspect the historical work; avoid re-embedding terminal captures that contain local environment details or raw customer IDs in the landing page.

| Evidence | What it shows | Related source |
| --- | --- | --- |
| [VS Code project structure](../images/project_structure.png) | Notebook introduction and historical project workspace | [Cleaning notebook](../notebooks/01_data_cleaning.ipynb) |
| [Spark environment](../images/spark_environment_setup.png) | Spark 3.5.1 version in Ubuntu/VirtualBox | [Spark script](../spark/pyspark_analysis.py) |
| [HDFS upload](../images/hdfs_upload_verification.png) | Directory listing and CSV preview; contains raw source identifiers | [Hadoop code](../hadoop/country-revenue/) |
| [Hadoop country revenue](../images/hadoop_mapreduce_country_revenue.png) | Mapper output and stored aggregation; head truncation shows broken pipe | [Mapper](../hadoop/country-revenue/mapper.py) / [Reducer](../hadoop/country-revenue/reducer.py) |
| [Spark country aggregation](../images/spark_country_revenue_analysis.png) | Historical top-ten output and runtime warnings | [Spark script](../spark/pyspark_analysis.py) |
| [MongoDB container](../images/mongodb_container_running.png) | Historical local shell and aggregate records; authentication disabled | [Aggregate example](../mongodb/sales.json) |
| [MongoDB queries](../images/mongodb_insert_and_query.png) | Historical retrieval and revenue filter; authentication disabled | [Aggregate example](../mongodb/sales.json) |

The historical screenshots do not prove a current cluster, secure production database or benchmark. The MongoDB experiment used an older local version; do not copy it as a production setup. HDFS preview exposes existing source-level IDs; screenshots also show local paths and network details. Review/redact before wider redistribution; originals remain intact.

## Notebooks and PDF report library

| Notebook (stored cells / code cells with saved outputs) | Historical PDF |
| --- | --- |
| [Cleaning](../notebooks/01_data_cleaning.ipynb) (52 / 22) | [PDF](../reports/01_data_cleaning.pdf) |
| [EDA](../notebooks/02_exploratory_data_analysis.ipynb) (36 / 17) | [PDF](../reports/02_exploratory_data_analysis.pdf) |
| [Segmentation](../notebooks/03_customer_segmentation.ipynb) (33 / 8) | [PDF](../reports/03_customer_segmentation.pdf) |
| [Dashboard](../notebooks/04_dashboard_and_summary.ipynb) (40 / 15) | [PDF](../reports/04_dashboard_and_summary.pdf) |

[Original overview PDF](../README.pdf) and [report-folder copy](../reports/README.pdf) have the same Git blob hash. They are historical exports, not the current SQL documentation.

## Verified and new evidence

![Verified Python aggregate dashboard](../images/verified-retail-dashboard.svg)

[Reference report and CI](verified-retail-dashboard.md). The full-input reference pipeline and Spark aggregation check are separate from synthetic SQL verification. Phase 8 additionally compares official-source SQL with Python.

| New SQL visualization | Code / reproduction |
| --- | --- |
| [Architecture](../advanced_sql/reports/figures/architecture.svg) | [SQL setup](../advanced_sql/README.md) |
| [Data quality](../advanced_sql/reports/figures/data-quality.svg) | [Phase 2](../advanced_sql/phase2/README.md) |
| [Monthly sales](../advanced_sql/reports/figures/monthly-sales.svg) | [Phase 3](../advanced_sql/phase3/README.md) |
| [RFM](../advanced_sql/reports/figures/rfm-segments.svg) | [Phase 4](../advanced_sql/phase4/README.md) |
| [Cohort retention](../advanced_sql/reports/figures/cohort-retention.svg) | [Phase 5](../advanced_sql/phase5/README.md) | 
| [Finance KPI](../advanced_sql/reports/figures/finance-kpi.svg) / [Pareto](../advanced_sql/reports/figures/customer-pareto.svg) | [Phase 6](../advanced_sql/phase6/README.md) |
| [Performance timing](../advanced_sql/reports/figures/performance-timing.svg) / [Buffers](../advanced_sql/reports/figures/performance-buffers.svg) | [Phase 7](../advanced_sql/phase7/README.md) |
| [Official-source monthly sales](../advanced_sql/reports/figures/uci-monthly-sales.svg) / [Quality](../advanced_sql/reports/figures/uci-data-quality.svg) / [RFM](../advanced_sql/reports/figures/uci-rfm-segments.svg) | [Phase 8](../advanced_sql/phase8/FINAL_REPORT.md) |

[Visual report with aggregate values, source CI runs and regeneration instructions](../advanced_sql/reports/README.md).

## Presentation policy

For every new analytical phase: commit readable code, fixture definitions, independent verification, metric/grain contract, a concise English result report and charts derived from measured results. Link the evidence from the landing page or visual report. Distinguish original historical outputs, synthetic checks and measured source-data results. Preserve original material; no fabricated screenshots, metrics or skill claims. Keep sensitive/row-level exports local.

[RC1 official-source stock-code revenue chart](../advanced_sql/reports/figures/uci-top-stock-codes.svg) · [Release review](../advanced_sql/phase8/RELEASE_REVIEW.md).

[Publication and privacy review](publication-review.md) · [Employer walkthrough](employer-review.md).
