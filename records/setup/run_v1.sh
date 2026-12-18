#!/usr/bin/env bash
# G04 version 1: default recording ranges, 3 processes x 17 attempts, different seeds.
for i in 1 2 3; do
  tmux new-session -d -s v1p$i "SEED=10$i bash ~/g04/g04_host.sh record toyblocks_v1_p$i 17 > ~/g04/rec_v1_p$i.out 2>&1; echo \"exit \$?\" >> ~/g04/rec_v1_p$i.out"
  sleep 5
done
