"""CSV sətirlərini yaddaşa yığmadan məbləğləri qəpiklə topla."""
import csv
from collections import Counter
from decimal import Decimal

SOURCE = "sales_2026201217.csv"


def rows():
    with open(SOURCE, encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        assert next(reader) == ["id", "category", "store", "amount", "sold_at"]
        for _, category, store, raw, _ in reader:
            value = Decimal(raw.replace(",", ".")) * 100
            if value != int(value):
                raise ValueError(raw)
            yield (category, store), int(value), "," in raw


def aggregate():
    totals = Counter()
    fixed = impact = count = 0
    for key, cents, changed in rows():
        count += 1
        totals[key] += cents
        if changed:
            fixed += 1
            impact += cents
    return totals, count, fixed, impact


if __name__ == "__main__":
    import tracemalloc
    tracemalloc.start()
    totals, count, fixed, impact = aggregate()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print(f"rows={count} groups={len(totals)} total={sum(totals.values()) / 100:.2f}")
    print(f"fixed={fixed} recovered={impact / 100:.2f} peak={peak} bytes")
