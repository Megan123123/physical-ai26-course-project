# Stress test of act_v2 (2026-12-20)

We tested the checkpoint `act_v2` (Hugging Face `sunnyrch/act_v2`, revision `7febf99f9846d6f9b7c03b77460dfb1eefb7c5a7`) without retraining, in harder settings than the public evaluation. The plan and the decision rules were written before the runs, in [`my_eval/README.md`](../../my_eval/README.md).

## Setup

- Machine: GlowsAI L40S virtual machine (image "Isaac Sim 5.1.0 Isaac Lab 2.3.2", Ubuntu 24.04, NVIDIA driver 580.126.09), rented 2026-12-20 13:21 to 23:38 Taipei time, 8.54 credits.
- Code: this repository at commit `1195584`, LeIsaac at commit `24d3bcd3f1e4585740fc79921782c41617237812`.
- Command: `my_eval/run_stress.sh checkpoints/act_v2 50`, which runs the five tests below one after the other with the unmodified `scripts/rollout.py`, `--num_envs=1`.
- `my_eval/toy_blocks_6cm_eval.py` and `my_eval/toy_blocks_10cm_eval.py` are copies of `eval/toy_blocks_collection_eval.py`. Only the block ranges (±6 cm and ±10 cm around each block's default position) and the task ID are different. Lighting, the 60 s limit and the 8 cm minimum distance between blocks are unchanged.
- "Actions per camera look" is `--policy_action_horizon` (the checkpoint's `n_action_steps` is 100). 25 means the policy runs a new inference every 25 actions instead of every 100.

## Results

| Test | Block range | Actions per camera look | Seed | Success |
|---|---|---|---|---|
| `6cm_h100` | ±6 cm (the whole range of `toyblocks_v2`) | 100 | 7 | 38/50 |
| `6cm_h25` | ±6 cm | 25 | 7 | 16/50 |
| `10cm_h100` | ±10 cm | 100 | 7 | 10/50 |
| `10cm_h25` | ±10 cm | 25 | 7 | 4/50 |
| `public_h25` | ±3 cm (public evaluation file) | 25 | 42 | 14/50 |

For comparison, the public evaluation with 100 actions per camera look (same seed 42, same start positions as `public_h25`) was 49/50 ([`../rollout/`](../rollout/)).

Tests with the same seed and block range had exactly the same 50 start positions, so they can be compared round by round. `stress_results.csv` has every round of every test: start positions of the three blocks, light, and the result.

## Findings

1. **Inside the data coverage (±6 cm): 38/50. Outside it (±10 cm): 10/50.**
2. **The failures depend on where the green block starts.**
   - In `6cm_h100`, 11 of the 12 failures had the green block more than 3.5 cm from its default position in +y (away from the robot). There it was 0/11; elsewhere 38/39.
   - This is not missing data. `toyblocks_v2` has 36 of 142 episodes with the green block in that area, and in the failed rounds every block was at most 1.1 cm from the nearest training start position.
   - It is not the light: in that area it was 0/6 below 4000 and 0/5 at 4000 or more.
   - In `10cm_h100`: green block within ±4.5 cm and not on the far side 8/14; green block anywhere else 2/36; green block beyond ±6 cm 1/31. When the green block was in a good place, blue or red beyond ±6 cm still gave 6/12.
   - The public evaluation (±3 cm) never puts the green block that far, which is why it reached 49/50.
3. **Looking at the cameras more often (25 actions) made the policy worse everywhere.**
   - ±6 cm: of the 12 rounds that failed with 100, none succeeded with 25; of the 38 that succeeded with 100, 22 failed with 25.
   - ±10 cm: 1 round failed with 100 and succeeded with 25; 7 rounds succeeded with 100 and failed with 25.
   - Public evaluation: 35 rounds that succeeded with 100 failed with 25, and none the other way.
   - So the one failure of the public evaluation (round 8) was not caused by executing 100 actions without looking. That earlier guess was wrong.

## Decisions (rules in `my_eval/README.md`)

- **Rule 1 (setting):** ±6 cm and ±10 cm together, 25 actions gave 20/100 and 100 actions gave 48/100. We keep 100, the setting of the checkpoint. The checkpoint is not changed.
- **Rule 2 (third version):** with 100 actions, ±6 cm is 38/50 (below 49/50) and ±10 cm is 10/50 (below 47/50). We make a third version, aimed at the green block's start positions.
- **Rule 3 (which model to submit):** decided on the evening of 2026-12-23 at the latest. `act_v3` replaces `act_v2` only if it is not worse in the public evaluation and has more successful rounds in the ±6 cm and ±10 cm tests together.

## Files

- `logs/`: the console output of each test.
- `rollout/`: the per-round log of each test as written by `scripts/rollout.py`, renamed after the test.
- `stress_results.csv`: all 250 rounds in one table.
- `smoke/`: one round of `10cm_h25` run before the tests, to check that the modified range and the setting work. Not part of the results.
- `setup/`: logs of setting up the machine. In `step1.log` the first full clone of the Isaac Lab submodule was too slow and was stopped; `step1b.log` cloned it again with `--depth 1` at the same commit.
- `SHA256SUMS`: checksums of the logs and per-round files. The whole set was also checked against checksums made on the machine before it was released.

## act_v2_200k on the ±6 cm test (2026-12-23)

act_v2_200k is trained on the same data as act_v2 (toyblocks_v2), for 200,000 steps instead of 100,000 (Hugging Face `sunnyrch/act_v2_200k`, commit `b2c6ba82bd83b143fcad00195f74ca04e138b0cb`). We ran it on the same test as `6cm_h100`: `my_eval/toy_blocks_6cm_eval.py`, seed 7, 50 rounds, 100 actions per inference (`setup/test_200k.sh`). The start conditions of the 50 rounds are the same as for act_v2 (largest difference in a block position 0.05 mm).

| | act_v2 | act_v2_200k |
|---|---|---|
| Successful rounds | 38 of 50 | 40 of 50 (95% Wilson interval 67.0% to 88.8%) |
| Rounds with the green block on the far side (more than 3.5 cm in +y) | 0 of 11 | 2 of 11 |
| Other rounds | 38 of 39 | 38 of 39 |

- All 10 rounds that act_v2_200k failed are rounds that act_v2 failed too: 4, 16, 20, 21, 28, 30, 36, 38, 44, 49. It solved two more rounds, 14 and 40.
- With 2 rounds changed in one direction and 0 in the other, the exact McNemar test gives p = 0.5. This test cannot tell the two models apart.
- Training twice as long lowered the training loss from 0.0329 to 0.0243, but the weakness with the green block on the far side is still there.

Files: `rollout/act_v2_200k_6cm_h100.jsonl`, `logs/stress_act_v2_200k_6cm_h100.log`, `stress_results_act_v2_200k.csv`. Machine: GlowsAI L40S `G04-upload-1223`, same image and setup as before.

## act_v3 (2026-12-24)

act_v3 is trained on toyblocks_v3 (toyblocks_v2 plus 119 episodes for the weak area, see [`../v3/`](../v3/README.md)) for 200,000 steps, with the same settings as act_v2_200k (Hugging Face `sunnyrch/act_v3`, commit `d096d3d9743873178be9c6415e1636db8dc1b0fa`). Machine: GlowsAI L40S `G04-test-v3`, same image and package versions as before. Each test below ran alone on the machine, with 100 actions per inference.

### Results

| Test | act_v2 | act_v2_200k | act_v3 |
|---|---|---|---|
| Public evaluation (±3 cm, seed 42), first 28 rounds | 27 of 28 | not run | 9 of 28 (95% Wilson interval 17.9% to 50.7%) |
| ±6 cm (seed 7), 50 rounds | 38 of 50 | 40 of 50 | 13 of 50 (15.9% to 39.6%) |
| ±6 cm, green block on the far side (more than 3.5 cm in +y) | 0 of 11 | 2 of 11 | 0 of 11 |
| ±6 cm, other rounds | 38 of 39 | 38 of 39 | 13 of 39 |

- The public evaluation of act_v3 was stopped after 28 rounds to save time, because the result was already clear. In these 28 rounds act_v3 solved no round that act_v2 failed, and failed 18 rounds that act_v2 solved (exact McNemar test, p = 7.6e-6).
- In the ±6 cm test act_v3 solved no round that act_v2 failed, and failed 25 rounds that act_v2 solved (p = 6.0e-8). The start conditions are the same as for act_v2 (largest difference in a block position 0.05 mm).
- act_v3 succeeds only when the green block starts closer to the robot than its default position. In the ±6 cm test it solved 13 of the 20 rounds with the green block on the near side (y offset below 0) and 0 of the 30 rounds with a y offset of 0 or more. act_v2 solved 19 of 20 and 19 of 30.

| Green block, y offset from default | Rounds | act_v2 | act_v2_200k | act_v3 |
|---|---|---|---|---|
| -6.5 to -3 cm | 10 | 10 | 10 | 9 |
| -3 to -1 cm | 5 | 4 | 4 | 3 |
| -1 to +1 cm | 14 | 14 | 14 | 1 |
| +1 to +3.5 cm | 10 | 10 | 10 | 0 |
| +3.5 to +6.5 cm | 11 | 0 | 2 | 0 |

### What the failures look like

We filmed rounds 1 and 4 of the public evaluation with act_v3 (`videos/act_v3/`). In both rounds the gripper comes down in front of the green block and closes before it reaches the block, so the block stays just beyond the fingertips (`round01_grasp_wrist.jpg`, `round04_grasp_wrist.jpg`, two frames per second from second 4 to second 9). The block is pushed over and stays on the table. The arm then moves to the box with an empty gripper. This is the same kind of failure as the far-side failures of act_v2, but it now happens with the green block near its default position. We have not tested why the added data had this effect.

### Decision

Rule 3 of [`../../my_eval/README.md`](../../my_eval/README.md) says that act_v3 replaces act_v2 only if it is not worse on the public evaluation. It is worse, so act_v2 stays the submitted model. The ±10 cm test was not run for act_v3.

### Control run

Because the result was unexpected, we ran act_v2 on the same machine on the first 9 rounds of the public evaluation. The outcomes are the same as on 2026-12-19: rounds 1 to 7 and 9 succeeded, round 8 failed (`rollout/control_act_v2_public_first9_20261224.jsonl`). So the machine and the installation are not the cause.

### Tests must run alone

We first started the three act_v3 tests at the same time on one GPU. The 12 CPU cores were overloaded (load average above 30). On the public evaluation, round 3 failed in the parallel run and succeeded when the test ran alone, with the same start conditions. We therefore discarded all results of the parallel runs (`parallel_discarded/`) and repeated the tests one after the other. All results of act_v2 and act_v2_200k in this folder come from tests that ran alone. We did not test why the load changes the outcome.

### Files

- `rollout/act_v3_6cm_h100.jsonl`, `rollout/act_v3_public_h100_first28.jsonl`, `rollout/control_act_v2_public_first9_20261224.jsonl`, and the same rows as a table in `stress_results_act_v3.csv`.
- `logs/stress_act_v3_6cm_h100.log`, `logs/stress_act_v3_public_h100_first28.log`, `logs/control_act_v2_public_20261224.log`.
- `setup/setup_all_20261224.sh`, `setup/test_v3_seq.sh`, `setup/control_v2.sh`, `setup/film_v3.sh`. `setup/test_v3.sh` is the parallel version that was discarded. The PyPI mirror used before could not be reached, so `setup/install_fast_pypi.sh` installs the same pinned wheels (same SHA-256 hashes) from pypi.org.

