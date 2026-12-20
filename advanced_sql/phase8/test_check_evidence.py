"""Positive and adversarial checks for pinned aggregate/provenance baselines."""
import json
import tempfile
import unittest
from pathlib import Path
from advanced_sql.phase8.check_evidence import check, FILES, EVIDENCE

class EvidenceTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.work = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)

    def prepare(self, scope):
        for a, e in FILES[scope]:
            (self.work / a).write_bytes((EVIDENCE / e).read_bytes())

    def change(self, name, key, value):
        path = self.work / name
        d = json.loads(path.read_text())
        d[key] = value
        path.write_text(json.dumps(d))

    def test_exact_uci(self):
        self.prepare("uci")
        self.assertEqual(check(self.work, "uci"), 3)

    def test_exact_synthetic(self):
        self.prepare("synthetic")
        self.assertEqual(check(self.work, "synthetic"), 2)

    def test_source_hash_drift(self):
        self.prepare("uci")
        self.change("provenance.json", "archive_sha256", "0" * 64)
        with self.assertRaises(ValueError):
            check(self.work, "uci")

    def test_aggregate_drift(self):
        self.prepare("uci")
        self.change("integration-summary.json", "customers", 0)
        with self.assertRaises(ValueError):
            check(self.work, "uci")

    def test_dimension_drift(self):
        self.prepare("synthetic")
        self.change("dimension-summary.json", "all_compared_equal", False)
        with self.assertRaises(ValueError):
            check(self.work, "synthetic")

    def test_missing_evidence(self):
        self.prepare("uci")
        (self.work / "dimension-summary.json").unlink()
        with self.assertRaises(FileNotFoundError):
            check(self.work, "uci")

if __name__ == "__main__":
    unittest.main()
