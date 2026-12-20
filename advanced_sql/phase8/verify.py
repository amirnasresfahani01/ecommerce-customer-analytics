"""Cross-engine integration verifier; emits aggregate evidence only."""
import csv
import json
import sys
import tempfile
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from itertools import zip_longest
from pathlib import Path
from retail_pipeline import FIELDS, parse_fact, run

def read(p):
    with p.open(encoding="utf-8",newline="") as f: return list(csv.DictReader(f))

def month(d):
    y,m=map(int,d[:7].split("-"));return y*12+m-1
def fmt(m):
    y,n=divmod(m,12);return f"{y:04d}-{n+1:02d}-01"
def ratio(n,d):
    return None if not d else (Decimal(n)/Decimal(d)).quantize(Decimal(".000001"),rounding=ROUND_HALF_UP)
def dec(s):
    return None if s=="" else Decimal(s)
def need(condition,label):
    if not condition: raise AssertionError(label)

def verify(raw,out,scope):
    with tempfile.TemporaryDirectory() as d:
        target=Path(d)/"reference";report=run(raw,target)
        # Compare ordered decisions and accepted projection without logging raw values.
        seen=set(); count=0
        with raw.open(encoding="utf-8-sig",newline="") as src,(out/"decisions.csv").open(newline="",encoding="utf-8") as dst:
            for i,(r,a) in enumerate(zip_longest(csv.DictReader(src,strict=True),csv.DictReader(dst)),1):
                need(r is not None and a is not None,"decision length")
                if None in r or any(r[k] is None for k in FIELDS): reason="invalid"
                else:
                    v=tuple(r[k] for k in FIELDS);reason,_=parse_fact(v)
                    if reason=="accepted":
                        if v in seen: reason="duplicate"
                        else: seen.add(v)
                need(a=={"source_row":str(i),"reason":reason},"decision parity")
                count+=1
        del seen
        by_m=defaultdict(lambda:[0,0,set(),set()])
        by_c=defaultdict(set); customer_mills=Counter(); cm_mills=Counter()
        all_keys=set()
        with (target/"accepted_facts.csv").open(newline="",encoding="utf-8") as a,(out/"facts.csv").open(newline="",encoding="utf-8") as b:
            accepted=0
            for x,y in zip_longest(csv.DictReader(a),csv.DictReader(b)):
                need(x is not None and x==y,"accepted facts parity")
                c=x["customer_id"];m=month(x["invoice_date"]);v=int(x["revenue_mills"]);k=(c,x["invoice"])
                z=by_m[m];z[0]+=1;z[1]+=v;z[2].add(c);z[3].add(k)
                by_c[c].add(m);customer_mills[c]+=v;cm_mills[c,m]+=v;all_keys.add(k);accepted+=1
        need(read(out/"quality.csv")==[{k:str(v) for k,v in report["rows"].items()}],"quality parity")
        rfm=read(target/"customer_rfm.csv");actual=read(out/"rfm.csv")
        need(sorted(rfm,key=lambda r:r["customer_id"])==sorted(actual,key=lambda r:r["customer_id"]),"RFM parity")
        countries=read(target/"country_revenue.csv");actual_c=read(out/"country.csv")
        need(sorted(countries,key=lambda r:r["country"])==sorted(actual_c,key=lambda r:r["country"]),"country parity")
        lo,hi=min(by_m),max(by_m);total=sum(customer_mills.values());n=len(by_c)
        monthly=read(out/"monthly.csv");need(len(monthly)==hi-lo+1,"monthly length")
        prev=None;running=0;public_months=[]
        for m,r in zip(range(lo,hi+1),monthly):
            lines,v,customers,keys=by_m[m];running+=v
            expected=(fmt(m),lines,v,len(customers),len(keys),running,
                      ratio((v-prev)*100,prev) if prev else None,ratio(v,len(keys)),ratio(v,len(customers)))
            actual=(r["month_start"],int(r["sale_lines"]),int(r["accepted_sales_mills"]),int(r["customers"]),
                    int(r["active_purchase_keys"]),int(r["running_mills"]),dec(r["mom_pct"]),
                    dec(r["active_key_value_mills"]),dec(r["sales_per_customer_mills"]))
            need(actual==expected,"monthly finance parity")
            public_months.append({"month":fmt(m),"sales_mills":v})
            prev=v
        cohorts=defaultdict(set)
        for c,ms in by_c.items():cohorts[min(ms)].add(c)
        cells=read(out/"cohort.csv");need(len(cells)==13*len(cohorts),"cohort length")
        got={(r["cohort_month"],int(r["month_age"])):r for r in cells}
        need(len(got)==len(cells),"cohort uniqueness")
        for m,members in cohorts.items():
            for age in range(13):
                a=m+age;r=got[fmt(m),age];active=[c for c in members if a in by_c[c]]
                status="censored" if a>hi else "boundary_month" if a in (lo,hi) else "within_span"
                need(r["activity_month"]==fmt(a) and int(r["cohort_customers"])==len(members) and r["coverage_status"]==status,"cohort coverage")
                need((dec(r["active_customers"]),dec(r["revenue_mills"]),dec(r["retention_pct"]))==
                     ((None,None,None) if a>hi else (len(active),sum(cm_mills[c,a] for c in active),ratio(len(active)*100,len(members)))),"cohort parity")
        finance=read(out/"finance.csv");need(len(finance)==1,"finance length");f=finance[0]
        repeat=sum(int(x["frequency"])>1 for x in rfm)
        need((int(f["sale_lines"]),int(f["accepted_sales_mills"]),int(f["customers"]),int(f["purchase_keys"]),int(f["repeat_customers"]),
              dec(f["aov_proxy_mills"]),dec(f["sales_per_customer_mills"]),dec(f["repeat_customer_pct"]))==
             (accepted,total,n,len(all_keys),repeat,ratio(total,len(all_keys)),ratio(total,n),ratio(repeat*100,n)),"global finance parity")
        # Check historical value and every scenario, then aggregate scenario conservation.
        h=read(out/"history.csv");need(len(h)==n and len({r["customer_id"] for r in h})==n,"history length")
        freq={r["customer_id"]:int(r["frequency"]) for r in rfm}
        for r in h:
            c=r["customer_id"];ms=by_c[c];exposure=hi-min(ms)+1;v=customer_mills[c]
            need((r["first_month"],r["last_active_month"],int(r["active_months"]),int(r["purchase_keys"]),int(r["observed_sales_mills"]),r["observation_end_month"],int(r["exposure_months"]),dec(r["monthly_run_rate_mills"]))==
                 (fmt(min(ms)),fmt(max(ms)),len(ms),freq[c],v,fmt(hi),exposure,ratio(v,exposure)),"history parity")
        scenario=read(out/"scenario.csv");need(len(scenario)==3*n,"scenario length")
        seen=set();sums=Counter();factors={"low":Decimal(".5"),"base":Decimal(1),"high":Decimal("1.5")}
        for r in scenario:
            c=r["customer_id"];l=r["scenario"];key=(c,l);need(key not in seen,"scenario uniqueness");seen.add(key)
            v=ratio(customer_mills[c]*12*factors[l],hi-min(by_c[c])+1)
            need(dec(r["projected_sales_mills"])==v and dec(r["multiplier"])==factors[l] and r["horizon_months"]=="12","scenario parity")
            sums[l]+=v
        summaries=read(out/"scenario_summary.csv");need(len(summaries)==3 and {r["scenario"] for r in summaries}==set(factors),"scenario summary length")
        for r in summaries:
            need(int(r["customers"])==n and dec(r["projected_sales_mills"])==sums[r["scenario"]],"scenario summary parity")
        tiers=Counter(customer_mills.values());p=read(out/"pareto.csv")
        need(len(p)==len(tiers),"pareto length");nc=0;rv=0
        for r,(v,k) in zip(p,sorted(tiers.items(),reverse=True)):
            include=nc*5<n;nc+=k;rv+=v*k
            need((int(r["tier_customer_sales_mills"]),int(r["customers"]),int(r["tier_sales_mills"]),int(r["total_customers"]),int(r["total_sales_mills"]),int(r["cumulative_customers"]),int(r["cumulative_sales_mills"]),dec(r["cumulative_customer_pct"]),dec(r["cumulative_sales_pct"]),r["in_top20_with_ties"])==
                 (v,k,v*k,n,total,nc,rv,ratio(nc*100,n),ratio(rv*100,total),"t" if include else "f"),"pareto parity")
        summary={"scope":scope,"rows":report["rows"],"snapshot_date":report["snapshot_date"],
            "customers":n,"countries":len(countries),"accepted_sales_mills":total,"purchase_keys":len(all_keys),
            "repeat_customers":repeat,"aov_proxy_mills":str(ratio(total,len(all_keys))),
            "monthly_sales":public_months,"segments":dict(Counter(r["segment"] for r in rfm)),
            "checks":{"decisions":count,"accepted_facts":accepted,"customer_rfm":len(rfm),"country_totals":len(countries),
            "monthly_finance":len(monthly),"cohort_cells":len(cells),"finance_kpi":1,"historical_customer_values":len(h),
            "customer_scenarios":len(scenario),"scenario_summaries":len(summaries),"pareto_tiers":len(p)},
            "all_compared_equal":True}
        (out/"integration-summary.json").write_text(json.dumps(summary,indent=2)+"\n")
        print("INTEGRATION_RESULT "+json.dumps(summary,sort_keys=True))

if __name__=="__main__":
    try: verify(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
    except Exception as e:
        # Never emit source rows, customer identifiers or unexpected exception values.
        print("Integration failed: "+(str(e) if isinstance(e,AssertionError) else type(e).__name__),file=sys.stderr)
        sys.exit(1)
