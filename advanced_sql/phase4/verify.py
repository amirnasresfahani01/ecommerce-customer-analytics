"""Compare every SQL RFM customer with the unchanged original Python pipeline."""
import csv
import json
import sys
import tempfile
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from retail_pipeline import run

LABELS = ["Champion","Loyal Customer","Potential Loyalist","At Risk","Regular Customer"]

def read(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def verify(raw, output, case):
    with tempfile.TemporaryDirectory() as d:
        target=Path(d)/"baseline"
        report=run(raw,target)
        expected=read(target/"customer_rfm.csv")
        actual=read(output/"customer_rfm.csv")
        assert len(actual)==len(expected) and len({r["customer_id"] for r in actual})==len(actual)
        snapshots={r["snapshot_date"] for r in actual}
        assert snapshots=={report["snapshot_date"]}
        assert report["snapshot_date"]==("2024-01-11" if case=="mixed" else "2024-01-06")
        projected=[]
        for r in actual:
            mills=int(r["monetary_mills"])
            projected.append(dict(customer_id=r["customer_id"], recency_days=r["recency_days"],
                frequency=r["frequency"], monetary=f"{mills//1000}.{mills%1000:03d}",
                r_score=r["r_score"], f_score=r["f_score"], m_score=r["m_score"], segment=r["segment"]))
        assert sorted(projected,key=lambda r:r["customer_id"])==sorted(expected,key=lambda r:r["customer_id"]), "customer parity failed"
        counts=Counter(r["segment"] for r in expected)
        baseline_counts={r["segment"]:int(r["customers"]) for r in read(target/"segment_counts.csv")}
        assert dict(counts)==baseline_counts
        amounts=Counter()
        for r in expected:
            amounts[r["segment"]]+=int(Decimal(r["monetary"])*1000)
        total=sum(amounts.values())
        summary=read(output/"rfm_segment_summary.csv")
        assert [r["segment"] for r in summary]==LABELS
        def pct(n,d):
            return (Decimal(n)*100/d).quantize(Decimal(".000001"),rounding=ROUND_HALF_UP)
        for i,r in enumerate(summary,1):
            label=r["segment"]
            assert int(r["display_order"])==i
            assert int(r["customers"])==counts[label] and int(r["monetary_mills"])==amounts[label]
            assert Decimal(r["customer_pct"])==pct(counts[label],len(expected))
            assert Decimal(r["monetary_pct"])==pct(amounts[label],total)
        if case=="mixed":
            assert len(expected)==10 and set(counts)==set(LABELS)
            assert total==163000
            j=next(r for r in actual if r["customer_id"]=="110")
            assert (j["frequency"],j["monetary_mills"],j["recency_days"])==("5","50000","1")
        else:
            assert len(expected)==(1 if case=="single" else 3)
            assert all((r["r_score"],r["f_score"],r["m_score"],r["segment"])==("3","3","3","Loyal Customer") for r in actual)
        print(json.dumps({"case":case,"customers":len(expected),"snapshot_date":report["snapshot_date"],
            "revenue_mills":total,"segments":{k:counts[k] for k in LABELS},
            "accepted_lines":report["rows"]["accepted"],"python_parity":True},sort_keys=True))

if __name__=="__main__":
    verify(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
