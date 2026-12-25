# Reproduce: G04, Toy Blocks Collection

Group: G04 (the members are listed in report.pdf).

Task: `HCIS-ToyBlocksCollection-SingleArm-v0`. Policy: ACT (`--policy.type=act`), trained with the same settings on versions of our dataset. **The submitted checkpoint is act_v2** (`sunnyrch/act_v2`, commit `7febf99f9846d6f9b7c03b77460dfb1eefb7c5a7`). Steps 1 to 5 reproduce it and its predecessor act_v1. Step 6 lists the later experiments, none of which gave a better checkpoint.

## Links

- Code: https://github.com/Megan123123/physical-ai26-course-project (evaluation was run at commit `948f406e09ffd0ef40005ce9f79333b013a092b6`)
- Dataset v1: https://huggingface.co/datasets/meeggggggg/toyblocks_v1 (tag `v1`, commit `23e81c75015766b2ebaedd17303d4eb164015c54`)
- Dataset v2: https://huggingface.co/datasets/meeggggggg/toyblocks_v2 (tag `v2`, commit `9d03902942fc67d2bb0e33409b5d404b8f3812d8`)
- Checkpoint v1: https://huggingface.co/sunnyrch/act_v1 (commit `33bbf31a90ef118404e576103b84bd43a627637c`)
- Checkpoint v2: https://huggingface.co/sunnyrch/act_v2 (commit `7febf99f9846d6f9b7c03b77460dfb1eefb7c5a7`)
- Records of every step: [records/](records/README.md)
- Later experiments (step 6): datasets [toyblocks_v3](https://huggingface.co/datasets/meeggggggg/toyblocks_v3) (commit `c9dda61673b2ccceb58b95ee2d0b7884a638dddd`) and [toyblocks_v4c](https://huggingface.co/datasets/meeggggggg/toyblocks_v4c) (commit `b60f37402394a0b947cbba5f0ff7e0aeb6c7ae17`); checkpoints [act_v2_200k](https://huggingface.co/sunnyrch/act_v2_200k) (commit `b2c6ba82bd83b143fcad00195f74ca04e138b0cb`) and [act_v3](https://huggingface.co/sunnyrch/act_v3) (commit `d096d3d9743873178be9c6415e1636db8dc1b0fa`)

## Files we changed or added

- `packages/simulator/src/simulator/tasks/toy_blocks_collection/toy_blocks_collection_env_cfg.py`: wider block positions and lighting for recording toyblocks_v2 (commit `1643fda61a16e15b8c986329810483bf88c72635`).
- `my_specs/object_pose.ttl` and `my_specs/image_augmentation.ttl`: our data specifications.
- `my_eval/`: harder copies of the public evaluation file for an extra test of our own.

The state machine, the policy architecture, `scripts/rollout.py` and the files in `eval/` are unchanged.

## Machines

| Step | Machine | GPU |
|---|---|---|
| Recording and verification | GlowsAI virtual machine, Ubuntu 24.04, NVIDIA driver 580.126.09 | L40S |
| Training | Windows 11 with WSL2, Ubuntu 24.04.3, Python 3.11.18, PyTorch 2.7.0+cu126, LeRobot 0.4.4 | RTX 4080 SUPER, 16 GB |
| Evaluation | GlowsAI virtual machine, Ubuntu 24.04, NVIDIA driver 580.126.09 | L40S |

Simulator: Isaac Sim 5.1.0 and Isaac Lab 2.3.2, installed on the host.

## 1. Set up

```bash
git clone https://github.com/Megan123123/physical-ai26-course-project.git
cd physical-ai26-course-project
make install-gen    # general environment: training and verification
make install-sim    # simulator environment: recording and evaluation
export HF_USER=<your Hugging Face user>
```

On our recording and evaluation machines we installed the simulator environment without `flash-attn`, which only GR00T needs. The package versions are in `records/setup/venv-sim-freeze.txt`.

## 2. Record the datasets (optional)

Both datasets are public, so this step can be skipped.

| | Code commit | Seeds |
|---|---|---|
| toyblocks_v1 | `60e3e6ec4c347115e1da25fcbc75410c79f1bafd` | 101, 102, 103 |
| toyblocks_v2 | `1643fda61a16e15b8c986329810483bf88c72635` | 311, 312, 313, 321, 322, 323, 331, 332, 333, 341, 342, 343 |

Check out the commit of the version, then run this command once per seed, in the simulator environment (`make launch-sim`):

```bash
python scripts/datagen/generate.py \
    --task HCIS-ToyBlocksCollection-SingleArm-v0 \
    --num_demos 17 --num_envs 1 --seed <seed> \
    --device cuda --enable_cameras --headless \
    --record --use_lerobot_recorder \
    --lerobot_dataset_repo_id ${HF_USER}/<part name>
```

Merge the parts of one version into one dataset. The script is in the main branch:

```bash
git checkout main
REPO_DIR=$PWD python records/setup/merge.py <output name> <part 1> <part 2> ...
```

## 3. Verify the datasets

Run in the general environment (`make launch-gen`), on the main branch:

```bash
for V in v1 v2; do
  hf download meeggggggg/toyblocks_$V --repo-type dataset --revision $V \
    --local-dir datasets/meeggggggg/toyblocks_$V
  python scripts/store.py ingest --dataset datasets/meeggggggg/toyblocks_$V
  python scripts/store.py verify --store stores/toyblocks_$V \
    --spec my_specs/object_pose.ttl my_specs/image_augmentation.ttl
done
```

Expected result: the coverage specifications are not met for toyblocks_v1 and are met for toyblocks_v2 (9 of 9 cells for each block and for the lighting).

## 4. Train (optional)

Both checkpoints are public, so this step can be skipped. Run in the general environment, after step 3 has downloaded the datasets:

```bash
for V in v1 v2; do
  lerobot-train \
    --dataset.repo_id=meeggggggg/toyblocks_$V \
    --dataset.root=datasets/meeggggggg/toyblocks_$V \
    --policy.type=act --policy.device=cuda \
    --policy.chunk_size=100 --policy.n_action_steps=100 \
    --batch_size=8 --num_workers=4 \
    --steps=100000 --save_freq=20000 \
    --output_dir=outputs/train/act_$V --job_name=act_$V \
    --wandb.enable=true \
    --policy.push_to_hub=true --policy.private=false \
    --policy.repo_id=${HF_USER}/act_$V
done
```

This is the command of our two runs (`${HF_USER}` was `sunnyrch`). All other settings are the defaults of LeRobot 0.4.4: AdamW with learning rate 1e-5, and seed 1000. Each run took about 3 hours 15 minutes and used at most 6.6 GB of GPU memory. The full settings of each run are in `train_config.json` next to the checkpoint. The two files differ only in the dataset, the names and the run ID.

## 5. Evaluate

Run in the simulator environment (`make launch-sim`). The `hf` command also works from the general environment.

```bash
hf download sunnyrch/act_v1 --revision 33bbf31a90ef118404e576103b84bd43a627637c --local-dir checkpoints/act_v1
hf download sunnyrch/act_v2 --revision 7febf99f9846d6f9b7c03b77460dfb1eefb7c5a7 --local-dir checkpoints/act_v2

for V in v1 v2; do
  python scripts/rollout.py \
    --task=eval/toy_blocks_collection_eval.py \
    --policy_type=lerobot-act \
    --policy_checkpoint_path=checkpoints/act_$V \
    --device=cuda --enable_cameras --headless \
    --eval_rounds=50 --seed=42 --num_envs=1
done
```

| Checkpoint | Success rate over 50 rounds | Time on one L40S |
|---|---|---|
| act_v1 | 0% (0 of 50) | about 2 hours |
| act_v2 | 98% (49 of 50) | about 1 hour 20 minutes |

`--num_envs=1` is the default and was used for both results. Run one evaluation at a time. Two simulators on the same GPU were much slower in our test.

Compare each rollout with the training data, in the general environment:

```bash
python scripts/store.py compare --store stores/toyblocks_v2 \
    --spec my_specs/object_pose.ttl my_specs/image_augmentation.ttl \
    --rollout-log outputs/rollout/<timestamp>.jsonl
```

Our logs, the outcome of every round and filmed rounds are in [records/rollout/](records/rollout/README.md).

## 6. Later experiments (not needed for the submitted checkpoint)

All tests below use the unmodified `scripts/rollout.py` with `--num_envs=1`, one test at a time, unless a line says otherwise.

| Experiment | How | Result | Record |
|---|---|---|---|
| Harder tests of act_v2 | `my_eval/run_stress.sh checkpoints/act_v2 50` (blocks within ±6 cm and ±10 cm, seed 7; 100 and 25 actions per inference) | ±6 cm 38/50, ±10 cm 10/50; with 25 actions per inference 16/50 and 4/50, public 14/50 | [records/stress/](records/stress/README.md) |
| act_v2_200k | the command of step 4 on toyblocks_v2 with `--steps=200000` | ±6 cm 40/50 (act_v2 38/50); public evaluation and ±10 cm not run | [records/stress/](records/stress/README.md), [records/training/](records/training/README.md) |
| toyblocks_v3 and act_v3 | toyblocks_v2 plus 119 episodes with the green block on the far side or all blocks within ±9 cm (branch `v3-recording`, seeds in [records/README.md](records/README.md)); the command of step 4 with `--steps=200000` | public 9/28 (act_v2 27/28 on the same rounds), ±6 cm 13/50 | [records/v3/](records/v3/README.md), [records/stress/](records/stress/README.md) |
| Why act_v3 fails | per-step rollout log and offline predictions (`records/start_pose/scripts/`) | the recorder drops the first 5 steps of each episode, so no recorded frame shows the reset pose from which a rollout starts | [records/start_pose/](records/start_pose/README.md) |
| Warm start (diagnostic, not the course rollout) | `records/start_pose/scripts/rollout_g04diag.py` with `G04_WARM="5:1.5"` | act_v3: 17 of the first 20 public rounds instead of 7 | [records/start_pose/](records/start_pose/README.md) |
| toyblocks_v4c and a fine-tuned act_v3 | recording with `records/start_pose/scripts/recorder_keep_first_steps.patch` and `G04_SKIP_FRAMES=0` (134 episodes); `lerobot-train --policy.path=checkpoints/act_v3 --dataset.repo_id=meeggggggg/toyblocks_v4c --steps=40000 --batch_size=8 --seed=1000` | public 0/50, ±6 cm 0/50, ±10 cm 2/50; checkpoint not kept | [records/start_pose/](records/start_pose/README.md) |

Loss curves of the four training runs from their logged values: [records/training/](records/training/README.md).
