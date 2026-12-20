"""Independent exact decimal reference using raw pipeline, not SQL facts."""
import csv
import json
import sys
import tempfile
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from retail_pipeline import run

def read(p):
    with p.open(newline="",encoding="utf-8") as f:
        return list(csv.DictReader(f))

def month(d):
    y,m=map(int,d[:7].split("-"))
    return y*12+m-1

def fmt(m):
    y,n=divmod(m,12)
    return f"{y:04d}-{n+1:02d}-01"

def rnd(n,d=1):
    return None if d==0 else (Decimal(n)/Decimal(d)).quantize(Decimal(".000001"),rounding=ROUND_HALF_UP)

def compare(out,name,expected,key):
    actual=read(out/(name+".csv"))
    def normalize(row):
        return {k:"" if v is None else ("t" if v else "f") if isinstance(v,bool) else
                str(Decimal(str(v)).normalize()) if isinstance(v,(Decimal,int)) else v for k,v in row.items()}
    def norm_actual(r,w):
        return {k:str(Decimal(v).normalize()) if v!="" and isinstance(w[k],(Decimal,int)) and not isinstance(w[k],bool) else v for k,v in r.items()}
    want=sorted(expected,key=key)
    got=sorted(actual,key=key)
    assert len(got)==len(want),name
    assert [norm_actual(a,w) for a,w in zip(got,want)]==[normalize(w) for w in want],name
    return len(got)

def verify(raw,out,case):
    with tempfile.TemporaryDirectory() as d:
        target=Path(d)/"baseline"
        report=run(raw,target)
        facts=read(target/"accepted_facts.csv")
    # Both reused fixtures have unit quantity on every accepted line.
    assert case in ("mixed","single")
    by_c=defaultdict(list); by_m=defaultdict(list); by_i=defaultdict(list); by_key=defaultdict(list)
    for r in facts:
        by_c[r["customer_id"]].append(r)
        by_m[month(r["invoice_date"])].append(r)
        by_i[r["invoice"]].append(r)
        by_key[r["customer_id"],r["invoice"]].append(r)
    def total(rows): return sum(int(r["revenue_mills"]) for r in rows)
    def keys(rows): return len({(r["customer_id"],r["invoice"]) for r in rows})
    def customers(rows): return len({r["customer_id"] for r in rows})
    def distinct(rows,k): return len({r[k] for r in rows})
    def multi(groups,k): return sum(distinct(v,k)>1 for v in groups.values())
    lo,hi=min(by_m),max(by_m)
    value=total(facts); n=len(by_c); k=len(by_key)
    repeat=sum(keys(v)>1 for v in by_c.values())
    kpi=dict(sale_lines=len(facts),units=len(facts),accepted_sales_mills=value,customers=n,purchase_keys=k,
             repeat_customers=repeat,aov_proxy_mills=rnd(value,k),sales_per_customer_mills=rnd(value,n),
             repeat_customer_pct=rnd(repeat*100,n))
    profile=dict(invoice_ids=len(by_i),multi_customer_invoice_ids=multi(by_i,"customer_id"),
                 multi_date_invoice_ids=multi(by_i,"invoice_date"),multi_country_invoice_ids=multi(by_i,"country"),
                 purchase_keys=k,multi_month_purchase_keys=sum(len({month(r["invoice_date"]) for r in v})>1 for v in by_key.values()))
    checked={}
    checked["finance_kpi"]=compare(out,"finance_kpi",[kpi],lambda r:0)
    checked["purchase_key_profile"]=compare(out,"purchase_key_profile",[profile],lambda r:0)
    monthly=[]; running=0; prev=None
    for m in range(lo,hi+1):
        v=by_m[m]; a=total(v); running+=a; active=keys(v); c=customers(v)
        monthly.append(dict(month_start=fmt(m),sale_lines=len(v),customers=c,active_purchase_keys=active,
            accepted_sales_mills=a,active_key_value_mills=rnd(a,active),sales_per_customer_mills=rnd(a,c),
            running_mills=running,mom_pct=None if not prev else rnd((a-prev)*100,prev)))
        prev=a
    checked["monthly_finance_kpi"]=compare(out,"monthly_finance_kpi",monthly,lambda r:r["month_start"])
    hist=[]; scenario=[]; sums=defaultdict(Decimal); tiers=defaultdict(list)
    for c,v in by_c.items():
        months={month(r["invoice_date"]) for r in v}; exposure=hi-min(months)+1; a=total(v)
        hist.append(dict(customer_id=c,first_month=fmt(min(months)),last_active_month=fmt(max(months)),
            active_months=len(months),purchase_keys=keys(v),observed_sales_mills=a,
            observation_end_month=fmt(hi),exposure_months=exposure,monthly_run_rate_mills=rnd(a,exposure)))
        tiers[a].append(c)
        for label,factor in [("low",Decimal(".5")),("base",Decimal("1")),("high",Decimal("1.5"))]:
            projection=rnd(a*12*factor,exposure); sums[label]+=projection
            scenario.append(dict(customer_id=c,scenario=label,multiplier=factor,horizon_months=12,projected_sales_mills=projection))
    checked["historical_customer_value"]=compare(out,"historical_customer_value",hist,lambda r:r["customer_id"])
    checked["customer_value_scenario"]=compare(out,"customer_value_scenario",scenario,lambda r:(r["customer_id"],r["scenario"]))
    summary=[dict(scenario=l,multiplier=f,horizon_months=12,customers=n,projected_sales_mills=sums[l])
             for l,f in [("low",Decimal(".5")),("base",Decimal("1")),("high",Decimal("1.5"))]]
    checked["value_scenario_summary"]=compare(out,"value_scenario_summary",summary,lambda r:r["scenario"])
    pareto=[]; nc=0; rev=0
    for a,v in sorted(tiers.items(),reverse=True):
        include=nc*5<n; nc+=len(v); rev+=a*len(v)
        pareto.append(dict(tier_customer_sales_mills=a,customers=len(v),tier_sales_mills=a*len(v),total_customers=n,
            total_sales_mills=value,cumulative_customers=nc,cumulative_sales_mills=rev,
            cumulative_customer_pct=rnd(nc*100,n),cumulative_sales_pct=rnd(rev*100,value),in_top20_with_ties=include))
    checked["customer_value_pareto"]=compare(out,"customer_value_pareto",pareto,lambda r:Decimal(r["tier_customer_sales_mills"]))
    if case=="mixed":
        assert (value,n,k,repeat)==(19000,4,7,3)
        assert profile["multi_month_purchase_keys"]==1 and profile["multi_customer_invoice_ids"]==1
        assert sums=={"low":Decimal(52500),"base":Decimal(105000),"high":Decimal(157500)}
        assert len(tiers)==2 and len(tiers[4000])==3
        assert monthly[1]["active_key_value_mills"] is None
    else:
        assert (value,n,k,repeat)==(3000,1,1,0) and sums["base"]==36000
    print(json.dumps({"case":case,"python_parity":True,"views_checked":checked,"kpi":kpi,
        "profile":profile,"scenario_mills":sums,"pareto":pareto},default=str,sort_keys=True))

if __name__=="__main__":
    verify(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
