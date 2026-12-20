"""Reconcile local BI exports against SQL references; log aggregate-only counts."""
import csv
import json
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path

def read(root, name):
    with (root / (name + ".csv")).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))

def require(condition, label):
    if not condition:
        raise ValueError(label)

def unique(rows, key):
    keys = {r[key] for r in rows}
    require(len(keys) == len(rows) and "" not in keys, "dimension key uniqueness")
    return keys

def validate(root, scope):
    require(scope in {"synthetic", "uci"}, "unknown scope")
    facts = read(root, "FactSales")
    dims = {k: unique(read(root, table), k) for k, table in
            [("customer_key", "DimCustomer"), ("product_key", "DimProduct"), ("country_key", "DimCountry")]}
    require(bool(facts), "empty fact")
    unique(facts, "source_row")
    buyers, monthly = defaultdict(set), defaultdict(lambda: [0, set(), set(), 0])
    customer_mills = Counter()
    customer_last = {}
    total = units = 0
    for f in facts:
        require(all(f[k] in keys for k, keys in dims.items()), "orphan fact")
        customer, key = f["customer_key"], f["purchase_key"]
        require(key.startswith(customer + ":") and bool(key.split(":",1)[1]), "purchase identity")
        day = date.fromisoformat(f["sale_date"])
        mills, quantity = int(f["revenue_mills"]), int(f["quantity_units"])
        require(mills > 0 and quantity > 0, "positive facts")
        total += mills
        units += quantity
        buyers[customer].add(key)
        customer_mills[customer] += mills
        customer_last[customer] = max(day, customer_last.get(customer, day))
        m = monthly[day.replace(day=1).isoformat()]
        m[0] += mills
        m[1].add(customer)
        m[2].add(key)
        m[3] += 1
    require(total <= 2**53-1 and units <= 2**53-1, "Power Query exact integer range")
    actual = dict(sale_lines=len(facts), units=units, accepted_sales_mills=total,
                  customers=len(buyers), purchase_keys=sum(map(len,buyers.values())),
                  repeat_customers=sum(len(v)>1 for v in buyers.values()))
    finance = read(root, "FinanceReference")
    require(len(finance)==1, "finance shape")
    for k,v in actual.items():
        require(Decimal(finance[0][k]) == v, "finance: "+k)
    for k, formula in [("aov_proxy_mills", Decimal(total)/actual["purchase_keys"]),
                       ("repeat_customer_pct", Decimal(actual["repeat_customers"])*100/actual["customers"])]:
        require(abs(Decimal(finance[0][k])-formula)<=Decimal("0.0000005"), "finance ratio: "+k)
    require(set(buyers)==dims["customer_key"], "customer coverage")
    for row in read(root,"DimCustomer"):
        k=row["customer_key"]
        require(int(row["frequency"])==len(buyers[k]) and int(row["monetary_mills"])==customer_mills[k], "RFM totals")
        require(int(row["recency_days"])==(date.fromisoformat(row["snapshot_date"])-customer_last[k]).days, "RFM recency")
    refs=read(root,"MonthlyReference")
    require(set(monthly)<=unique(refs,"month_start"), "missing month")
    for row in refs:
        m=monthly[row["month_start"]]
        for k,v in zip(("accepted_sales_mills","customers","active_purchase_keys","sale_lines"),(m[0],len(m[1]),len(m[2]),m[3])):
            require(Decimal(row[k])==v,"monthly: "+k)
    quality=read(root,"QualityReference")
    require(len(quality)==1 and int(quality[0]["accepted"])==len(facts),"quality accepted")
    q=quality[0]
    require(sum(int(q[k]) for k in ("accepted","duplicate","missing_customer","non_sale","invalid"))==int(q["input_rows"]), "quality accounting")
    cohort=read(root,"CohortRetention")
    seen=set()
    sizes={}
    for row in cohort:
        k=(row["cohort_month"],int(row["month_age"]))
        require(k not in seen and 0<=k[1]<=12,"cohort key")
        seen.add(k)
        size=int(row["cohort_customers"])
        require(size>0 and sizes.setdefault(k[0],size)==size,"cohort size")
        if row["coverage_status"]=="censored":
            require(all(row[v]=="" for v in ("active_customers","revenue_mills","retention_pct")),"censored cell")
        else:
            require(row["coverage_status"] in {"boundary_month","within_span"},"coverage")
            n=int(row["active_customers"])
            require(0<=n<=size and abs(Decimal(row["retention_pct"])-Decimal(n)*100/size)<=Decimal("0.0000005"),"cohort ratio")
            if k[1]==0:
                require(n==size,"cohort month zero")
    require(len(seen)==13*len(sizes) and sum(sizes.values())==len(buyers),"cohort grid")
    if scope=="uci":
        baseline=json.loads((Path(__file__).resolve().parents[1]/"advanced_sql/phase8/evidence/uci-results.json").read_text())
        for k in ("accepted_sales_mills","customers","purchase_keys","repeat_customers"):
            require(actual[k]==baseline[k],"official baseline "+k)
        require(len(facts)==baseline["rows"]["accepted"] and len(dims["country_key"])==baseline["countries"],"official counts")
    return {"scope":scope,**actual,"months":len(refs),"cohort_cells":len(cohort)}

if __name__=="__main__":
    try:
        print(json.dumps(validate(Path(sys.argv[1]),sys.argv[2]),sort_keys=True))
    except (ValueError, KeyError, OSError, ArithmeticError, IndexError) as exc:
        # Never print a malformed field or private local path.
        print("BI validation failed: "+type(exc).__name__,file=sys.stderr)
        sys.exit(1)
