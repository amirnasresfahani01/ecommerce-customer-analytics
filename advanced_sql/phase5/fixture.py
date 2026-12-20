"""Synthetic fixtures with cross-year gaps, reactivation and single-month coverage."""
import csv
import sys
from pathlib import Path

HEADER=("InvoiceNo","StockCode","Description","Quantity","InvoiceDate","UnitPrice","CustomerID","Country")

def create(path, case):
    def row(inv,c,day,price="1",stock="X",country="France"):
        return (inv,stock,"Synthetic","1",day,price,str(c),country)
    if case=="cross_year":
        rows=[
            row("SHARED",1,"2023-12-20","2"),
            row("SHARED",1,"2023-12-20","3","Y"),
            row("SHARED",2,"2023-12-21"),
            row("D3",3,"2023-12-30"),
            row("SHARED",1,"2024-01-03","4",country="Spain"),
            row("J4",4,"2024-01-05"),
            row("J5",5,"2024-01-07"),
            row("J5",5,"2024-01-07","2","Y"),
            row("M1",1,"2024-03-02"),
            row("M2",2,"2024-03-03"),
            row("M4",4,"2024-03-04"),
            row("M6",6,"2024-03-05"),
            row("A2",2,"2024-04-04"),
            row("A5",5,"2024-04-05"),
            row("A7",7,"2024-04-06"),
        ]
        rows += [rows[0], row("C1",1,"2024-06-01","999"),
                 row("MISSING","","2024-07-01","999"),row("Z",9,"2023-11-01","0")]
    elif case=="single":
        rows=[row("A",1,"2024-02-10"),row("A",1,"2024-02-10","2","Y"),
              row("B",2,"2024-02-11"),row("C1",1,"2024-03-01")]
    else:
        raise ValueError(case)
    with path.open("x",encoding="utf-8",newline="") as out:
        w=csv.writer(out);w.writerow(HEADER);w.writerows(rows)

if __name__=="__main__":
    create(Path(sys.argv[1]),sys.argv[2])
