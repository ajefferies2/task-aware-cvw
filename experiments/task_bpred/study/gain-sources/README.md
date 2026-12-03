# Where the folded predictor's gain comes from

This study reruns the [folded 256-counter design](../address-fold/README.md)
unchanged: 2 tasks, two 128-counter banks, and the existing round-robin
scheduler, which keeps the predictor context of the task that just ran. Each run
also records misses per branch address, and a fifth workload runs Embench-IoT
application kernels (task 0: `crc32`, task 1: `statemate`) under the same
scheduler. Shared-to-task-aware differences on the four synthetic workloads are
identical to the address-fold results; each run's absolute totals sit a fixed 2
cycles and 1 miss lower in both modes because `main` grew.

| Workload | Cycle reduction | Misses removed in task code | Misses removed in scheduler code |
|---|---:|---:|---:|
| Opposite outcomes, shared PC | +1.30% | +6,771 | +2,718 |
| Structured bursts | +0.29% | +1,888 | +2,718 |
| Pseudorandom outcomes | +0.28% | −108 | +2,718 |
| Opposite outcomes, separate PCs | +0.30% | −41 | +2,718 |
| Embench kernels (crc32, statemate) | −0.02% | −1,151 | −2 |

Cycle reduction is the geometric mean over quanta 1, 4, 16, 64 and 256 iterations
per slice (Embench: 1, 8 and 64 kernel repetitions of 128). Misses are summed over
the same runs.

**The gain depends on how often tasks switch** ([figure 1](1-gain-vs-interval.png)).
On the shared-PC workload it peaks at +2.58% with a switch every 4 iterations and
falls to +0.08% at 256. Every workload trends toward zero as slices grow. One
Embench repetition takes about 15,000 cycles, so even switching after every
repetition is far less frequent than the synthetic quantum 1.

**It removes the misses that follow a switch when tasks conflict**
([figure 3](3-post-switch-misses.png)). For the shared-PC workload, the shared
predictor misses 46.1% of the first 32 measured branches after a switch and
0.09% afterwards; task-aware mode misses none of the first 32. Structured bursts
drop from 37.8% to 24.9% after a switch. Later in the slice both modes miss the
measured branch equally often, so its whole gain is recovery from switches.

**The software decides how much of that carries over** ([figure 2](2-gain-sources.png)):

- *Task code.* Workloads built so that tasks conflict save misses; the controls
  do not. The Embench kernels barely interfere, so splitting the table only
  halves each kernel's counters: task-code misses rise from 2,426 to 3,577 of
  492,402 branches, and task-aware mode is 0.02% slower.
- *Scheduler code.* On the synthetic workloads one branch supplies the whole
  scheduler saving: the dispatch loop's test of whether the task that just ran
  was the last one. Its outcome follows that task's ID, which is also the
  context the scheduler inherits, so each bank sees a constant outcome while the
  shared counter sees taken and not-taken in turn. The saving is therefore the
  same 2,718 misses in every synthetic workload, and it is the entire gain on the
  pseudorandom and separate-PC controls. With Embench that branch still gains
  (128 misses shared, 2 task-aware at one repetition per slice), but the
  scheduler's next branch, `while (finished != TASK_COUNT)`, now runs in
  `statemate`'s bank, where `statemate` branches share its counter and retrain it
  between visits: 2 misses shared, 127 task-aware. The two cancel. Running
  scheduler code under a task's ID helps only while that task leaves its
  counters alone.

Attribution rules and checks are described in
[DESIGN.md](../../DESIGN.md#embench-workload-and-miss-attribution).
Reproduce from `experiments/task_bpred`:

```sh
./study/gain-sources/run.sh          # builds TASKS=2 ENTRIES=256 and runs all 46 simulations
python3 study/gain-sources/plot.py   # needs Matplotlib
```
