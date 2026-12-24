# Why act_v3 fails: rollouts start from a pose that the data never shows (2026-12-25)

`act_v3` (trained on `toyblocks_v3`) solved 9 of the first 28 public rounds, `act_v2` 27 of the same 28 ([`../stress/`](../stress/README.md)). This folder holds the search for the reason. Status: the reason below is supported by a diagnostic run; the fix (new recordings and a new model) is in progress and its results will be added here.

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

## In progress

- **Part C**: 4 workers x 3 chunks x 17 attempts with `G04_SKIP_FRAMES=0` (`scripts/worker_v4.sh`, seeds 611 to 643). Workers 1 and 2 use this repository's ranges (all blocks ±6 cm), workers 3 and 4 the ranges of `toyblocks_v3` part B (±9 cm, commit `c443a39`). Started 2026-12-25 02:04 Taipei time.
- Then (`scripts/night4.sh`): merge (`toyblocks_v4c` = part C, `toyblocks_v4` = `toyblocks_v3` + part C), a pilot fine-tune of `act_v3` on part C (40,000 steps, same settings as before), the offline check at the reset pose, and the course's rollout on the public evaluation and the ±6 cm test.

## Files

- `scripts/`: the diagnosis scripts as they ran on the machine (`grasp_diag.py`, `consist_diag.py`, `align_diag.py`, `offline_diag.py`, `offline_home.py`, `trace_summary.py`, `calib_summary.py`, `warm_summary.py`), the modified rollout, the run scripts (`night*.sh`, `warm.sh`) and the recording scripts.
- `data/`: per-episode and per-prediction tables, and the per-step logs of the rollouts (first 600 steps; columns: 9 joint positions, 8 action values, x y z of the green, blue and red block).
- `logs/`, `rollout/`: outputs of the scripts and the per-round logs written by the rollout.
