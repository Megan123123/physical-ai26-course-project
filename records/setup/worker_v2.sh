#!/usr/bin/env bash
# G04 version 2: one worker records 3 chunks x 17 attempts with the widened ranges. usage: worker_v2.sh <worker 1-4>
w=$1
for c in 1 2 3; do
  n=toyblocks_v2_w${w}c${c}
  SEED=3${w}${c} bash ~/g04/record_v2.sh $n 17 > ~/g04/rec_$n.out 2>&1
  echo "$(date +%H:%M) $n exit $?" >> ~/g04/v2_progress.log
done
