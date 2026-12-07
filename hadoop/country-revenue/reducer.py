#!/usr/bin/env python3
"""Aggregate sorted country revenues without binary floating-point rounding."""
from decimal import Decimal, InvalidOperation
import sys


def main():
    current = None
    total = Decimal(0)
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            country, value = line.rstrip("\r\n").split("\t")
            revenue = Decimal(value)
            if not country or not revenue.is_finite():
                raise ValueError
        except (ValueError, InvalidOperation):
            raise SystemExit("Invalid mapper record") from None
        if current is not None and country < current:
            raise SystemExit("Mapper output must be sorted by country")
        if country != current:
            if current is not None:
                print(f"{current}\t{total:f}")
            current, total = country, Decimal(0)
        total += revenue
    if current is not None:
        print(f"{current}\t{total:f}")


if __name__ == "__main__":
    main()
