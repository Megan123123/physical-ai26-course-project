# G04 recording records (toy blocks)

Records of the two datasets we recorded on 2026-12-18 for `HCIS-ToyBlocksCollection-SingleArm-v0`.

| | toyblocks_v1 (before) | toyblocks_v2 (after) |
|---|---|---|
| Recording ranges | Course defaults | Widened around the public evaluation ranges |
| Code commit | `60e3e6e` | `1643fda` |
| Attempts | 51 | 204 |
| Successful episodes kept | 32 | 142 |
| Frames | 77,600 | 344,350 |
| Blue block cells covered | 2/9 | 9/9 |
| Green block cells covered | 0/9 | 9/9 |
| Red block cells covered | 0/9 | 9/9 |
| Lighting cells covered | 2/9 | 9/9 |
| Coverage specs in `my_specs/` | Not met | Met |
| Policy success in the public evaluation, 50 rounds ([details](rollout/README.md)) | act_v1: 0/50 | act_v2: 49/50 |
| Dataset | [meeggggggg/toyblocks_v1](https://huggingface.co/datasets/meeggggggg/toyblocks_v1) | [meeggggggg/toyblocks_v2](https://huggingface.co/datasets/meeggggggg/toyblocks_v2) |

A cell counts as covered when at least 2 episodes start in it.

## Coverage figures

| | toyblocks_v1 | toyblocks_v2 |
|---|---|---|
| Blue block | ![v1 blue](v1/figures/object_pose__blue_block.png) | ![v2 blue](v2/figures/object_pose__blue_block.png) |
| Green block | ![v1 green](v1/figures/object_pose__green_block.png) | ![v2 green](v2/figures/object_pose__green_block.png) |
| Red block | ![v1 red](v1/figures/object_pose__red_block.png) | ![v2 red](v2/figures/object_pose__red_block.png) |
| Lighting | ![v1 light](v1/figures/image_augmentation__rect_light.png) | ![v2 light](v2/figures/image_augmentation__rect_light.png) |

## Folders

- `v1/`, `v2/`: output of `scripts/store.py ingest` and `verify` (`dataset.ttl`, `specs/`, `findings/`, `figures/`), and `logs/` of recording, verification and upload.
- `test/`: logs of the short test recordings made before each version.
- `setup/`: scripts and package versions of the recording machine.
- [`rollout/`](rollout/README.md): evaluation of the policies trained on the two datasets.
- [`stress/`](stress/README.md): harder tests of act_v2 (wider block ranges), 2026-12-20 and 21.
- [`v3/`](v3/README.md): toyblocks_v3 = toyblocks_v2 plus 119 episodes recorded on 2026-12-21 for the weakness found in the stress test. Uploaded on 2026-12-23: [meeggggggg/toyblocks_v3](https://huggingface.co/datasets/meeggggggg/toyblocks_v3), commit `c9dda61673b2ccceb58b95ee2d0b7884a638dddd`.

## Start pose (2026-12-25)

[`start_pose/`](start_pose/README.md): the course recorder drops the first 5 steps of every episode, so no recorded frame shows the reset pose from which every rollout starts. Diagnosis, a warm-start check (`act_v3`: 17 instead of 7 of the first 20 public rounds), the recording of part C with those steps kept (134 episodes) and a pilot fine-tune of `act_v3` on it, which fixed the start but not the grasp (0 of 50 public rounds). The submitted model stays `act_v2`.

## Recording machine

GlowsAI L40S virtual machine, Ubuntu 24.04, NVIDIA driver 580.126.09, Isaac Sim 5.1.0, Isaac Lab 2.3.2.
The simulator was installed on the host, following `make install-sim` without `flash-attn` (only GR00T needs it).
`setup/setup_gen.sh` installed `uv`, `ffmpeg` and the repository; its last step, `make install-gen`, was not completed on this machine because training runs elsewhere.
The scripts expect to be in `~/g04/`.

## Seeds

Each run used `--num_demos 17 --num_envs 1`.

- toyblocks_v1: 101, 102, 103
- toyblocks_v2: 311, 312, 313, 321, 322, 323, 331, 332, 333, 341, 342, 343
- toyblocks_v3, new parts: 511, 512, 513, 521, 522, 523 (part A), 531, 532, 533, 541, 542, 543 (part B)
- part C (2026-12-25, first 5 steps kept, see `start_pose/`): 611, 612, 613, 621, 622, 623 (±6 cm), 631, 632, 633, 641, 642, 643 (±9 cm); test recording 600
