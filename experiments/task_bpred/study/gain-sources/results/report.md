# Task-aware branch prediction: measured results

46 successful full-core RTL runs. Every paired run passed software self-checks and matched checksums, retired instructions, conditional-branch counts, hot-branch counts, task-ID changes, and every task-code branch's execution count and outcomes.

Tasks: 2. Direction table: 256 two-bit counters in either mode; partitioned mode reserves 2 banks of 128 counters, with 0 unused banks. BTB: 1,024 entries, shared and identical in both modes. RAS: 16 entries, shared and identical.

| Workload | Quantum | Shared hot accuracy | Partitioned hot accuracy | Task-code misses saved | Scheduler-code misses saved | Shared cycles | Partitioned cycles | Cycle reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| opposite_shared_pc | 1 | 0.00% | 99.98% | +4087 | +2046 | 563311 | 551045 | +2.18% |
| opposite_shared_pc | 4 | 50.02% | 99.98% | +2039 | +510 | 197227 | 192129 | +2.58% |
| opposite_shared_pc | 16 | 87.52% | 99.98% | +503 | +126 | 101611 | 100353 | +1.24% |
| opposite_shared_pc | 64 | 96.90% | 99.98% | +119 | +30 | 77707 | 77409 | +0.38% |
| opposite_shared_pc | 256 | 99.24% | 99.98% | +23 | +6 | 71731 | 71673 | +0.08% |
| structured | 1 | 25.00% | 75.07% | +2048 | +2046 | 565353 | 557165 | +1.45% |
| structured | 4 | 62.48% | 75.07% | +512 | +510 | 200301 | 198257 | +1.02% |
| structured | 16 | 87.48% | 75.07% | -512 | +126 | 105709 | 106481 | -0.73% |
| structured | 64 | 78.10% | 75.07% | -128 | +30 | 83341 | 83537 | -0.24% |
| structured | 256 | 75.76% | 75.07% | -32 | +6 | 77749 | 77801 | -0.07% |
| pseudorandom | 1 | 49.98% | 49.37% | -31 | +2046 | 567407 | 563377 | +0.71% |
| pseudorandom | 4 | 49.68% | 49.37% | -18 | +510 | 205445 | 204461 | +0.48% |
| pseudorandom | 16 | 50.22% | 49.37% | -40 | +126 | 112857 | 112685 | +0.15% |
| pseudorandom | 64 | 49.51% | 49.37% | -11 | +30 | 89779 | 89741 | +0.04% |
| pseudorandom | 256 | 49.44% | 49.37% | -8 | +6 | 84001 | 84005 | -0.00% |
| opposite_separate_pc | 1 | 99.98% | 99.98% | -9 | +2046 | 563325 | 559251 | +0.72% |
| opposite_separate_pc | 4 | 99.98% | 99.98% | -8 | +510 | 195195 | 194191 | +0.51% |
| opposite_separate_pc | 16 | 99.98% | 99.98% | -8 | +126 | 101115 | 100879 | +0.23% |
| opposite_separate_pc | 64 | 99.98% | 99.98% | -8 | +30 | 77595 | 77551 | +0.06% |
| opposite_separate_pc | 256 | 99.98% | 99.98% | -8 | +6 | 71715 | 71719 | -0.01% |
| embench | 1 | 99.44% | 99.21% | -383 | +0 | 3753239 | 3753759 | -0.01% |
| embench | 8 | 99.48% | 99.25% | -384 | -1 | 3722955 | 3723699 | -0.02% |
| embench | 64 | 99.51% | 99.27% | -384 | -1 | 3719105 | 3719877 | -0.02% |

Quantum is workload iterations per task slice; for `embench` an iteration is one kernel repetition. Cycle counts include scheduler overhead. Hot accuracy counts only the explicitly labeled conditional branch in each workload iteration; for `embench` it counts every branch. Misses saved are shared minus partitioned direction mispredictions, split by whether the branch lies in scheduler or task code; the scheduler keeps the predictor context of the task that just ran. Negative cycle reduction means partitioning was slower.

The shared-PC workload intentionally runs opposing task-dependent outcomes through the same code. It demonstrates a mechanism, not a representative benchmark average. Structured and pseudorandom cases and the separate-PC control expose limitations. These measurements do not establish effects for desktop process switches, preemptive scheduling, global-history predictors, or FPGA timing.

`results.json` contains per-task, post-switch, direction-miss, target-miss, and actual control-redirection counters. The post-switch window covers the first configured number of hot branches following each task-ID change. Initial startup is excluded from that window; predictor training during startup is retained.

See [../../../README.md](../../../README.md) for implementation, commands, and measurement definitions.
