"""Build country revenue and customer RFM reports from Online Retail CSV."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path

FIELDS = ("InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate",
          "UnitPrice", "CustomerID", "Country")
FACT_FIELDS = ("invoice", "invoice_date", "customer_id", "country", "revenue_mills")
MAX_REVENUE_MILLS = 2 ** 63 - 1


@dataclass
class Customer:
    last_date: str = ""
    invoices: set[str] = field(default_factory=set)
    revenue_mills: int = 0


def parse_fact(row):
    invoice, stock, _, quantity, stamp, price, customer, country = (v.strip() for v in row)
    if not customer:
        return "missing_customer", None
    if not invoice or not stock or not country:
        return "invalid", None
    try:
        quantity = int(quantity)
        price = Decimal(price)
        customer = Decimal(customer)
        stamp = datetime.fromisoformat(stamp)
        if (stamp.date() == date.max or stamp.tzinfo is not None
                or not price.is_finite() or not customer.is_finite()
                or customer <= 0 or customer.adjusted() > 15
                or customer != customer.to_integral_value()):
            return "invalid", None
        if invoice.upper().startswith("C") or quantity <= 0 or price <= 0:
            return "non_sale", None
        if price.as_tuple().exponent < -3 or price > MAX_REVENUE_MILLS:
            return "invalid", None
        revenue = quantity * int(price * 1000)
        if revenue > MAX_REVENUE_MILLS:
            return "invalid", None
        return "accepted", (invoice, stamp.date().isoformat(), str(int(customer)), country, revenue)
    except (ValueError, InvalidOperation):
        return "invalid", None


def collect(input_path, facts_path):
    countries = Counter()
    customers = defaultdict(Customer)
    stats = Counter()
    seen = set()
    total = 0
    with input_path.open(encoding="utf-8-sig", newline="") as source, facts_path.open(
        "x", encoding="utf-8", newline=""
    ) as facts:
        reader = csv.DictReader(source, strict=True)
        if not reader.fieldnames or any(reader.fieldnames.count(key) != 1 for key in FIELDS):
            raise ValueError("Input must contain each Online Retail column exactly once")
        writer = csv.writer(facts)
        writer.writerow(FACT_FIELDS)
        for record in reader:
            stats["input_rows"] += 1
            if None in record or any(record[key] is None for key in FIELDS):
                stats["invalid"] += 1
                continue
            row = tuple(record[key] for key in FIELDS)
            reason, fact = parse_fact(row)
            if fact is None:
                stats[reason] += 1
                continue
            if row in seen:
                stats["duplicate"] += 1
                continue
            seen.add(row)
            invoice, day, customer, country, revenue = fact
            total += revenue
            if total > MAX_REVENUE_MILLS:
                raise ValueError("Aggregate revenue exceeds the signed 64-bit limit")
            countries[country] += revenue
            current = customers[customer]
            current.last_date = max(current.last_date, day)
            current.invoices.add(invoice)
            current.revenue_mills += revenue
            writer.writerow(fact)
            stats["accepted"] += 1
    if not customers:
        raise ValueError("No valid sales were accepted")
    return countries, customers, stats


def score(value, ordered):
    midrank_twice = bisect_left(ordered, value) + bisect_right(ordered, value)
    return 1 + (5 * midrank_twice) // (2 * len(ordered))


def segment(r, f, m):
    if min(r, f, m) >= 4:
        return "Champion"
    if min(r, f, m) >= 3:
        return "Loyal Customer"
    if r >= 3:
        return "Potential Loyalist"
    if r <= 2 and f >= 4:
        return "At Risk"
    return "Regular Customer"


def money(mills):
    return f"{mills // 1000}.{mills % 1000:03d}"


def write_csv(path, header, rows):
    with path.open("x", encoding="utf-8", newline="") as target:
        writer = csv.writer(target)
        writer.writerow(header)
        writer.writerows(rows)


def run(input_path, output_dir, verify_spark=False):
    output_dir.mkdir(parents=True, exist_ok=False)
    facts = output_dir / "accepted_facts.csv"
    countries, customers, stats = collect(input_path, facts)
    as_of = date.fromisoformat(max(c.last_date for c in customers.values())) + timedelta(days=1)
    rfm = {key: ((as_of - date.fromisoformat(c.last_date)).days, len(c.invoices), c.revenue_mills)
           for key, c in customers.items()}
    ranked = [sorted(values) for values in zip(*[(-r, f, m) for r, f, m in rfm.values()])]
    segments = Counter()
    customer_rows = []
    for key, (r, f, m) in sorted(rfm.items()):
        r_score, f_score, m_score = (score(v, values) for v, values in zip((-r, f, m), ranked))
        label = segment(r_score, f_score, m_score)
        segments[label] += 1
        customer_rows.append((key, r, f, money(m), r_score, f_score, m_score, label))
    write_csv(output_dir / "country_revenue.csv", ("country", "revenue"),
              ((key, money(value)) for key, value in sorted(countries.items(), key=lambda pair: (-pair[1], pair[0]))))
    write_csv(output_dir / "customer_rfm.csv",
              ("customer_id", "recency_days", "frequency", "monetary", "r_score", "f_score", "m_score", "segment"),
              customer_rows)
    write_csv(output_dir / "segment_counts.csv", ("segment", "customers"), sorted(segments.items()))
    if verify_spark:
        from spark.verify_pipeline import verify
        verify(facts, dict(countries), {key: (c.last_date, len(c.invoices), c.revenue_mills)
                                       for key, c in customers.items()})
    report = {
        "rows": {key: stats[key] for key in ("input_rows", "accepted", "duplicate",
                                            "missing_customer", "non_sale", "invalid")},
        "snapshot_date": as_of.isoformat(), "countries": len(countries), "customers": len(customers),
        "revenue": money(sum(countries.values())), "spark_parity": True if verify_spark else None,
    }
    (output_dir / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("data/raw/online_retail.csv"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--verify-spark", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.input, args.output_dir, args.verify_spark), indent=2))
    except (OSError, ValueError, csv.Error, ImportError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
