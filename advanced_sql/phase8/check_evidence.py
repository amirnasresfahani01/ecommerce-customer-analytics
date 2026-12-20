"""Fail closed on evidence drift. Never print data rows or unexpected values."""
import argparse
import json
from pathlib import Path

EVIDENCE = Path(__file__).resolve().parent / "evidence"
FILES = {
    "uci": (("provenance.json", "provenance.json"),
            ("integration-summary.json", "uci-results.json"),
            ("dimension-summary.json", "dimension-results.json")),
    "synthetic": (("integration-summary.json", "synthetic-results.json"),
                  ("dimension-summary.json", "dimension-synthetic.json")),
}

def check(work, scope, reference=EVIDENCE):
    for actual, expected in FILES[scope]:
        a = json.loads((work / actual).read_text(encoding="utf-8"))
        e = json.loads((reference / expected).read_text(encoding="utf-8"))
        if a != e:
            raise ValueError(f"Evidence drift: {expected}; review privately before changing baseline")
    return len(FILES[scope])

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("scope", choices=FILES)
    args = parser.parse_args()
    try:
        count = check(args.work, args.scope)
    except (OSError, ValueError) as err:
        parser.exit(1, "Evidence comparison failed: " +
                    (str(err) if type(err) is ValueError else type(err).__name__) + "\n")
    print(f"Evidence baseline reproduced: {args.scope}, {count} JSON documents")

if __name__ == "__main__":
    main()
