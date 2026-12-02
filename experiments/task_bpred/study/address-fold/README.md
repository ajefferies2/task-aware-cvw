# Folding the PC index at 256 counters

[Three paper figures (PDF)](figures/folded-256-figures.pdf) · [Figure captions, PNGs and source](figures/README.md)

At the width available for branch addresses, XOR the low word-address bits with the next group of equally many bits. The shared table uses eight bits. In partitioned mode, the two-task build has seven PC bits and appends the task ID as the top bit. For compressed instructions, PC bit 1 toggles the highest of the available PC bits. With one counter per task the index is the task ID alone. Counter storage is 512 bits in both measured modes. The RTL adds XOR logic to the lookup path. Timing and chip area have not been measured.

The existing suite ran both modes over four workloads, five quanta, two tasks, and 2,048 iterations per task. The 40 simulations used the same firmware image as the plain 256- and 512-counter controls. Each pair passed the architectural and measurement checks. Reduction is one minus the geometric mean of the new/control cycle ratios across the 20 workload/quantum pairs. Wins, losses and ties compare the new design against the control.

| New design | Control | Cycle reduction | Wins / losses / ties |
|---|---|---:|---:|
| Folded shared 256 | Plain shared 256 | 0.00000% | 0 / 0 / 20 |
| Folded partitioned 256 | Plain partitioned 256 | +0.50758% | 16 / 3 / 1 |
| Folded shared 256 | Plain shared 512 | −0.00167% | 0 / 20 / 0 |
| Folded partitioned 256 | Plain partitioned 512 | −0.00342% | 0 / 20 / 0 |
| Folded partitioned 256 | Folded shared 256 | +0.54330% | 15 / 5 / 0 |

The [existing per-address diagnosis](../diagnostic/README.md) identified two conditional branches at addresses `0x80000438` and `0x80000638`. Both map to offset 14 in each plain 128-counter task bank. Folding maps them to offsets 12 and 13. For the opposite-outcome workload at quantum 4, folding reduced direction misses in partitioned mode from 3,086 to 1,043 and cycles from 196,215 to 192,131. The hot branch remained at one miss. Plain partitioning at 512 counters took 192,125 cycles.

Run these commands from `experiments/task_bpred` on branch `experiment/address-fold`.

```sh
make JOBS=3 TASKS=2 ENTRIES=256 all
python3 run_experiments.py --tasks 2 --entries 256 --no-plot
bash tests/run_predictor_tests.sh --matrix
diff build/tasks-2/folded-results/results.csv study/address-fold/results.csv
python3 study/address-fold/compare.py
```

The directed tests exercise the XOR identity for each index bit in both modes, halfword alignment, one-counter banks, isolated tasks, original-context updates, stalls and flushes. The [raw CSV](results.csv), [per-task results](results.json), and [build manifest](manifest.json) accompany this report. The plain controls are in [entries-256](../entries-256/results.csv) and [entries-512](../entries-512/results.csv).
