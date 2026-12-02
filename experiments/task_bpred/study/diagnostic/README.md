# Branch misses by program counter

The diagnostic replays the two-task opposite-outcomes workload with hard partitioning, quantum 4, and 2,048 iterations per task. The reader attributes each change of the testbench's measured branch and direction-miss counters to the memory-stage instruction present immediately before that clock edge. It checks both totals against the RTL result, matches work and checksums between binaries, and requires identical execution counts at every branch PC.

Run these commands in Bash from `experiments/task_bpred` on the capacity branch. The VCD files require several GB in the ignored build directory.

```bash
set -e
mkdir -p build/full-pc
for entries in 256 512; do
  make TASKS=2 ENTRIES="$entries" JOBS=2 all
  sim_dir=build/tasks-2
  if [[ $entries == 512 ]]; then sim_dir=build/tasks-2-entries-512; fi
  "$sim_dir/obj_dir/Vtask_bpred_tb" \
    +mem=sw/build/tasks-2/workloads.mem +mode=1 +quantum=4 +workload=0 \
    +iterations=2048 +window=32 +maxcycles=10000000 \
    +hot_start=80000140 +hot_end=80000144 +hot_base=80000180 +hot_stride=14 \
    "+trace=build/full-pc/$entries.vcd" > "build/full-pc/$entries.log"
done
python3 study/diagnostic/count_by_pc.py \
  --trace build/full-pc/{256,512}.vcd --log build/full-pc/{256,512}.log \
  >build/full-pc/per_pc.csv
diff study/diagnostic/per_pc.csv build/full-pc/per_pc.csv
```

The four hot-site arguments are symbol values from the measured two-task firmware. The file `sw/build/tasks-2/workloads.dump` maps the measured PCs to assembly and C source.

Across 22,018 branch executions the two tables have 3,086 and 1,040 direction misses, respectively. The slice-ending branch at `0x80000438` drops from 2,047 to 1,024 misses, and the scheduler's unfinished-task check at `0x80000638` drops from 1,024 to 2. Together these PCs account for 2,045 of the 2,046 eliminated misses. Their addresses differ by 512 bytes. With 128 counters per bank both use offset 14. With 256 counters per bank they use offsets 14 and 142. The remaining eliminated miss occurs at `0x8000064c`, the scheduler's outer loop. The benchmark hot branch has one miss in both runs.
