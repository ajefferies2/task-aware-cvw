# Direction-table capacity on the two-task suite

Each size runs the original firmware on a shared table and on two equal task banks. Every entry is a two-bit direction counter. The BTB has 1,024 entries and the return stack has 16. Each workload runs 2,048 iterations per task at quanta 1, 4, 16, 64 and 256. The table gives equal weight to each of the 20 workload and quantum pairs.

| Total counters | Direction bytes | Cycle reduction vs same-size shared | Faster / tied / slower |
|---:|---:|---:|---:|
| [256](entries-256/results.csv) | 64 | +0.036% | 9 / 0 / 11 |
| [512](entries-512/results.csv) | 128 | +0.545% | 15 / 1 / 4 |
| [1024](entries-1024/results.csv) | 256 | +0.545% | 15 / 1 / 4 |
| [2048](entries-2048/results.csv) | 512 | +0.545% | 15 / 1 / 4 |

Cycle reduction is one minus the geometric mean of partitioned/shared cycle ratios. Simulator runs include scheduler time. Each size passed the directed two-task predictor checks at that index width. Every 256-entry scalar measurement matched the archived CSV. Each capacity directory includes the manifest, raw per-task results and CSV.

From `experiments/task_bpred`, run `make ENTRIES=1024 test` and `python3 run_experiments.py --entries 1024 --no-plot --output build/study-1024`. Substitute the desired capacity in both commands.

In the opposite-outcomes workload at quantum 4, a full-run trace identifies the two instructions responsible for 2,045 of the 2,046 direction misses eliminated by doubling the partitioned table. See [branch addresses, miss counts and reproduction commands](diagnostic/README.md).
