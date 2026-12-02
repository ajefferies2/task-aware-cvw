"""Recreate the per-PC folding comparison with the built two-task simulator."""
import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "study/diagnostic"))
from count_by_pc import counts


def main():
    archive = json.loads((HERE.parent / "results.json").read_text())
    case = next(r for r in archive if (r["workload"], r["quantum"], r["mode"]) == (0, 4, 1))
    with tempfile.TemporaryDirectory(dir=ROOT / "build") as tmp:
        trace, log = Path(tmp) / "case.vcd", Path(tmp) / "case.log"
        with log.open("w") as output:
            subprocess.run([*case["command"], f"+trace={trace}"], cwd=ROOT, stdout=output, check=True)
        run, observed = counts(trace, log)
    for key in ("instructions", "cycles", "mispredictions", "branches", "checksum"):
        assert case[key] == run[key], key

    with (ROOT / "study/diagnostic/per_pc.csv").open() as f:
        plain = list(csv.DictReader(f))
    assert {int(r["pc"], 16) for r in plain} == set(observed["branches"])
    with (HERE / "case-by-address.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("pc", "executions", "plain_misses", "folded_misses"))
        for row in plain:
            pc = int(row["pc"], 16)
            assert int(row["executions"]) == observed["branches"][pc]
            writer.writerow((row["pc"], row["executions"], row["misses_256"], observed["mispredictions"][pc]))


if __name__ == "__main__":
    main()
