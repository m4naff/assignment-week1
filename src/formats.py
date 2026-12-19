"""Eyni normallaşdırılmış cədvəl üzərində üç təkrarlı format testi."""
from pathlib import Path
from statistics import mean
from time import perf_counter
import duckdb
import pyarrow.parquet as pq
from src.stream import SOURCE


def measure(operation):
    times = []
    for _ in range(3):
        start = perf_counter()
        operation()
        times.append(perf_counter() - start)
    return mean(times)


def main():
    db = duckdb.connect(config={"threads": 2})
    db.execute(f"""
        CREATE TEMP TABLE sales AS
        SELECT id, category, store,
               replace(amount, ',', '.')::DECIMAL(18,2) AS amount, sold_at
        FROM read_csv('{SOURCE}', types={{'amount':'VARCHAR'}})
    """)
    count, total = db.execute("SELECT count(*), sum(amount) FROM sales").fetchone()
    print("Original CSV bytes:", Path(SOURCE).stat().st_size)
    print("Format                MB    Write(s)    Full(s)  Amount(s)")
    for name, options, reader in [
        ("clean.csv", "CSV, HEADER", "read_csv"),
        ("sales.jsonl", "JSON, ARRAY false", "read_json_auto"),
        ("snappy.parquet", "PARQUET, COMPRESSION snappy", "read_parquet"),
        ("zstd.parquet", "PARQUET, COMPRESSION zstd", "read_parquet"),
    ]:
        def write():
            db.execute(f"COPY sales TO '{name}' (FORMAT {options})")

        def read(columns):
            table = db.sql(f"SELECT {columns} FROM {reader}('{name}')").to_arrow_table()
            assert table.num_rows == count

        write_time = measure(write)
        full = measure(lambda: read("*"))
        amount = measure(lambda: read("amount"))
        check = db.execute(f"SELECT sum(amount::DECIMAL(18,2)) FROM {reader}('{name}')").fetchone()[0]
        assert check == total
        print(f"{name:16} {Path(name).stat().st_size/1e6:7.3f} {write_time:10.4f} {full:10.4f} {amount:10.4f}")
        if name.endswith(".parquet"):
            meta = pq.ParquetFile(name).metadata
            print("  groups:", meta.num_row_groups, "codec:", meta.row_group(0).column(3).compression)


if __name__ == "__main__":
    main()
