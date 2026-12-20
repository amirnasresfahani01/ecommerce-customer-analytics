"""Synthetic edge cases for SQL views; no original customer data."""
import csv
import sys
from pathlib import Path

HEADER = ("InvoiceNo","StockCode","Description","Quantity","InvoiceDate","UnitPrice","CustomerID","Country")
def line(invoice, stock, price, customer, country, stamp, desc="Synthetic"):
    return (invoice, stock, desc, "1", stamp, price, customer, country)

first = line("A1","X","1.000","10","France","2024-01-03T10:00:00")
rows = [
    first, first,
    line("A1","Y","2.000","10","France","2024-01-03T10:00:00"),
    line("A1","X","1.000","20","Spain","2024-01-04"),
    line("A2","Z","3.000","20","Spain","2024-01-05"),
    line("A2","Z","3.000","20","Spain","2024-01-05",desc="Different description"),
    line("A1","X","1.000","10","Spain","2024-03-01"),
    line("B1","Y","2.000","30","France","2024-03-02"),
    line("B2","W","2.000","30","France","2024-03-02"),
    line("B3","V","2.000","40","Germany","2024-04-01"),
    line("B4","U","2.000","40","Germany","2024-04-01"),
    line("C1","X","999","10","France","2024-02-01"),
    line("B5","X","999","","France","2024-02-01"),
]
with Path(sys.argv[1]).open("x", encoding="utf-8", newline="") as f:
    w=csv.writer(f); w.writerow(HEADER); w.writerows(rows)
