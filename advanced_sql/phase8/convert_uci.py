"""Convert official UCI workbook; compare old CSV content without printing source rows."""
import csv
import hashlib
import json
import sys
import zipfile
from datetime import datetime
from decimal import Decimal
from itertools import zip_longest
from pathlib import Path
from openpyxl import load_workbook
from retail_pipeline import FIELDS

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def normalize(row):
    if len(row)!=8: raise ValueError("Unexpected row width")
    a=list(row)
    for i in (3,5,6):
        if a[i]!="": a[i]=Decimal(a[i])
    a[4]=datetime.fromisoformat(a[4])
    return tuple(a)

def main(archive,out,legacy):
    with zipfile.ZipFile(archive) as z:
        names=[n for n in z.namelist() if n.rsplit("/",1)[-1]=="Online Retail.xlsx"]
        if len(names)!=1 or z.getinfo(names[0]).file_size>100_000_000:
            raise ValueError("Unexpected UCI archive structure")
        workbook=out/"source.xlsx"
        with z.open(names[0]) as src, workbook.open("xb") as dst:
            import shutil
            shutil.copyfileobj(src,dst)
    w=load_workbook(workbook,read_only=True,data_only=True)
    if len(w.sheetnames)!=1: raise ValueError("Unexpected workbook sheet count")
    source=out/"raw.csv"; n=0
    try:
        rows=w.active.iter_rows(values_only=True)
        if tuple(next(rows))!=FIELDS: raise ValueError("Unexpected workbook headers")
        with source.open("x",encoding="utf-8",newline="") as f:
            writer=csv.writer(f);writer.writerow(FIELDS)
            for row in rows:
                if len(row)!=8 or not isinstance(row[4],datetime): raise ValueError("Unexpected workbook row structure")
                writer.writerow(["" if v is None else v.isoformat(sep=" ") if isinstance(v,datetime) else str(v) for v in row])
                n+=1
    finally:
        w.close()
    if n!=541909: raise ValueError("Unexpected official row count")
    # Only content equivalence under documented normalization, not source acquisition history.
    mismatches=0; compared=0
    with source.open(encoding="utf-8",newline="") as a, legacy.open(encoding="utf-8-sig",newline="") as b:
        ra,rb=csv.DictReader(a,strict=True),csv.DictReader(b,strict=True)
        if not rb.fieldnames or any(rb.fieldnames.count(k)!=1 for k in FIELDS):
            raise ValueError("Unexpected legacy headers")
        for x,y in zip_longest(ra,rb):
            compared+=1
            if x is None or y is None:
                mismatches+=1;continue
            try:
                same=normalize([x[k] for k in FIELDS])==normalize([y[k] for k in FIELDS])
            except (ValueError,TypeError,ArithmeticError):
                same=False
            mismatches+=not same
    evidence={"source":"https://archive.ics.uci.edu/static/public/352/online%2Bretail.zip",
        "doi":"10.24432/C5BW33","license":"CC BY 4.0","archive_sha256":sha(archive),
        "workbook_sha256":sha(workbook),"converted_csv_sha256":sha(source),
        "legacy_csv_sha256":sha(legacy),"official_rows":n,"ordered_rows_compared":compared,
        "normalized_row_mismatches":mismatches,"legacy_ordered_content_equivalent":mismatches==0,
        "conversion":"openpyxl read_only/data_only; None to empty; datetime ISO; other values str; no filtering"}
    (out/"provenance.json").write_text(json.dumps(evidence,indent=2)+"\n")
    print("PROVENANCE "+json.dumps(evidence,sort_keys=True))

if __name__=="__main__":
    main(*(Path(x) for x in sys.argv[1:]))
