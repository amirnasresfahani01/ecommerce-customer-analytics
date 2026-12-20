"""Compare full-source dimension and purchase views against Python from raw CSV.
Only a small set of non-personal aggregate results is emitted.
"""
import csv
import json
import sys
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from retail_pipeline import FIELDS, parse_fact

def require(ok, label):
    if not ok:
        raise AssertionError(label)

def groups():
    return defaultdict(lambda: [0, 0, 0, set()])

def dense(values):
    return {v:i for i,v in enumerate(sorted(set(values), reverse=True),1)}

def read(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def verify(raw,out,scope):
    products=groups(); countries=groups()
    invoices=defaultdict(lambda: [0,0,set(),set(),set()])
    keys=defaultdict(lambda: [0,0,set(),None,None])
    customers=groups()
    seen=set()
    with raw.open(encoding="utf-8-sig",newline="") as f:
        for record in csv.DictReader(f,strict=True):
            if None in record or any(record[k] is None for k in FIELDS): continue
            row=tuple(record[k] for k in FIELDS)
            reason,fact=parse_fact(row)
            if reason!="accepted" or row in seen: continue
            seen.add(row)
            inv,day,c,country,mills=fact
            stock=record["StockCode"].strip();q=int(record["Quantity"])
            ts=datetime.fromisoformat(record["InvoiceDate"].strip())
            a=products[stock];a[0]+=1;a[1]+=mills;a[2]+=q;a[3].add(c)
            a=countries[country];a[0]+=1;a[1]+=mills;a[3].add(c)
            a=invoices[inv];a[0]+=1;a[1]+=mills;a[2].add(c);a[3].add(day);a[4].add(country)
            a=keys[c,inv];a[0]+=1;a[1]+=mills;a[2].add(country)
            a[3]=ts if a[3] is None else min(a[3],ts);a[4]=ts if a[4] is None else max(a[4],ts)
            a=customers[c];a[0]+=1;a[1]+=mills;a[3].add(inv)
    del seen
    def check(view,key,expected,actual_value):
        rows=read(out/(view+".csv"));got={}
        for r in rows:
            k=key(r);require(k not in got,view+" duplicate key");got[k]=actual_value(r)
        require(got==expected,view+" parity")
        return len(got)
    ints=lambda r,cols: tuple(int(Decimal(r[k])) for k in cols)
    ranks=dense(a[1] for a in products.values())
    checked={}
    checked["product_rank"]=check("product_rank",lambda r:r["stock_code"],
        {k:(a[0],a[2],len(a[3]),a[1],ranks[a[1]]) for k,a in products.items()},
        lambda r:ints(r,("sale_lines","units","customers","revenue_mills","revenue_rank")))
    checked["invoice_profile"]=check("invoice_profile",lambda r:r["invoice_no"],
        {k:(a[0],len(a[2]),len(a[3]),len(a[4]),a[1]) for k,a in invoices.items()},
        lambda r:ints(r,("sale_lines","distinct_customers","distinct_dates","distinct_countries","revenue_mills")))
    checked["customer_invoice"]=check("customer_invoice",lambda r:(r["customer_id"],r["invoice_no"]),
        {k:(a[0],len(a[2]),a[1],a[3],a[4]) for k,a in keys.items()},
        lambda r:ints(r,("sale_lines","distinct_countries","revenue_mills"))+
        (datetime.fromisoformat(r["first_line_ts"]),datetime.fromisoformat(r["last_line_ts"])))
    # Country purchase keys may be shared across countries but count once within each country.
    country_keys=defaultdict(set)
    for k,a in keys.items():
        for g in a[2]:country_keys[g].add(k)
    ranks=dense(a[1] for a in countries.values())
    checked["country_rank"]=check("country_rank",lambda r:r["country_name"],
        {k:(a[0],len(a[3]),len(country_keys[k]),a[1],ranks[a[1]]) for k,a in countries.items()},
        lambda r:ints(r,("sale_lines","customers","purchase_keys","revenue_mills","revenue_rank")))
    total=sum(a[1] for a in customers.values());n=len(customers);ranks=dense(a[1] for a in customers.values())
    checked["customer_summary"]=check("customer_summary",lambda r:r["customer_id"],
        {k:(len(a[3]),a[0],a[1],a[1]*n>total,ranks[a[1]]) for k,a in customers.items()},
        lambda r:ints(r,("purchase_keys","sale_lines","revenue_mills"))+(r["above_mean"]=="t",int(r["revenue_rank"])))
    # Aggregate-only output. Suppress products with fewer than ten observed buyers.
    top=[{"stock_code":k,"sales_mills":a[1],"customers":len(a[3])}
        for k,a in sorted(products.items(),key=lambda x:(-x[1][1],x[0])) if len(a[3])>=10][:10]
    result={"scope":scope,"all_compared_equal":True,"checks":checked,
        "distinct_stock_codes":len(products),"distinct_invoice_ids":len(invoices),
        "multi_customer_invoice_ids":sum(len(a[2])>1 for a in invoices.values()),
        "multi_date_invoice_ids":sum(len(a[3])>1 for a in invoices.values()),
        "multi_country_invoice_ids":sum(len(a[4])>1 for a in invoices.values()),
        "multi_month_purchase_keys":sum(a[3].strftime("%Y-%m")!=a[4].strftime("%Y-%m") for a in keys.values()),
        "total_units":sum(a[2] for a in products.values()),"accepted_sales_mills":total,
        "top_products_min_10_buyers":top}
    (out/"dimension-summary.json").write_text(json.dumps(result,indent=2)+"\n")
    print("DIMENSION_RESULT "+json.dumps(result,sort_keys=True))

if __name__=="__main__":
    try: verify(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
    except Exception as e:
        print("Dimension verification failed: "+(str(e) if isinstance(e,AssertionError) else type(e).__name__),file=sys.stderr)
        sys.exit(1)
