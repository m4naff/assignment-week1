from collections import Counter
from src.stream import SOURCE


def chunks(size=50000):
    import pandas as pd
    result = Counter()
    for frame in pd.read_csv(SOURCE, chunksize=size, dtype={"amount": "string"},
                             usecols=["category", "store", "amount"]):
        amounts = frame.amount.str.replace(",", ".", regex=False)
        frame["cents"] = (pd.to_numeric(amounts) * 100).round().astype("int64")
        result.update(frame.groupby(["category", "store"]).cents.sum().to_dict())
    return result


def sql():
    import duckdb
    with duckdb.connect(config={"threads": 2}) as db:
        rows = db.execute(f"""
            SELECT category, store,
                   sum(replace(amount, ',', '.')::DECIMAL(18,2) * 100)
            FROM read_csv('{SOURCE}', types={{'amount':'VARCHAR'}})
            GROUP BY category, store
        """).fetchall()
    return {(category, store): int(value) for category, store, value in rows}
