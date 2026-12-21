#!/usr/bin/env bash
# G04 version 3: one worker records 3 chunks x 17 attempts. Workers 1 and 2: part A (far green). Workers 3 and 4: part B (9 cm). usage: worker_v3.sh <worker 1-4>
w=$1; part=a; [ "$w" -ge 3 ] && part=b
for c in 1 2 3; do
  n=toyblocks_v3_w${w}c${c}
  SEED=5${w}${c} bash ~/g04/record_v3.sh $part $n 17 > ~/g04/rec_$n.out 2>&1
  echo "$(date +%H:%M) $n part $part exit $? $(grep -aoE '[0-9]+/17 success' ~/g04/rec_$n.out | tail -1)" >> ~/g04/v3_progress.log
done
