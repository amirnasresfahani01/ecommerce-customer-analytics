"""Independent Python aggregation from raw synthetic rows, not SQL exports."""
import csv
import json
import sys
from collections import defaultdict
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from retail_pipeline import FIELDS, parse_fact


def read(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def groups(rows, key):
    out = defaultdict(list)
    for r in rows:
        out[key(r)].append(r)
    return out


def total(rows):
    return sum(r["mills"] for r in rows)


def unique(rows, key):
    return len({key(r) for r in rows})


def purchase(r):
    return r["customer"], r["invoice"]


def ranks(totals):
    return {v: i for i,v in enumerate(sorted(set(totals), reverse=True),1)}


def next_month(m):
    year, month = map(int,m[:7].split("-"))
    return f"{year + (month == 12):04d}-{month % 12 + 1:02d}-01"


def canonical(value):
    if value is None:
        return ""
    if isinstance(value, bool):
        return "t" if value else "f"
    return str(value)


def compare(path, expected, key, numerics=()):
    actual = read(path)
    def normalize(row):
        return {k: (Decimal(v) if k in numerics and v != "" else v) for k,v in row.items()}
    want = [normalize({k:canonical(v) for k,v in r.items()}) for r in expected]
    got = [normalize(r) for r in actual]
    if sorted(got,key=key) != sorted(want,key=key):
        raise AssertionError(f"{path.name}: {got!r} != {want!r}")
    return len(got)


def verify(raw, output):
    rows, seen = [], set()
    for rec in read(raw):
        values = tuple(rec[k] for k in FIELDS)
        reason, fact = parse_fact(values)
        if reason != "accepted" or values in seen:
            continue
        seen.add(values)
        invoice, day, customer, country, mills = fact
        ts = datetime.fromisoformat(rec["InvoiceDate"].strip())
        rows.append(dict(invoice=invoice, day=day, customer=customer, country=country,
                         stock=rec["StockCode"].strip(), mills=mills,
                         quantity=int(rec["Quantity"]), month=day[:7]+"-01", ts=ts))
    assert len(rows)==10 and total(rows)==19000
    checked={}
    for field, column, view in [("country","country_name","country_rank"),("stock","stock_code","product_rank")]:
        g=groups(rows,lambda r:r[field])
        rank=ranks(total(v) for v in g.values())
        expected=[]
        for k,v in g.items():
            row={column:k,"sale_lines":len(v),"customers":unique(v,lambda r:r["customer"]),
                 "revenue_mills":total(v),"revenue_rank":rank[total(v)]}
            if field=="country": row["purchase_keys"]=unique(v,purchase)
            else: row["units"]=sum(r["quantity"] for r in v)
            expected.append(row)
        checked[view]=compare(output/(view+".csv"),expected,lambda r:r[column],
                             ("sale_lines","customers","revenue_mills","revenue_rank","purchase_keys","units"))

    g=groups(rows,lambda r:r["invoice"])
    expected=[dict(invoice_no=k,sale_lines=len(v),distinct_customers=unique(v,lambda r:r["customer"]),
                   distinct_dates=unique(v,lambda r:r["day"]),distinct_countries=unique(v,lambda r:r["country"]),
                   revenue_mills=total(v)) for k,v in g.items()]
    checked["invoice_profile"]=compare(output/"invoice_profile.csv",expected,lambda r:r["invoice_no"],
                                       ("sale_lines","distinct_customers","distinct_dates","distinct_countries","revenue_mills"))
    g=groups(rows,purchase)
    expected=[dict(customer_id=k[0],invoice_no=k[1],sale_lines=len(v),
                   distinct_countries=unique(v,lambda r:r["country"]),revenue_mills=total(v),
                   first_line_ts=min(r["ts"] for r in v).isoformat(sep=" "),
                   last_line_ts=max(r["ts"] for r in v).isoformat(sep=" ")) for k,v in g.items()]
    checked["customer_invoice"]=compare(output/"customer_invoice.csv",expected,lambda r:(r["customer_id"],r["invoice_no"]),
                                        ("sale_lines","distinct_countries","revenue_mills"))
    g=groups(rows,lambda r:r["customer"])
    rank=ranks(total(v) for v in g.values())
    expected=[dict(customer_id=k,purchase_keys=unique(v,purchase),sale_lines=len(v),
                   revenue_mills=total(v),above_mean=total(v)*len(g)>total(rows),
                   revenue_rank=rank[total(v)]) for k,v in g.items()]
    checked["customer_summary"]=compare(output/"customer_summary.csv",expected,lambda r:r["customer_id"],
                                       ("purchase_keys","sale_lines","revenue_mills","revenue_rank"))
    g=groups(rows,lambda r:r["month"])
    months=[]; m=min(g)
    while m<=max(g):
        months.append(m); m=next_month(m)
    expected=[]; running=0
    values=[total(g[m]) for m in months]
    for i,m in enumerate(months):
        v=g[m]; amount=values[i]; running+=amount
        prev=values[i-1] if i else None
        following=values[i+1] if i+1<len(values) else None
        expected.append(dict(month_start=m,sale_lines=len(v),customers=unique(v,lambda r:r["customer"]),
            active_purchase_keys=unique(v,purchase),revenue_mills=amount,previous_mills=prev,next_mills=following,
            running_mills=running,change_mills=None if prev is None else amount-prev,
            mom_pct=None if not prev else (Decimal(amount-prev)*100/Decimal(prev)).quantize(Decimal(".000001"),rounding=ROUND_HALF_UP)))
    checked["monthly_trends"]=compare(output/"monthly_trends.csv",expected,lambda r:r["month_start"],
        ("sale_lines","customers","active_purchase_keys","revenue_mills","previous_mills","next_mills","running_mills","change_mills","mom_pct"))
    print(json.dumps({"synthetic":True,"accepted_lines":len(rows),"revenue_mills":total(rows),
                      "views_checked":checked,"monthly_mills":dict(zip(months,values)),"python_parity":True},sort_keys=True))


if __name__=="__main__":
    verify(Path(sys.argv[1]),Path(sys.argv[2]))
