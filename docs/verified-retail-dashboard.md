# Verified retail pipeline dashboard

![Verified retail pipeline dashboard](../images/verified-retail-dashboard.svg)

Source revision: `94be555935343434e6137dbc0ea11ee0f548b559`. [Successful Spark parity CI job](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/runs/47938479803/job/147045525666), 2026-12-07 UTC. The [aggregate snapshot](verified-retail-summary.json) transcribes the printed JSON, without customer-level records.

| Row disposition | Count | Share of input |
| --- | ---: | ---: |
| Accepted | 392,692 | 72.46% |
| Missing customer | 135,080 | 24.93% |
| Non-sale | 8,945 | 1.65% |
| Duplicate | 5,192 | 0.96% |
| Invalid | 0 | 0.00% |

The counts reconcile to 541,909 input rows. The accepted 392,692 rows cover 37 countries and 4,338 customers, with accepted revenue of 8,887,208.894 source-currency units. Missing customer identifiers are the largest exclusion category. The accepted subset should not be interpreted as all retail turnover or profit; missing identifiers can introduce selection bias. The snapshot date is 2011-12-10, not the execution date.

Spark and Python agreed on country totals and customer aggregation over the same accepted facts. This does not independently validate cleaning or RFM segmentation, nor establish distributed speedup. The historical notebook charts use different filtering/scoring rules and are not interchangeable with this snapshot.

Reproduce using the README's full pipeline command with `--verify-spark` and a fresh local output directory. Compare aggregate summary fields; do not publish customer-level output. No new dataset execution is claimed for this documentation change.
