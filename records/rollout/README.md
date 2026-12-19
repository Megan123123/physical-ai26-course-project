# G04 evaluation records (toy blocks)

Evaluation of the two ACT policies in `eval/toy_blocks_collection_eval.py`, run on 2026-12-19 and 2026-12-20 (Taipei time).

## Results

| | act_v1 (before) | act_v2 (after) |
|---|---|---|
| **Successful rounds** | **0 of 50 (0%)** | **49 of 50 (98%)** |
| 95% confidence interval (Wilson) | 0% to 7.1% | 89.5% to 99.6% |
| Rounds that started in cells the training data covers: block positions | 0 of 50 | 50 of 50 |
| Rounds that started in cells the training data covers: lighting | 10 of 50 | 50 of 50 |

Both policies got the same 50 start conditions, round by round. act_v2 succeeded in 49 rounds in which act_v1 failed, and there was no round the other way around (exact McNemar test, p = 3.6e-15).

![Start conditions of training and evaluation](rollout_start_conditions.png)

Start conditions of the training episodes (grey circles) and of the 50 evaluation rounds (blue dots: succeeded, orange crosses: failed). Top: act_v1. Bottom: act_v2.

Distance from a block's start position in the evaluation to the nearest start position in the training data (median over the 50 rounds):

| Block | toyblocks_v1 | toyblocks_v2 |
|---|---|---|
| Blue cylinder | 3.1 cm | 0.5 cm |
| Green bridge | 17.6 cm | 0.6 cm |
| Red triangle | 15.6 cm | 0.5 cm |

toyblocks_v2 has wider ranges and also 4.4 times as many episodes, so this comparison does not separate the effect of the two.

### The one failed act_v2 round

Round 8 (episode 7) is the only failure. A second run of the same round failed in the same way (`videos/act_v2_round08_failed.mp4`). The gripper closed too early on the first block, the green bridge. It touched only a corner and turned the block. The arm then went on to the box with an empty gripper and never picked up a block.

### What act_v1 does

We filmed rounds 1 to 3 of act_v1. The green bridge and the red triangle stayed on the table in all three. Only the blue cylinder, whose training positions are closest to the evaluation positions, was picked up and placed in the box, and only in round 3 (`videos/act_v1_round03_failed.mp4`).

## What is evaluated

| | act_v1 | act_v2 |
|---|---|---|
| Training data | [toyblocks_v1](https://huggingface.co/datasets/meeggggggg/toyblocks_v1), 32 episodes | [toyblocks_v2](https://huggingface.co/datasets/meeggggggg/toyblocks_v2), 142 episodes |
| Checkpoint | [sunnyrch/act_v1](https://huggingface.co/sunnyrch/act_v1) | [sunnyrch/act_v2](https://huggingface.co/sunnyrch/act_v2) |
| Checkpoint commit | `33bbf31a90ef118404e576103b84bd43a627637c` | `7febf99f9846d6f9b7c03b77460dfb1eefb7c5a7` |
| SHA-256 of `model.safetensors` | `24ffb6813925d98a6ca3f01fe6aaca925bf27801edaef3a21a7c00258bfce36c` | `11dcfaaeafe5901ad313f2135b330419287f7c9b32e2e3ea62b10eb19c5d5271` |
| Training | 100,000 steps, batch size 8, chunk size 100 | Same |

Both policies use the same machine and the same seed. Only the training data differs.

## Command

Run once per checkpoint, with the unmodified `scripts/rollout.py`:

```bash
python scripts/rollout.py \
    --task=eval/toy_blocks_collection_eval.py \
    --policy_type=lerobot-act \
    --policy_checkpoint_path=checkpoints/act_v2 \
    --device=cuda --enable_cameras --headless \
    --eval_rounds=50 --seed=42
```

Then compare each rollout with the training data:

```bash
python scripts/store.py compare --store stores/toyblocks_v2 \
    --spec my_specs/object_pose.ttl my_specs/image_augmentation.ttl \
    --rollout-log outputs/rollout/<timestamp>.jsonl
```

SHA-256 of the evaluation file: `e14a0997c2c786ecbf1511824ad2f3ed17d164f7793d1e38441e28088ddb0813`.

act_v2 was first started in parallel with act_v1. Two simulators on one GPU slowed each other down, so it was stopped during its fourth round and started again from round 1 after act_v1 had finished. The results above come from the two complete runs.

## Files

- `rollout_results.csv`: start conditions and outcome of every round, for both policies.
- `v1/`, `v2/`: rollout log (`rollout_act_*.jsonl`), console logs, and the output of `store.py compare` (`logs/compare_act_*.log`, `findings/`, `figures/`).
- `videos/`: four filmed rounds, front camera on the left and wrist camera on the right. They were filmed in separate runs after the evaluation with a copy of `scripts/rollout.py` that also saves the camera images. We filmed 9 rounds in total (act_v1: 1 to 3; act_v2: 1 to 5 and 8), and all ended like the same round in the evaluation.
- `trial/`: short runs to check the setup, and the act_v2 run that was stopped. They do not count as results.
- `setup/`: scripts and package versions (below).

## Machine

GlowsAI L40S virtual machine, Ubuntu 24.04, NVIDIA driver 580.126.09, Isaac Sim 5.1.0, Isaac Lab 2.3.2, code commit `948f406`.
`setup/venv-rollout-freeze.txt` lists the installed packages. The versions are the same as on the recording machine (`../setup/venv-sim-freeze.txt`).

The scripts in `setup/` expect to be in `~/g04/`.

- `rollout_setup.sh`: prepares a fresh machine.
- `rollout_run.sh`: downloads one checkpoint and evaluates it, for example `bash rollout_run.sh v2 <checkpoint commit> 50`.
- `eval_all.sh`, `eval_rest.sh`: the scripts that started the act_v1 run, and then the act_v2 run, `compare` and the filming.
- `make_video_rollout.py`, `rollout_video_run.sh`: make and run the copy of `scripts/rollout.py` that films the rounds.
- `fast_wheels.py`, `wheels-hashed.txt`, `install_fast.sh`, `install_fast.log`: PyPI was very slow on this machine, so the same package versions were downloaded from a mirror and checked against the SHA-256 values published by PyPI. LeIsaac was installed from a local clone of the pinned commit `24d3bcd`.
