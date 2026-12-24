# Training records

Training ran on a separate machine (NVIDIA GeForce RTX 4080 SUPER) with LeRobot 0.4.4. The command is in [`reproduce.md`](../../reproduce.md), section 4. The 200,000-step runs use the same command with `--steps=200000`.

| File | Content |
|---|---|
| `<name>_wandb_metrics.csv` | W&B export of one training run: one row every 200 steps, with total loss, L1 loss, KL loss, learning rate, gradient norm, epochs, samples and step times. |
| `plot_loss.py` | Draws `loss_curves.png` from the CSV files. A run is drawn only if its CSV file is here. |
| `loss_curves.png` | Loss of the four runs against the training step. Panels a and b: total loss as logged. Panels c and d: L1 and KL loss as logged (faint) and their rolling mean over 10 logged points. |

| | act_v1 | act_v2 | act_v2_200k | act_v3 |
|---|---|---|---|---|
| Dataset | toyblocks_v1 | toyblocks_v2 | toyblocks_v2 | toyblocks_v3 |
| Episodes | 32 | 142 | 142 | 261 |
| Steps | 100,000 | 100,000 | 200,000 | 200,000 |
| Epochs | 10.31 | 2.32 | 4.65 | 2.53 |
| Total loss at step 100,000 | 0.028046 | 0.032935 | 0.032561 | 0.034625 |
| Total loss at the last step | 0.028046 | 0.032935 | 0.024268 | 0.025801 |
| Hugging Face | sunnyrch/act_v1 | sunnyrch/act_v2 | sunnyrch/act_v2_200k | sunnyrch/act_v3 |

act_v2 and act_v2_200k use the same data, settings and seed, so their curves lie on top of each other up to step 100,000 (largest difference in the total loss 0.0027).
