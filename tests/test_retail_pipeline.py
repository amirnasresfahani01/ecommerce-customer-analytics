import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from retail_pipeline import FIELDS, run, score


class PipelineTests(unittest.TestCase):
    def test_income_frequency_and_row_accounting(self):
        def row(invoice, stock, quantity, day, price, customer="10", country="France"):
            return (invoice, stock, "Sample product", quantity, day, price, customer, country)

        first = row("A1", "X", "2", "2024-01-01", "0.101")
        rows = [
            first, first,
            row("A1", "Y", "1", "2024-01-01", "0.2"),
            row("A2", "X", "1", "2024-01-03", "0.1", "10.0"),
            row("B1", "X", "1", "2024-01-04", "1", "11", "Spain"),
            row("B2", "X", "1", "2024-01-04", "1", ""),
            row("C42", "X", "1", "2024-01-04", "1"),
            row("B3", "X", "1", "2024-01-04", "NaN"),
            row("B4", "X", "1", "2024-01-04", "0.0001"),
        ]
        with TemporaryDirectory() as work:
            source = Path(work) / "raw.csv"
            target = Path(work) / "report"
            with source.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(FIELDS)
                writer.writerows(rows)
            report = run(source, target)
            self.assertEqual(report["rows"], {
                "input_rows": 9, "accepted": 4, "duplicate": 1,
                "missing_customer": 1, "non_sale": 1, "invalid": 2,
            })
            self.assertEqual(report["revenue"], "1.502")
            self.assertEqual(report["snapshot_date"], "2024-01-05")
            with (target / "customer_rfm.csv").open(newline="", encoding="utf-8") as stream:
                first_customer = next(csv.DictReader(stream))
            self.assertEqual((first_customer["recency_days"], first_customer["frequency"],
                              first_customer["monetary"]), ("2", "2", "0.502"))
            with self.assertRaises(FileExistsError):
                run(source, target)

    def test_rfm_ties_share_the_same_midrank(self):
        self.assertEqual(score(7, [7, 7, 7]), 3)
        self.assertEqual([score(value, [1, 2, 3, 4, 5]) for value in range(1, 6)],
                         [1, 2, 3, 4, 5])
