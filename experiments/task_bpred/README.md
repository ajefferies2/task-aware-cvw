# Folded 256-counter branch predictor

The final two-task design gives each task 128 two-bit counters. Its index mixes two groups of branch-address bits, so branches with the same low bits can train different counters. [Paper figures (PDF)](study/address-fold/figures/folded-256-figures.pdf) · [Results and explanation](study/address-fold/README.md)

## Run the measured configuration

```sh
make TASKS=2 ENTRIES=256 test
python3 run_experiments.py --tasks 2 --entries 256
```

Run from this directory. The default compiler is the local Zephyr SDK; override
with `make CROSS_COMPILE=riscv64-unknown-elf-`. Use `--no-plot` without Matplotlib.
`TASKS` defaults to 2 and accepts 1–256. Hardware and software must use the same
count; each count has its own build directory. RAM grows to fit the task stacks.

Print actual counter updates from the RTL unit test:

```sh
bash tests/run_predictor_tests.sh +show_counters
```

Counters start at `01`. Taken branches increment toward `11`; not-taken branches
decrement toward `00`. They stop at those limits. The upper bit is the prediction.

| Mode | Index, with compressed instructions disabled |
|---|---|
| Shared | `PC[9:2] ^ PC[17:10]` |
| Task-aware, 2 tasks | `{task_id[0], PC[8:2] ^ PC[15:9]}` |
| Task-aware, 8 tasks | `{task_id[2:0], PC[6:2] ^ PC[11:7]}` |

The examples above use the default 256 counters. Task banks round up to a power of two; three
tasks reserve four 64-counter banks, with one unused.

The scheduler writes CSR `0xBC0`: bits 7:0 are task ID, bit 8 enables partitioning.
Valid IDs are `0` through `TASKS-1`; an out-of-range ID writes back as zero.
The lookup index travels with the branch so a later switch cannot change its
update destination.

- [Predictor RTL](../../src/ifu/bpred/taskTwoBitPredictor.sv)
- [Scheduler](sw/workload.c) and [context switch](sw/context.S)
- [Folded index results](study/address-fold/README.md) and [original results](results/report.md)
- [Memory map, measurement definitions, and limitations](DESIGN.md)

Set `ENTRIES` on the build and `--entries` on the runner to change direction
table capacity for both predictor modes. Supported counter counts are 256
(the default), 512, 1024, and 2048. Each nondefault capacity uses a separate
simulator build. The BTB remains at 1024 entries and the return stack at 16.

```sh
make JOBS=2 ENTRIES=1024 test
python3 run_experiments.py --entries 1024 --no-plot
```

## Where the gain comes from

The [gain-sources study](study/gain-sources/README.md) reruns this configuration
with per-branch counts and adds Embench-IoT application kernels under the same
scheduler. It shows how the gain depends on switch frequency, splits it between
task code and scheduler code, and measures misses right after each switch:

```sh
git -C ../.. submodule update --init addins/embench-iot
./study/gain-sources/run.sh
python3 study/gain-sources/plot.py
```
