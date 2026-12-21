# Two filmed failures of act_v2 (2026-12-21)

Rounds 4 and 28 of the stress test `6cm_h100` (seed 7, blocks within ±6 cm, 100 actions per camera look) were run again and filmed. In both, the green block starts on the far side (more than 3.5 cm from its default position, away from the robot), and the other two blocks are within 4.3 cm of their default positions. Both rounds failed again, as in the stress test. The start positions in `film_round04.jsonl` and `film_round28.jsonl` are the same as in `../stress_results.csv`.

| | Round 4 | Round 28 |
|---|---|---|
| Green block offset | +4.5 cm in x, +4.4 cm in y | −0.8 cm in x, +4.7 cm in y |
| Blue, red within | 3.4 cm | 4.3 cm |
| Light intensity | 3324 (dim) | 7322 (bright) |

How: `film.sh` on a GlowsAI L40S virtual machine, with `scripts/rollout_video.py` made by `records/rollout/setup/make_video_rollout.py` (a copy of `scripts/rollout.py` that also saves the two camera images; `G04_START_EPISODE` starts at the given round). Each video is 60 s, front camera on the left and wrist camera on the right.

## What happens

Both rounds fail in the same way:

1. **The first grasp of the green block falls short.** The gripper goes down in front of the block, on the side near the robot, instead of around it.
   - Round 4 (about 5 to 6 s): the fingers close in front of the block and lift with nothing (`round04_grasp_wrist.jpg`).
   - Round 28 (about 5 s): the fingers hit the near edge of the block and tip it over.
2. **There is no retry.** After the miss, the arm moves to the storage box as if it held the block, then goes back and forth between the box and the blue block for the rest of the 60 s without picking anything up. The green block stays on the table.

The earlier failure in the public evaluation (round 8, see `../../rollout/`) also had a missed grasp of the green block and no retry.

## What this suggests (not tested yet)

- The reach for the green block seems to stop at about the distance seen most often in the training data, so the far side is reached too short. `toyblocks_v2` has 36 of 142 episodes with the green block on the far side.
- All training episodes are successful first-try demonstrations from the state machine, so the policy never saw how to recover from a missed grasp.
- `act_v2` was trained for 100,000 steps of batch 8, about 2.3 passes over `toyblocks_v2`.

`round04_every3s.jpg` and `round28_every3s.jpg` show one frame every 3 s; `round04_first12s.jpg` and `round28_first12s.jpg` one frame every 0.5 s for the first 12 s.
