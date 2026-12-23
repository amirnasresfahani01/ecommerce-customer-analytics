import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from retail_pipeline import FIELDS, MAX_REVENUE_MILLS, parse_fact, run, score, segment


class PipelineTests(unittest.TestCase):
    def test_snapshot_requires_a_representable_next_day(self):
        for day, expected in (("9999-12-30", "accepted"), ("9999-12-31", "invalid")):
            row = ("A1", "X", "Item", "1", day, "1", "10", "France")
            self.assertEqual(parse_fact(row)[0], expected)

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

    @staticmethod
    def write_fixture(path, rows, header=FIELDS):
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(header)
            writer.writerows(rows)

    def test_malformed_header_is_rejected(self):
        for header in (FIELDS[:-1], FIELDS + ("Country",)):
            with self.subTest(header=header), TemporaryDirectory() as work:
                source = Path(work) / "raw.csv"
                self.write_fixture(source, [], header)
                with self.assertRaisesRegex(ValueError, "exactly once"):
                    run(source, Path(work) / "report")

    def test_no_valid_sales_is_rejected(self):
        with TemporaryDirectory() as work:
            source = Path(work) / "raw.csv"
            target = Path(work) / "report"
            self.write_fixture(source, [("C1", "X", "Sample", "1",
                                         "2024-01-01", "1", "10", "France")])
            with self.assertRaisesRegex(ValueError, "No valid sales"):
                run(source, target)
            self.assertFalse((target / "summary.json").exists())

    def test_short_and_extra_rows_are_counted(self):
        valid = ("A1", "X", "Sample", "1", "2024-01-01", "0.001", "10", "France")
        with TemporaryDirectory() as work:
            source = Path(work) / "raw.csv"
            self.write_fixture(source, [valid, valid[:-1], valid + ("extra",)])
            report = run(source, Path(work) / "report")
            self.assertEqual(report["rows"]["input_rows"], 3)
            self.assertEqual(report["rows"]["accepted"], 1)
            self.assertEqual(report["rows"]["invalid"], 2)
            self.assertEqual(report["revenue"], "0.001")

    def test_invalid_dates_and_customer_identifiers(self):
        for stamp, customer in (
            ("2024-02-30", "10"), ("2024-01-01T00:00:00+00:00", "10"),
            ("2024-01-01", "10.5"), ("2024-01-01", "Infinity"),
            ("2024-01-01", "-10"), ("2024-01-01", "10000000000000000"),
        ):
            with self.subTest(stamp=stamp, customer=customer):
                self.assertEqual(parse_fact(("A1", "X", "Sample", "1",
                                             stamp, "1", customer, "France")),
                                 ("invalid", None))

    def test_exact_revenue_boundary_and_aggregate_overflow(self):
        boundary_price = "9223372036854775.807"
        first = ("A1", "X", "Sample", "1", "2024-01-01",
                 boundary_price, "10", "France")
        reason, fact = parse_fact(first)
        self.assertEqual(reason, "accepted")
        self.assertEqual(fact[-1], MAX_REVENUE_MILLS)
        over = first[:5] + ("9223372036854775.808",) + first[6:]
        self.assertEqual(parse_fact(over), ("invalid", None))
        with TemporaryDirectory() as work:
            source = Path(work) / "raw.csv"
            target = Path(work) / "report"
            self.write_fixture(source, [
                first, ("A2", "X", "Sample", "1", "2024-01-01", "0.001", "10", "France")
            ])
            with self.assertRaisesRegex(ValueError, "signed 64-bit limit"):
                run(source, target)
            self.assertFalse((target / "summary.json").exists())

    def test_segment_rule_boundaries(self):
        cases = [
            ((4, 4, 4), "Champion"), ((3, 3, 3), "Loyal Customer"),
            ((3, 2, 5), "Potential Loyalist"), ((2, 4, 1), "At Risk"),
            ((2, 3, 5), "Regular Customer"),
        ]
        for scores, expected in cases:
            with self.subTest(scores=scores):
                self.assertEqual(segment(*scores), expected)

    def test_outputs_are_deterministic_for_same_input(self):
        rows = [
            ("B1", "X", "Sample", "2", "2024-01-02", "0.101", "11", "Spain"),
            ("A1", "X", "Sample", "1", "2024-01-01", "0.202", "10", "France"),
        ]
        with TemporaryDirectory() as work:
            root = Path(work)
            source = root / "raw.csv"
            self.write_fixture(source, rows)
            a, b = root / "report-a", root / "report-b"
            self.assertEqual(run(source, a), run(source, b))
            self.assertEqual(sorted(p.name for p in a.iterdir()),
                             sorted(p.name for p in b.iterdir()))
            for path in a.iterdir():
                self.assertEqual(path.read_bytes(), (b / path.name).read_bytes())
            with (a / "country_revenue.csv").open(newline="", encoding="utf-8") as stream:
                self.assertEqual([row["country"] for row in csv.DictReader(stream)],
                                 ["France", "Spain"])
