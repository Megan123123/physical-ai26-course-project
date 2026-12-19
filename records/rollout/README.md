# G04 evaluation records (toy blocks)

Evaluation of the two ACT policies in `eval/toy_blocks_collection_eval.py`, started on 2026-12-19.

Status: the 50-round runs are in progress. Success rates, rollout logs and `compare` reports will be added here when both runs finish.

## What is evaluated

| | act_v1 (before) | act_v2 (after) |
|---|---|---|
| Training data | [toyblocks_v1](https://huggingface.co/datasets/meeggggggg/toyblocks_v1), 32 episodes | [toyblocks_v2](https://huggingface.co/datasets/meeggggggg/toyblocks_v2), 142 episodes |
| Checkpoint | [sunnyrch/act_v1](https://huggingface.co/sunnyrch/act_v1) | [sunnyrch/act_v2](https://huggingface.co/sunnyrch/act_v2) |
| Checkpoint commit | `33bbf31a90ef118404e576103b84bd43a627637c` | `7febf99f9846d6f9b7c03b77460dfb1eefb7c5a7` |
| SHA-256 of `model.safetensors` | `24ffb6813925d98a6ca3f01fe6aaca925bf27801edaef3a21a7c00258bfce36c` | `11dcfaaeafe5901ad313f2135b330419287f7c9b32e2e3ea62b10eb19c5d5271` |
| Training | 100,000 steps, batch size 8, chunk size 100 | Same |

Both policies use the same machine, the same seed and the same 50 start conditions. Only the training data differs.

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

SHA-256 of the evaluation file: `e14a0997c2c786ecbf1511824ad2f3ed17d164f7793d1e38441e28088ddb0813`.
The two runs share one GPU as two separate processes.

## Trial runs

Short runs to check the setup. They do not count as results.

| Policy | Rounds finished | Succeeded | Files |
|---|---|---|---|
| act_v1 | 2 | 0 | `trial/trial_act_v1.log`, `.jsonl` |
| act_v2 | 1 | 1 | `trial/trial_act_v2_video.log`, `.jsonl` (filmed; stopped on purpose after round 1) |

## Machine

GlowsAI L40S virtual machine, Ubuntu 24.04, NVIDIA driver 580.126.09, Isaac Sim 5.1.0, Isaac Lab 2.3.2, code commit `948f406`.
`setup/venv-rollout-freeze.txt` lists the installed packages. The versions are the same as on the recording machine (`../setup/venv-sim-freeze.txt`).

## Files in `setup/`

The scripts expect to be in `~/g04/`.

- `rollout_setup.sh`: prepares a fresh machine.
- `rollout_run.sh`: downloads one checkpoint and evaluates it, for example `bash rollout_run.sh v2 <checkpoint commit> 50`.
- `eval_all.sh`: the full evaluation of both checkpoints, `store.py compare`, then a few filmed rounds.
- `make_video_rollout.py`, `rollout_video_run.sh`: make and run a copy of `scripts/rollout.py` that also saves the camera images as MP4. Used only for the presentation video.
- `fast_wheels.py`, `wheels-hashed.txt`, `install_fast.sh`, `install_fast.log`: on this machine PyPI was very slow, so the same package versions were downloaded from a mirror and checked against the SHA-256 values published by PyPI. LeIsaac was installed from a local clone of the pinned commit `24d3bcd`.
