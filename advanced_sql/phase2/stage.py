"""CSV transport only. Business decisions belong to PostgreSQL."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

FIELDS = ("InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate",
          "UnitPrice", "CustomerID", "Country")
HEADER = ("source_row", "source_sha256", "shape_valid", "raw_record",
          "invoice", "stock", "description", "quantity", "stamp", "price", "customer", "country")


def stage(source, target):
    payload = source.read_bytes()
    digest = hashlib.sha256(payload).hexdigest()
    with io.TextIOWrapper(io.BytesIO(payload), encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader, None)
        if not header or any(header.count(k) != 1 for k in FIELDS):
            raise ValueError("Required header fields must occur exactly once")
        positions = [header.index(k) for k in FIELDS]
        with target.open("x", encoding="utf-8", newline="") as out:
            writer = csv.writer(out, quoting=csv.QUOTE_ALL)
            writer.writerow(HEADER)
            ordinal = 0
            for record in reader:
                if not record:  # csv.DictReader skips blank records
                    continue
                ordinal += 1
                valid = len(record) == len(header)
                values = [record[i] for i in positions] if valid else [""] * 8
                writer.writerow((ordinal, digest, valid,
                                 json.dumps(record, ensure_ascii=False), *values))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("target", type=Path)
    a = p.parse_args()
    stage(a.source, a.target)
