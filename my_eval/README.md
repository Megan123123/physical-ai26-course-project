# Extra tests for the leaderboard (G04)

Goal (set on 2026-12-20): do as well as possible in the leaderboard test, where the TA runs our checkpoint with block positions we cannot see.

These rules were written on 2026-12-20, **before** any of the tests below were run, so that we do not choose a model by looking for a lucky result.

## Tests

`run_stress.sh` runs 5 evaluations of `act_v2`, 50 rounds each, one after the other.

| Name | Block range | Actions per camera look | Seed |
|---|---|---|---|
| `6cm_h100` | ±6 cm (the whole range of the training data) | 100 (current setting) | 7 |
| `6cm_h25` | ±6 cm | 25 | 7 |
| `10cm_h100` | ±10 cm (includes positions that are not in the training data) | 100 | 7 |
| `10cm_h25` | ±10 cm | 25 | 7 |
| `public_h25` | ±3 cm (public evaluation file, not changed) | 25 | 42 |

The two files `toy_blocks_6cm_eval.py` and `toy_blocks_10cm_eval.py` are copies of the public evaluation file. Only the block ranges and the task ID are different (`make_stress_eval.py` writes them).

## Decision rules

1. **Which setting (100 or 25 actions per camera look).**
   We change to 25 only if both are true:
   - `6cm_h25` + `10cm_h25` has at least 3 more successful rounds (out of 100) than `6cm_h100` + `10cm_h100`.
   - `public_h25` is 49/50 or better (not worse than the 49/50 we have with 100).

   If not, we keep 100.
2. **Whether to make a third version (`toyblocks_v3` and `act_v3`).**
   With the setting from rule 1, we make a third version if the ±6 cm result is below 49/50 or the ±10 cm result is below 47/50. What the new data needs is decided from where the failed rounds are.
3. **Which model we submit.**
   `act_v3` replaces `act_v2` only if it is not worse in the public test (seed 42) and has more successful rounds in the ±6 cm and ±10 cm tests together (the same seeds and the same start positions). If not, we submit `act_v2`.
4. **No repeated runs to get a better number.** Each test is run once. Every run is recorded in `records/`, also the bad ones. The report keeps the 49/50 of the public evaluation.
5. **Last day to decide: the evening of 2026-12-23.** After that the model does not change. The report and the video are 100% of the grade, so they are not delayed for these tests.

If the setting changes, only `n_action_steps` in `config.json` of the checkpoint changes (no new training). The changed checkpoint must be uploaded to Hugging Face as a new revision before the deadline, and `reproduce.md` must name that revision.

## Results (2026-12-20)

All five tests were run as planned. Results, findings and the decisions under rules 1 and 2 are in [`records/stress/`](../records/stress/README.md): we keep 100 actions per camera look, and we make a third version.
