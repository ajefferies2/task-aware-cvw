"""Count accepted conditional branches and direction errors by PC in Wally VCDs."""
import argparse
import csv
import json
import mmap
import re
import sys
from collections import Counter
from pathlib import Path


def counts(trace, log):
    wanted = {
        ('task_bpred_tb', 'branches'),
        ('task_bpred_tb', 'mispredictions'),
        ('task_bpred_tb', 'core', 'PCM'),
    }
    signals = {}
    scope = []
    with trace.open('rb') as f:
        for line in f:
            words = line.decode().split()
            if words[0] == '$scope':
                scope.append(words[2])
            elif words[0] == '$upscope':
                scope.pop()
            elif words[0] == '$var' and (*scope, words[4]) in wanted:
                signals[words[3].encode()] = words[4]
            elif words[0] == '$enddefinitions':
                break
        if len(signals) != 3:
            raise ValueError(f'{trace} missing testbench counters or core.PCM')
        # Verilator writes vector changes as b<binary digits> <identifier>.
        # Match the three relevant suffixes directly so other signals in the
        # multi-gigabyte full-core trace do not need decoding.
        events = re.compile(rb' (' + b'|'.join(map(re.escape, signals)) + rb')\n')
        state = {}
        totals = {'branches': Counter(), 'mispredictions': Counter()}
        timestamp = None
        pc_before_edge = None
        with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as vcd:
            for event in events.finditer(vcd, f.tell()):
                position = event.start()
                edge = vcd.rfind(b'\n#', 0, position)
                if edge != timestamp:
                    pc_before_edge = state.get('PCM')
                    timestamp = edge
                start = vcd.rfind(b'\n', 0, position) + 1
                value = int(vcd[start + 1:position], 2)
                signal = signals[event[1]]
                if signal in totals and value != state.get(signal, 0):
                    # The rising edge updates counters using the *previous*
                    # M-stage PC. Signal ordering within the VCD tick is arbitrary.
                    if value != state.get(signal, 0) + 1 or pc_before_edge is None:
                        raise ValueError(f'unexpected {signal} transition at {position}')
                    totals[signal][pc_before_edge] += 1
                state[signal] = value
    records = [json.loads(s[7:]) for s in log.read_text().splitlines() if s.startswith('RESULT ')]
    if len(records) != 1:
        raise ValueError('expected one simulator result')
    result = records[0]
    if result['status'] != 1:
        raise ValueError('firmware self-check failed')
    for field, counter in totals.items():
        if sum(counter.values()) != result[field]:
            raise ValueError(f'{field} mismatch between VCD and simulator log')
    return result, totals


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--trace', nargs=2, type=Path, required=True)
    p.add_argument('--log', nargs=2, type=Path, required=True)
    args = p.parse_args()
    (a, counts_a), (b, counts_b) = [counts(*pair) for pair in zip(args.trace, args.log)]
    for field in ('mode', 'workload', 'quantum', 'iterations', 'tasks', 'checksum',
                  'branches', 'instructions', 'switches', 'hot_branches'):
        if a[field] != b[field]:
            raise ValueError(f'unmatched {field}')
    if counts_a['branches'] != counts_b['branches']:
        raise ValueError('branch execution counts by PC differ')
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['pc', 'executions', f"misses_{a['predictor_entries']}",
                     f"misses_{b['predictor_entries']}"])
    for pc, executions in sorted(counts_a['branches'].items()):
        writer.writerow([f'0x{pc:08x}', executions, counts_a['mispredictions'][pc],
                         counts_b['mispredictions'][pc]])


if __name__ == '__main__':
    main()
