"""Hər ölçməni ayrıca Linux prosesində apar."""
import json
import resource
import subprocess
import sys
from statistics import mean
from time import perf_counter
from src import methods, stream


def worker(name):
    start = perf_counter()
    if name == "stream":
        totals = stream.aggregate()[0]
    elif name == "pandas":
        totals = methods.chunks()
    else:
        totals = methods.sql()
    elapsed = perf_counter() - start
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    print(json.dumps([elapsed, rss, sorted((c, s, int(v)) for (c, s), v in totals.items())]))


def compare():
    expected = None
    for name in ("stream", "pandas", "duckdb"):
        times, memory = [], []
        for _ in range(3):
            raw = subprocess.check_output([sys.executable, "-m", "src.compare", name])
            seconds, rss, groups = json.loads(raw)
            if expected is None:
                expected = groups
            if groups != expected:
                raise ValueError(f"{name}: qruplar uyğun gəlmir")
            times.append(seconds)
            memory.append(rss)
        print(f"{name:8} mean={mean(times):.4f} s   mean peak RSS={mean(memory):.2f} MiB")
    print(f"OK: {len(expected)} groups, total={sum(v for _, _, v in expected)/100:.2f}")
    for category, store, cents in expected:
        print(f"{category:14} {store:18} {cents/100:12.2f}")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        compare()
    else:
        worker(sys.argv[1])
