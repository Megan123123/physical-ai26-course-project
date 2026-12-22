# Training records

Training ran on a separate machine (NVIDIA GeForce RTX 4080 SUPER) with LeRobot 0.4.4. The command is in [`reproduce.md`](../../reproduce.md), section 4.

| File | Content |
|---|---|
| `act_v1_wandb_metrics.csv` | W&B export of the act_v1 run: one row every 200 steps (500 rows), with total loss, L1 loss, KL loss, learning rate, gradient norm, epochs, samples and step times. |
| `act_v2_wandb_metrics.csv` | The same for act_v2. |
| `plot_loss.py` | Draws `loss_curves.png` from the CSV files, with no smoothing. A run is drawn only if its CSV file is here. |
| `loss_curves.png` | Total loss, L1 loss and KL loss of act_v1 and act_v2 against the training step. |

| | act_v1 | act_v2 |
|---|---|---|
| Dataset | toyblocks_v1 | toyblocks_v2 |
| Steps | 100,000 | 100,000 |
| Epochs | 10.31 | 2.32 |
| Total loss at step 100,000 | 0.028046 | 0.032935 |

The log of act_v2_200k (toyblocks_v2, 200,000 steps) is not here yet.
