import subprocess
import sys
import unittest
from pathlib import Path

JOB = Path(__file__).resolve().parents[1] / "hadoop" / "country-revenue"


def run(script, data):
    return subprocess.run(
        [sys.executable, "-B", str(JOB / script)], input=data,
        text=True, capture_output=True,
    )


class RevenueTests(unittest.TestCase):
    def test_headerless_split_preserves_first_row_and_exact_cents(self):
        rows = '1,X,"a, b",3,date,0.10,1,France,0.30\n2,Y,c,1,date,0.20,1,France,0.20\n'
        mapped = run("mapper.py", rows + "bad row\n")
        self.assertEqual(mapped.returncode, 0)
        self.assertIn("Skipped malformed sales rows: 1", mapped.stderr)
        reduced = run("reducer.py", mapped.stdout)
        self.assertEqual((reduced.returncode, reduced.stdout), (0, "France\t0.50\n"))

    def test_header_resolves_reordered_columns(self):
        mapped = run("mapper.py", "UnitPrice,Country,Quantity\n0.25,France,2\n")
        self.assertEqual((mapped.returncode, mapped.stdout), (0, "France\t0.50\n"))

    def test_sorted_input_required(self):
        result = run("reducer.py", "Italy\t1\nFrance\t2\n")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("sorted", result.stderr)
