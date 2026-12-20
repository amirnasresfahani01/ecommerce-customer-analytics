"""Create explicitly synthetic raw test data, including invalid records."""
import csv
from pathlib import Path
import sys

HEADER = ("InvoiceNo","StockCode","Description","Quantity","InvoiceDate","UnitPrice","CustomerID","Country")
def row(i="A1", stock="X", desc="Sample", q="2", t="2024-01-01T10:15:00", p="0.101", c="10", country="France"):
    return (i, stock, desc, q, t, p, c, country)

first = row()
rows = [
    first, first,
    row(stock="Y", desc="Comma, and newline\nsynthetic", q="1", p=".202"),
    row(i="A2", q="1", p="1e-3", c="10.0"),
    row(i="A2", desc="Different description", q="1", p="1e-3", c="10.0"),
    row(i="B1", q="1", p="1", c="11", country="Spain", t="2024-02-29"),
    row(c="", p="bad"), row(i="C1"), row(q="-1"), row(p="0"),
    row(t="2024-02-30"), row(t="2024-01-01T00:00:00+00:00"),
    row(t="2024-01-01T24:00:00"), row(p="NaN"), row(p="0.0001"),
    row(p="0.1000"), row(c="10.5"), row(c="10000000000000000"),
    row(q="abc"), row(stock=""), row(p="9223372036854775.808",q="1"),
    row()[:-1], row()+("extra",),
    row(i=" A1 ",q=" 2 ",c=" 10 ",country=" France "),
    row(i="B2", desc="", q="1", p="+2.00", c="11", country="Spain"),
    row(i="B3", q="1", p="1.25", c="11", country="Spain",t="2024-03-01 09:00"),
    row(i="C2", c="bad"), row(i="C3", p="0.0001"),
    row(i="B4", q="+1",p="1E+1",c="1.1e1",country="Spain"),
    row(i="B5",p="0.01",q="1",c="11",country="Spain",t="2024-03-01T09:00:01.123456"),
]
with Path(sys.argv[1]).open("x",encoding="utf-8",newline="") as f:
    w=csv.writer(f); w.writerow(HEADER); w.writerows(rows)
