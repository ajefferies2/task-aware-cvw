# Folded 256 paper figures

[All three figures (PDF)](folded-256-figures.pdf). Each figure also has an individual vector PDF and a 240 dpi PNG.

1. **Counter lookup.** Within each task bank, both branches originally used slot 14. XORing the low seven word-address bits with the next seven sends the task loop to slot 12 and the scheduler check to slot 13. [PDF](1-counter-lookup.pdf) · [PNG](1-counter-lookup.png)
2. **Results across the suite.** Each cell compares the partitioned predictor with an equally sized shared predictor using folded indexing, on the same workload and quantum. Positive numbers mean fewer total cycles. Each case has equal weight in the geometric mean. [PDF](2-suite-results.pdf) · [PNG](2-suite-results.png)
3. **Branch misses in one case.** This figure holds partitioning fixed and changes only the index. In the opposite-outcomes workload at quantum 4, the two highlighted branches accounted for 2,045 fewer misses. Other branches incurred two extra misses, yielding 2,043 fewer direction misses overall. Both runs retired 173,649 instructions. [PDF](3-branch-misses.pdf) · [PNG](3-branch-misses.png) · [Per-address counts](case-by-address.csv)

From this directory, run `python3 plot.py` to render the figures with Matplotlib. To regenerate the per-address CSV, first build the two-task 256-counter simulator and firmware in `experiments/task_bpred`, then run `python3 trace_case.py` here. It traces the folded run, reads the archived plain per-PC counts, verifies the execution count at every branch address and checks the folded totals against the published run.
