#!/bin/sh
# Where does the folded predictor's gain come from? Runs the measured
# configuration (2 tasks, 256 counters) on all four synthetic workloads and the
# Embench kernel workload under the same scheduler, keeping per-branch and
# post-switch counts.
# Run from experiments/task_bpred; needs `git submodule update --init addins/embench-iot`.
set -e
cd "$(dirname "$0")/../.."
make all TASKS=2 ENTRIES=256
out=study/gain-sources/results
python3 run_experiments.py --tasks 2 --entries 256 --no-plot --output "$out"
rm -f "$out"/*.log "$out/results.json"   # keep the CSV, report, and manifest
