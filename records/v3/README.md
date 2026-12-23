# toyblocks_v3 (recorded 2026-12-21)

`toyblocks_v3` is `toyblocks_v2` plus 119 new episodes. The new episodes aim at the weakness found in the stress test ([`../stress/`](../stress/README.md)): `act_v2` misses the green block when it starts on the far side or beyond ±6 cm.

**Status on 2026-12-23:** uploaded to Hugging Face as [meeggggggg/toyblocks_v3](https://huggingface.co/datasets/meeggggggg/toyblocks_v3), tag `v3`, commit `c9dda61673b2ccceb58b95ee2d0b7884a638dddd`. No model has been trained on it yet.

## What was recorded

| Part | Start ranges (offset from each block's default position) | Code commit (branch `v3-recording`) | Seeds | Attempts | Episodes kept |
|---|---|---|---|---|---|
| `toyblocks_v2` | all blocks ±6 cm | `1643fda` | 311 to 343 | 204 | 142 |
| A, green block on the far side | green: x ±7 cm, y +2.5 to +8.5 cm; blue and red: ±7 cm | `d569b277160df28c8508249916e3a6d2347ed689` | 511, 512, 513, 521, 522, 523 | 102 | 60 |
| B, wider | all blocks ±9 cm | `c443a39d884d16fd4f35b6a00230e66e7d96126c` | 531, 532, 533, 541, 542, 543 | 102 | 59 |
| **toyblocks_v3** | | | | 408 | **261** |

- Lighting is the same as for `toyblocks_v2` (intensity 2500 to 8000, 3000 to 6500 K). The minimum distance between blocks is 8 cm.
- Only episodes in which the state machine succeeded are kept. 261 episodes, 632,925 frames (2,425 frames each, 60 Hz).
- One of the new episodes has the instruction text with colours ("the green object, ...") instead of shapes ("the bridge, ..."). The environment picks the wording at random. ACT does not use the text.

## Where the green block starts

| | toyblocks_v2 | Part A | Part B | toyblocks_v3 |
|---|---|---|---|---|
| Episodes | 142 | 60 | 59 | 261 |
| Green block on the far side (more than 3.5 cm in +y) | 36 | 53 | 23 | 112 |
| Green block beyond ±6 cm | 0 | 31 | 35 | 66 |
| Any block beyond ±6 cm | 0 | | | 97 |

## Check

`scripts/store.py verify` with `my_specs/object_pose.ttl` and `my_specs/image_augmentation.ttl`: coverage specifications met (9 of 9 cells for each block and for the lighting). The warnings in `logs/verify_toyblocks_v3.log` are the new start positions outside the ±6 cm area of the specification; they are intended.

## How

On a GlowsAI L40S virtual machine (same image as before), 4 recordings at the same time, 3 chunks of 17 attempts each (`setup/worker_v3.sh`, `setup/record_v3.sh`), 2026-12-21 13:35 to 16:41 Taipei time. Parts were merged with `records/setup/merge.py` in this order: `toyblocks_v2`, then w1c1 to w2c3 (part A), then w3c1 to w4c3 (part B). So episodes 0 to 141 are `toyblocks_v2`, 142 to 201 part A, 202 to 260 part B.

## Machine and backup

GlowsAI L40S instance `G04-record-v3`, rented 2026-12-21 13:14, released the same day after the backup (3.33 credits). The 12 recorded parts (119 episodes, 288,575 frames, 2.0 GB as tar files) were copied off the machine and checked against their SHA-256 sums. The merged dataset can be rebuilt from these parts and `toyblocks_v2` (Hugging Face commit `9d03902942fc67d2bb0e33409b5d404b8f3812d8`) with `records/setup/merge.py`. The upload to Hugging Face needs a login by the dataset owner.

2026-12-22, 22:50 Taipei time: a new instance (`G04-upload-test`) was rented for the upload, but its connection to hosts outside Taiwan was very slow at that hour (GitHub and the copy of the backup at about 40 KB/s, against 1.7 MB/s on the afternoon of 12-21; Hugging Face itself at about 3 MB/s). The 2.0 GB backup would have needed more than 14 hours, so the instance was released after 12 minutes (0.2 credit) and the upload moved to the daytime of 2026-12-23.

## Files

- `dataset.ttl`, `findings/`, `figures/`, `specs/`: the store made by `scripts/store.py ingest` and `verify`.
- `logs/`: recording, merge and verification logs.
- `toyblocks_v3_SHA256SUMS`: checksums of the files of the merged dataset.

## Upload (2026-12-23)

On a new GlowsAI L40S instance (`G04-upload-1223`) the 12 backed-up parts were checked against their SHA-256 sums (12 of 12), unpacked and merged again with `toyblocks_v2` (commit `9d03902942fc67d2bb0e33409b5d404b8f3812d8`) in the same order (`setup/build_v3.sh`). The result has 261 episodes and 632,925 frames. 33 of its 34 files have the same SHA-256 as the files merged on 2026-12-21 (`toyblocks_v3_SHA256SUMS`); `meta/stats.json` differs in its bytes but holds the same 448 values. `store.py verify` again reports that the coverage specifications are met. Logs: `logs/build_toyblocks_v3_20261223.log`, `logs/upload_toyblocks_v3.log`.
