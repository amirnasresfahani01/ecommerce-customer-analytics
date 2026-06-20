#!/usr/bin/env python3

import csv
import sys

reader = csv.DictReader(sys.stdin)

for row in reader:
    try:
        country = row["Country"]
        revenue = float(row["Quantity"]) * float(row["UnitPrice"])

        print(f"{country}\t{revenue}")

    except:
        continue
