# Why act_v3 fails: rollouts start from a pose that the data never shows (2026-12-25)

`act_v3` (trained on `toyblocks_v3`) solved 9 of the first 28 public rounds, `act_v2` 27 of the same 28 ([`../stress/`](../stress/README.md)). This folder holds the search for the reason. Status: the reason below is supported by a diagnostic run. A first attempt at a fix (new recordings that keep the first steps, and `act_v3` fine-tuned on them) repaired the start but not the grasp: 0 of 50 public rounds (section 7). The submitted model stays `act_v2`.

## Finding in one paragraph

The recorder of the course pipeline (leisaac `LeRobotRecorderManager`, `self._skip_frames = 5`) drops the first 5 steps of every episode. In those steps the arm moves away from the reset pose (joint 2 by 0.24 rad, the gripper tip 12 cm down). So no recorded frame shows the reset pose, but every rollout starts from it. The first 100 actions of a rollout are therefore predicted from an observation outside the data. `act_v2` and `act_v3` both run about 50 steps ahead of the demonstrations after that start. `act_v2` still ends within 0.4 cm (sideways) of the demonstrated grasp point; `act_v3` ends about 1.1 cm to the side when the green block starts at or behind its default position, and the gripper closes beside the block. When the arm is first brought to the start pose of the demonstrations and `act_v3` takes over from there, it solves 17 of the first 20 public rounds instead of 7.

![Start pose mismatch](start_pose_mismatch.png)

**a**, height of the gripper tip over the first 450 control steps: demonstrations of `toyblocks_v3` (261 episodes, mean and range), `act_v2` and `act_v3` in the public evaluation (seed 42, rounds 1 to 6 each), and `act_v3` after the warm start (rounds 1 to 20). **b**, position of the gripper tip relative to the green block at the first step with a close command; filled markers are solved rounds, open markers failed rounds. Gripper tip positions come from forward kinematics of the measured joint positions. Drawn with the code in the figure's Methods comment from `data/traces_*.npz` and the first 600 frames of `toyblocks_v3`.

## What was checked, in order

All on a GlowsAI L40S virtual machine (`G04-improve-1225`, rented 2026-12-25 00:07 Taipei time), this repository at commit `1b5e3ef`, `toyblocks_v3` at Hugging Face commit `c9dda61673b2ccceb58b95ee2d0b7884a638dddd`, models `act_v2` (`7febf99f`), `act_v2_200k` (`b2c6ba82`), `act_v3` (`d096d3d9`); the SHA-256 of each `model.safetensors` matched the recorded value.

### 1. The new demonstrations are like the old ones (`logs/grasp_diag.txt`, `logs/consist_diag.txt`, `logs/align.log`)

| | toyblocks_v2 (episodes 0 to 141) | Part A (142 to 201) | Part B (202 to 260) |
|---|---|---|---|
| Frame of the first close command | 345 | 345 | 345 |
| Gripper tip minus green block at that frame, sideways x (cm) | -0.14 (sd 0.04) | -0.17 (sd 0.02) | -0.14 (sd 0.05) |
| ... away from the robot, y (cm) | -0.85 (sd 0.05) | -0.86 (sd 0.05) | -0.87 (sd 0.07) |
| Front camera: block rises in the picture, frames after it rises in the data (25 or 26 episodes per part) | median 5 | median 5 | median 5 |

- 44 pairs of one new and one old episode whose green block starts within 6 mm: the largest difference between their joint targets over frames 0 to 399 has a median of 0.113 rad. For 94 pairs of two old episodes it is also 0.113 rad. The gripper timing is the same in 44 of 44 pairs.
- Light: intensity 2578 to 7993 (toyblocks_v2), 2541 to 7917 (part A), 2649 to 7972 (part B); colour temperature 3008 to 6489 K, 3260 to 6483 K, 3039 to 6486 K.

So `act_v3` did not get worse because the new episodes were recorded differently or stored out of step.

### 2. On recorded observations act_v3 predicts as well as act_v2 (`data/offline_pred.csv`, `logs/offline_summary.txt`)

80 episodes (48 old, 16 of part A, 16 of part B), the frames at which a rollout asks the model (0, 100, 200, 300). Each model gets the recorded state and pictures through the code path of `scripts/rollout.py`; its 100 actions are compared with the recorded ones.

| Inference at frame | act_v2 | act_v2_200k | act_v3 |
|---|---|---|---|
| 0: distance of the gripper tip from the recorded one after 100 actions (cm, mean) | 1.83 | 1.65 | 1.28 |
| 100 | 0.85 | 0.87 | 0.63 |
| 200 | 0.81 | 0.70 | 0.39 |
| 300 | 0.40 | 0.38 | 0.28 |

At the grasp frame the mean error of each model is at most 0.3 cm sideways and 0.3 cm in depth for green blocks inside ±6.5 cm, also with the block on the far side, where `act_v3` fails in the rollout. So the failure is not visible when the model sees recorded observations. It appears only in the closed loop.

### 3. The rollout starts where no recorded episode starts (`logs/trace_summary.txt`, `data/traces_public_first6.npz`)

`scripts/rollout_g04diag.py` is `scripts/rollout.py` plus a per-step log (joint positions, action, block positions) that is off unless `G04_TRACE_DIR` is set (`scripts/make_diag_rollout.py` writes it).

- Rollout, step 0: joints `[0, -0.785, 0, -2.356, 0, 1.571, 0.785]`, the reset pose of the environment; gripper tip 76.7 cm high.
- `toyblocks_v3`, frame 0, mean over 261 episodes: joints minus reset pose `[-0.019, 0.236, -0.049, -0.105, -0.024, -0.015, -0.032]` rad; gripper tip 64.7 cm high (sd 0.31).
- Both models send the close command at steps 291 to 300. In the demonstrations it comes at frame 345 (step 350 counted from the reset).
- Public evaluation, seed 42, rounds 1 to 6: `act_v2` 6 of 6, sideways offset at the close command at most 0.36 cm. `act_v3` 3 of 6; solved rounds at most 0.84 cm, failed rounds at least 1.06 cm.
- `act_v3`, round 5 was solved in this run and failed in the run of 2026-12-24; the other five rounds agree. `act_v2` agrees in all six.

At the reset pose itself (`data/home_base.csv`; 2 held-out episodes recorded with the first steps kept, see 5): after 100 predicted actions the gripper tip is 4.5 cm (`act_v2`), 4.3 cm (`act_v2_200k`) and 5.4 cm (`act_v3`) from the recorded one, and up to 8 to 9 cm on the way. Five frames later (the first frame of the old recordings) it is 1.9, 1.5 and 1.0 cm.

### 4. Diagnostic: bring the arm to the demonstrations' start pose first (`logs/warm_summary.txt`, `data/traces_warm_act_v3_public20.npz`)

This is **not** the course's rollout and its numbers are not evaluation results. `G04_WARM="5:1.5"`: for the first 5 steps of a round the policy is not asked; the arm is sent towards the mean frame-0 joints of our demonstrations (reset pose + 1.5 x the difference), gripper open. Then the policy runs as usual with 100 actions per inference. The pair 5:1.5 was chosen in a calibration run (`logs/calib_summary.txt`): after 5 steps the joints are within 0.016 rad of the frame-0 mean (0.24 rad at the reset pose).

| Public evaluation, seed 42, rounds 1 to 20 | Solved |
|---|---|
| `act_v3`, course rollout (2026-12-24) | 7 |
| `act_v3` after the warm start | 17 |

10 rounds are solved only after the warm start, none only without it (exact McNemar test, p = 0.002). The close command now comes at steps 323 to 359. The three failures (rounds 8, 14, 18) have the green block behind and to the right of its default position and a sideways offset of 0.66 to 0.74 cm at the close command. Round 8 is also the only public round that `act_v2` fails.

### 5. Recording with the first steps kept (`scripts/recorder_keep_first_steps.patch`, `logs/night3.log`)

The patch reads `G04_SKIP_FRAMES` in our recorder (`packages/simulator/src/simulator/utils/lerobot_recorder.py`); 0 keeps every step. Test recording (seed 600, 2 attempts, both successful): 2,430 frames per episode instead of 2,425, and frame 0 is exactly the reset pose.

Between frame 0 and frame 1 joint 2 moves by 0.22 rad while the action stored with frame 0 is still the reset pose. The arm reaches a new target within one or two steps (the calibration run shows the same in the rollout environment), so the stored action seems to be one step behind the command that moved the arm. We did not look into this further.

### 6. Part C: 134 episodes that start at the reset pose (`logs/v4_progress.log`, `logs/rec_toyblocks_v4_w*.summary.log`)

4 workers x 3 chunks x 17 attempts with `G04_SKIP_FRAMES=0` (`scripts/worker_v4.sh`, `scripts/record_v4.sh`), 2026-12-25 02:04 to 05:09 Taipei time.

| Workers | Start ranges | Code | Seeds | Attempts | Episodes kept |
|---|---|---|---|---|---|
| 1, 2 | all blocks ±6 cm | this repository (`1b5e3ef`) + recorder patch | 611, 612, 613, 621, 622, 623 | 102 | 70 |
| 3, 4 | all blocks ±9 cm | `c443a39` (branch `v3-recording`) + recorder patch | 631, 632, 633, 641, 642, 643 | 102 | 64 |
| **Part C** (`toyblocks_v4c`) | | | | 204 | **134** |

134 episodes, 325,620 frames (2,430 each); every episode's first frame is exactly the reset pose (`logs/check_start_v4c.txt`). Uploaded on 2026-12-25 as [meeggggggg/toyblocks_v4c](https://huggingface.co/datasets/meeggggggg/toyblocks_v4c), commit `b60f37402394a0b947cbba5f0ff7e0aeb6c7ae17`, tags `v4c` and `v3.0`; the 17 large files on the Hub have the SHA-256 values of `logs/toyblocks_v4c_SHA256SUMS`, and the dataset can be read without logging in. Merged with `toyblocks_v3` (`records/setup/merge.py`, `toyblocks_v3` first) it gives `toyblocks_v4` (395 episodes, 958,545 frames), which was not uploaded.

In these recordings the cameras deliver a new picture every second frame and the picture follows the joints by one to two frames (`logs/lag_recorded.txt`: joint 2 jumps at frame 1, both pictures change at frame 2 and then at 4, 6, 8).

### 7. Pilot: act_v3 fine-tuned on part C does not work (`logs/pilot_train.log`, `logs/pilot_stats.txt`, `data/traces_pilot_c40k_*.npz`)

`lerobot-train --policy.path=checkpoints/act_v3 --dataset.repo_id=meeggggggg/toyblocks_v4c --steps=40000 --batch_size=8 --seed=1000` on the rented L40S (`scripts/night4.sh`; video decoding with `pyav` because `torchcodec` did not load there), all other settings as in the earlier runs (`logs/pilot_train_config.json`). 40,000 steps are 0.98 epochs of part C; 55 minutes; loss 0.032 at step 200, 0.025 at the end. Fine-tuning replaces the normalisation statistics by those of part C.

At the reset pose the prediction improves (2 held-out episodes, `logs/home_pilot.csv`): distance of the gripper tip from the recorded one after 100 actions 5.4 cm for `act_v3`, 2.1, 1.8, 2.3 and 2.3 cm after 10,000, 20,000, 30,000 and 40,000 steps.

Course rollout (unmodified policy path, 100 actions per inference, one test at a time, per-step log on):

| Test | pilot (40,000 steps) | act_v2 | act_v3 |
|---|---|---|---|
| Public evaluation, seed 42 | **0/50** | 49/50 | 9/28 (first 28 rounds) |
| ±6 cm, seed 7 | **0/50** | 38/50 | 13/50 |
| ±10 cm, seed 7 | **2/50** | 10/50 | not run |

The start is fixed and the grasp is not. The pilot now sends the close command at steps 340 to 353 in the public evaluation (demonstrations: step 350), so it follows the demonstrated timing from the reset pose. But at that step the gripper tip is on average 1.00 cm to the side (0.28 to 2.27) and 1.71 cm in front of the block centre (0.93 to 2.22), against 0.15 and 0.86 cm in the demonstrations, and the gripper closes on nothing in all 50 rounds. `act_v3` after the warm start of section 4 was at 0.23 and 0.45 cm.

We do not know why the pilot ends beside the block. Two things that differ from `act_v3` with the warm start are the 40,000 further steps on part C alone and the changed normalisation statistics; neither was tested separately.

### 8. The models take part of the target from the joint positions (`data/state_swap.csv`, `logs/state_swap.txt`)

40 episodes of `toyblocks_v3`, frame 200 (the arm is about 5 cm from the green block and moving towards it). Each model gets the recorded pictures of frame 200 together with the joint positions of frame 190 or 210, which put the gripper tip 0.95 cm further back or further on along its path. If a model located the block only in the pictures, the point above the block at which its 100 actions end would not move.

| | act_v2 | act_v3 | pilot |
|---|---|---|---|
| Part of the shift that the end point follows (mean of both directions) | 0.36 | 0.40 | 0.42 |
| Sideways (x): end point moves, for 0.61 cm of shift | 0.16 cm | 0.27 cm | 0.30 cm |
| In depth (y): end point moves, for 0.71 cm of shift | 0.32 cm | 0.26 cm | 0.27 cm |

So about 40% of a deviation of the arm from the demonstrated path is carried into the grasp point, sideways more for `act_v3` and the pilot than for `act_v2`. In scripted demonstrations the arm is always at the same place relative to the block at a given frame, so the joint positions predict the target and the model has no reason to rely on the pictures alone. This explains why a wrong start (section 3) ends in a wrong grasp point; it does not explain the size of the pilot's error.

## Status (2026-12-25, 15:30 Taipei time)

- The submitted model stays `act_v2` (rule 3 in [`../stress/`](../stress/README.md)): no other model is better.
- `act_v2_200k` was not tested on the public evaluation and the ±10 cm test; the machine time went to the work above.
- Part C is public (section 6). The pilot checkpoint was not kept: it does not work, and its training command, settings and log are here.
- Machine: GlowsAI L40S instance `G04-improve-1225`, rented 2026-12-25 00:07, released 15:27 Taipei time, 12.74 credits. From about 05:30 to 14:55 it could not be reached from the chat (the SSH connection had dropped); the scripts ran on by themselves until 12:47 and the machine then stood idle.
- Not done: a model trained from scratch on `toyblocks_v4`, and a test of whether the stored action is one step late (section 5).

## Files

- `scripts/`: the diagnosis scripts as they ran on the machine (`grasp_diag.py`, `consist_diag.py`, `align_diag.py`, `offline_diag.py`, `offline_home.py`, `trace_summary.py`, `calib_summary.py`, `warm_summary.py`), the modified rollout, the run scripts (`night*.sh`, `warm.sh`) and the recording scripts.
- `data/`: per-episode and per-prediction tables, and the per-step logs of the rollouts (first 600 steps; columns: 9 joint positions, 8 action values, x y z of the green, blue and red block), also for the pilot's 150 rounds.
- `logs/`, `rollout/`: outputs of the scripts and the per-round logs written by the rollout.
