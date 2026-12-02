"""Compare folded and plain indexing using the exact same 20 workloads/quanta."""
import csv
from pathlib import Path
from statistics import geometric_mean

HERE = Path(__file__).resolve().parent


def load(file):
    with file.open() as stream:
        rows = list(csv.DictReader(stream))
    by_key = {(r["workload"], r["quantum"], r["mode"]): r for r in rows}
    if len(by_key) != len(rows) or len(rows) != 40:
        raise ValueError(f"Expected 40 distinct runs in {file}")
    return by_key


def compare(a, mode_a, b, mode_b):
    ratios = []
    for workload, quantum, mode in a:
        if mode != mode_a:
            continue
        left = a[workload, quantum, mode_a]
        right = b[workload, quantum, mode_b]
        for key in ("checksum", "instructions", "hot_branches", "branches", "switches",
                    "btb_entries", "ras_entries", "tasks", "iterations"):
            if left[key] != right[key]:
                raise ValueError(f"Unequal {key}, workload {workload}, quantum {quantum}")
        ratios.append(int(right["cycles"]) / int(left["cycles"]))
    wins = sum(r < 1 for r in ratios)
    ties = ratios.count(1)
    print(f"{100*(1-geometric_mean(ratios)):+.5f}%    {wins}/{len(ratios)-wins-ties}/{ties}")


if __name__ == "__main__":
    folded = load(HERE / "results.csv")
    for entries in (256, 512):
        plain = load(HERE.parent / f"entries-{entries}/results.csv")
        for mode, label in [("0", "shared"), ("1", "partitioned")]:
            print(f"Folded 256 vs plain {entries} ({label})", end="    ")
            compare(plain, mode, folded, mode)
    print("Folded partitioned vs folded shared (256)", end="    ")
    compare(folded, "0", folded, "1")
