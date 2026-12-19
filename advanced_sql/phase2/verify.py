"""Independent comparison with unchanged Python baseline on synthetic raw CSV."""
import csv
import hashlib
import json
import sys
import tempfile
from pathlib import Path

# Invoked as a module from repository root.
from retail_pipeline import FIELDS, parse_fact, run


def verify(raw, decisions, facts, quality):
    expected = []
    seen = set()
    with raw.open(encoding="utf-8-sig", newline="") as f:
        for i, record in enumerate(csv.DictReader(f, strict=True), 1):
            if None in record or any(record[k] is None for k in FIELDS):
                reason = "invalid"
            else:
                values = tuple(record[k] for k in FIELDS)
                reason, _ = parse_fact(values)
                if reason == "accepted":
                    if values in seen:
                        reason = "duplicate"
                    else:
                        seen.add(values)
            expected.append((str(i), reason))
    with decisions.open(newline="", encoding="utf-8") as f:
        actual = [(r["source_row"], r["reason"]) for r in csv.DictReader(f)]
    if actual != expected:
        raise AssertionError(f"Row-level classification mismatch: {actual!r} != {expected!r}")
    with tempfile.TemporaryDirectory() as d:
        target = Path(d) / "baseline"
        report = run(raw, target)
        def read(p):
            with p.open(newline="", encoding="utf-8") as f:
                return list(csv.DictReader(f))
        if read(facts) != read(target / "accepted_facts.csv"):
            raise AssertionError("Accepted projected facts mismatch, including order and duplicates")
        rows = read(quality)
        if len(rows) != 1 or {k: int(v) for k,v in rows[0].items()} != report["rows"]:
            raise AssertionError("Quality counts mismatch")
        if sum(int(r["revenue_mills"]) for r in read(facts)) != int(report["revenue"].replace(".","")):
            raise AssertionError("Exact total mismatch")
    print(json.dumps({"fixture_sha256": hashlib.sha256(raw.read_bytes()).hexdigest(),
                      "rows": report["rows"], "accepted_revenue": report["revenue"],
                      "row_level_python_parity": True}, sort_keys=True))


if __name__ == "__main__":
    verify(*(Path(x) for x in sys.argv[1:]))
