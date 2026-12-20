"""Generate three deliberately synthetic RFM populations."""
import csv
from pathlib import Path
import sys

HEADER = ("InvoiceNo","StockCode","Description","Quantity","InvoiceDate","UnitPrice","CustomerID","Country")

def create(path, case):
    if case == "mixed":
        # day, frequency, price per invoice; includes ties in F and M.
        spec = [(1,5,10),(2,1,1),(3,1,2),(4,2,3),(5,2,3),
                (6,3,4),(7,1,1),(8,3,5),(9,4,5),(10,5,10)]
    elif case == "tied":
        spec = [(5,2,4)] * 3
    elif case == "single":
        spec = [(5,1,3)]
    else:
        raise ValueError(case)
    rows=[]
    for i,(day,f,price) in enumerate(spec,1):
        for j in range(f):
            invoice = "SHARED" if j == 0 else f"I{i}-{j}"
            stamp = f"2024-01-{day:02d}T12:00:00"
            customer = str(100+i)
            if case == "mixed" and i==10 and j==0:
                # Two real lines for one invoice, different dates/countries.
                rows.append((invoice,"X","First line","1","2024-01-09T12:00:00","5",customer,"Spain"))
                rows.append((invoice,"Y","Second line","1",stamp,"5",customer,"France"))
            else:
                rows.append((invoice,"X","Synthetic","1",stamp,str(price),customer,"France"))
    rows.append(rows[0])  # exact duplicate
    rows.extend([("C1","X","Cancelled","1","2024-03-01","999","101","France"),
                 ("M1","X","Missing customer","1","2024-04-01","999","","France")])
    with path.open("x", encoding="utf-8", newline="") as out:
        w=csv.writer(out); w.writerow(HEADER); w.writerows(rows)

if __name__=="__main__":
    create(Path(sys.argv[1]),sys.argv[2])
