# Final predictor and baseline measurements

The [folded 256-counter predictor](address-fold/README.md) is the selected design. The [per-benchmark paper graphs](address-fold/figures/paper/) show all four workloads. The table below covers the plain-index controls used in the final comparison.

Each size runs the original firmware on a shared table and on two equal task banks. Every entry is a two-bit direction counter. The BTB has 1,024 entries and the return stack has 16. Each workload runs 2,048 iterations per task at quanta 1, 4, 16, 64 and 256. The table gives equal weight to each of the 20 workload and quantum pairs.

| Total counters | Direction bytes | Cycle reduction vs same-size shared | Faster / tied / slower |
|---:|---:|---:|---:|
| [256](entries-256/results.csv) | 64 | +0.036% | 9 / 0 / 11 |
| [512](entries-512/results.csv) | 128 | +0.545% | 15 / 1 / 4 |

Cycle reduction is one minus the geometric mean of partitioned/shared cycle ratios. Simulator runs include scheduler time. Each size passed the directed two-task predictor checks at that index width. Every 256-entry scalar measurement matched the archived CSV. Each capacity directory includes the manifest, raw per-task results and CSV.

From `experiments/task_bpred`, run `make ENTRIES=512 test` and `python3 run_experiments.py --entries 512 --no-plot --output build/study-512`. Substitute the desired capacity in both commands.

In the opposite-outcomes workload at quantum 4, a full-run trace identifies the two instructions responsible for 2,045 of the 2,046 direction misses eliminated by doubling the partitioned table. See [branch addresses, miss counts and reproduction commands](diagnostic/README.md).

The [gain-sources study](gain-sources/README.md) explains the folded predictor's gain: how it depends on switch frequency, how much comes from task code versus the scheduler, how it removes the misses that follow each switch, and how much carries over to Embench application kernels.
