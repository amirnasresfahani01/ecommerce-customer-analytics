#!/usr/bin/env python3
"""Emit country and exact decimal revenue for clean retail CSV records."""
import csv
from decimal import Decimal, InvalidOperation
import sys

HEADER = [
    "InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate",
    "UnitPrice", "CustomerID", "Country", "Revenue",
]


def main():
    skipped = 0
    fields = ("Country", "Quantity", "UnitPrice")
    width = len(HEADER)
    country_column, quantity_column, price_column = (HEADER.index(field) for field in fields)
    for position, row in enumerate(csv.reader(sys.stdin)):
        if position == 0 and row:
            row[0] = row[0].removeprefix("\ufeff")
            if set(fields).issubset(row):
                if any(row.count(field) != 1 for field in fields):
                    raise SystemExit("Ambiguous retail CSV header")
                width = len(row)
                country_column, quantity_column, price_column = (row.index(field) for field in fields)
                continue
            if row[0] == HEADER[0]:
                raise SystemExit("Unexpected retail CSV header")
        try:
            if len(row) != width:
                raise ValueError
            country = row[country_column].strip()
            quantity = int(row[quantity_column])
            price = Decimal(row[price_column])
            if not country or any(character in country for character in "\t\r\n") or not price.is_finite():
                raise ValueError
            revenue = quantity * price
        except (ValueError, InvalidOperation):
            skipped += 1
            continue
        print(f"{country}\t{revenue:f}")
    if skipped:
        print(f"Skipped malformed sales rows: {skipped}", file=sys.stderr)


if __name__ == "__main__":
    main()
