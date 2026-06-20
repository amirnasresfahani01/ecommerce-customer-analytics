#!/usr/bin/env python3

import sys

current_country = None
current_total = 0

for line in sys.stdin:

    country, revenue = line.strip().split("\t")
    revenue = float(revenue)

    if current_country == country:
        current_total += revenue

    else:

        if current_country:
            print(f"{current_country}\t{current_total}")

        current_country = country
        current_total = revenue

if current_country:
    print(f"{current_country}\t{current_total}")
