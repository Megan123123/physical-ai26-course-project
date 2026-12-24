#!/usr/bin/env bash
# G04 version 4 (part C): one worker records 3 chunks x 17 attempts, first 5 steps kept. Workers 1 and 2: all blocks within 6 cm. Workers 3 and 4: within 9 cm. usage: worker_v4.sh <worker 1-4>
w=$1; part=6; [ "$w" -ge 3 ] && part=9
for c in 1 2 3; do
  n=toyblocks_v4_w${w}c${c}
  SEED=6${w}${c} bash ~/g04/record_v4.sh $part $n 17 > ~/g04/rec_$n.out 2>&1
  echo "$(date -u +%H:%M) $n part $part exit $? $(grep -aoE '[0-9]+/17 success' ~/g04/rec_$n.out | tail -1)" >> ~/g04/v4_progress.log
done
