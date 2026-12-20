"""Independent Python cohort reference built from original raw pipeline facts."""
import csv
import json
import sys
import tempfile
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from retail_pipeline import run

def read(path):
    with path.open(newline="",encoding="utf-8") as f:
        return list(csv.DictReader(f))

def month(day):
    y,m=map(int,day[:7].split("-"))
    return y*12+m-1

def fmt(m):
    y,n=divmod(m,12)
    return f"{y:04d}-{n+1:02d}-01"

def verify(raw,out,case):
    with tempfile.TemporaryDirectory() as d:
        target=Path(d)/"baseline"
        report=run(raw,target)
        facts=read(target/"accepted_facts.csv")
        first=min(r["invoice_date"] for r in facts);last=max(r["invoice_date"] for r in facts)
        lo,hi=month(first),month(last)
        activity=defaultdict(lambda: [0,0])
        for r in facts:
            key=(r["customer_id"],month(r["invoice_date"]))
            activity[key][0]+=1
            activity[key][1]+=int(r["revenue_mills"])
        cohorts={}
        for c,m in activity:
            cohorts[c]=min(m,cohorts.get(c,m))
        members=defaultdict(set)
        for c,m in cohorts.items():
            members[m].add(c)
        actual=read(out/"cohort_retention.csv")
        expected={}
        for cm,customers in members.items():
            for age in range(13):
                m=cm+age
                status="censored" if m>hi else ("boundary_month" if m in (lo,hi) else "within_span")
                active=[c for c in customers if (c,m) in activity]
                count=len(active)
                mills=sum(activity[c,m][1] for c in active)
                pct=(Decimal(count)*100/len(customers)).quantize(Decimal(".000001"),rounding=ROUND_HALF_UP)
                expected[fmt(cm),str(age)]=dict(cohort_month=fmt(cm),month_age=str(age),activity_month=fmt(m),
                    cohort_customers=str(len(customers)),first_sale_date=first,last_sale_date=last,
                    coverage_status=status,active_customers="" if status=="censored" else str(count),
                    revenue_mills="" if status=="censored" else str(mills),
                    retention_pct="" if status=="censored" else str(pct))
        got={(r["cohort_month"],r["month_age"]):r for r in actual}
        assert len(actual)==len(got) and got==expected, "cohort cells mismatch"
        actual_activity=read(out/"customer_month_activity.csv")
        assert len(actual_activity)==len(activity)
        assert {(r["customer_id"],month(r["activity_month"])):[int(r["sale_lines"]),int(r["revenue_mills"])] for r in actual_activity}==dict(activity)
        actual_cohorts=read(out/"customer_cohort.csv")
        assert len(actual_cohorts)==len(cohorts)
        assert {r["customer_id"]:month(r["cohort_month"]) for r in actual_cohorts}==cohorts
        if case=="cross_year":
            assert len(cohorts)==7 and len(members)==4 and len(facts)==15
            assert first=="2023-12-20" and last=="2024-04-06"
            def get(c,a): return got[c,str(a)]["active_customers"]
            assert [get("2023-12-01",i) for i in range(6)]==["3","1","0","2","1",""]
            assert [get("2024-01-01",i) for i in range(5)]==["2","0","1","1",""]
        else:
            assert len(cohorts)==2 and len(members)==1 and len(facts)==3
            assert got["2024-02-01","0"]["retention_pct"]=="100.000000"
            assert got["2024-02-01","1"]["coverage_status"]=="censored"
        counts={s:sum(r["coverage_status"]==s for r in actual) for s in ("within_span","boundary_month","censored")}
        observed=[{"cohort":r["cohort_month"],"age":int(r["month_age"]),"customers":int(r["active_customers"]),
                   "pct":r["retention_pct"]} for r in actual if r["coverage_status"]!="censored"]
        print(json.dumps({"case":case,"customers":len(cohorts),"cohorts":len(members),"cells":len(actual),
            "coverage_counts":counts,"customer_month_rows":len(activity),"accepted_lines":report["rows"]["accepted"],
            "observed_cells":observed,"python_parity":True},sort_keys=True))

if __name__=="__main__":
    verify(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
