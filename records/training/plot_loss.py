"""G04: training loss curves from the W&B exports of the training runs.

usage: python records/training/plot_loss.py
Reads <name>_wandb_metrics.csv next to this file (one row every 200 steps) and writes loss_curves.png.
A run is drawn only if its CSV file is present. Values are plotted as logged, with no smoothing.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
import pandas as pd

HERE = Path(__file__).resolve().parent
RUNS = {  # name: (label, colour, line style)
    "act_v1": ("act_v1 (toyblocks_v1, 32 episodes)", "#6B6B6B", "--"),
    "act_v2": ("act_v2 (toyblocks_v2, 142 episodes)", "#0B5FA5", "-"),
    "act_v2_200k": ("act_v2_200k (toyblocks_v2, 200k steps)", "#B8510D", ":"),
}
PANELS = [("train/loss", "Total loss (L1 + 10 x KL)"),
          ("train/l1_loss", "L1 loss on the action chunk"),
          ("train/kld_loss", "KL term of the VAE")]

plt.rcParams.update({"font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "legend.fontsize": 8,
                     "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titlelocation": "left", "legend.frameon": False,
                     "savefig.dpi": 400, "savefig.bbox": "tight"})
data = {k: pd.read_csv(HERE / f"{k}_wandb_metrics.csv") for k in RUNS if (HERE / f"{k}_wandb_metrics.csv").exists()}
fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.9), sharex=True)
for ax, (column, title), letter in zip(axes, PANELS, "abc"):
    for name, d in data.items():
        label, colour, style = RUNS[name]
        ax.plot(d["_step"] / 1000, d[column], color=colour, ls=style, lw=1.0, label=label)
    ax.set_yscale("log")
    ax.yaxis.set_minor_formatter(mt.NullFormatter())
    ax.set_title(title)
    ax.set_xlabel("Training step (thousands)")
    ax.margins(x=0.03)
    ax.text(-0.18, 1.02, letter, transform=ax.transAxes, fontsize=10, fontweight="bold", va="bottom")
axes[1].set_yticks([0.03, 0.1, 0.3])
axes[1].yaxis.set_major_formatter(mt.FormatStrFormatter("%g"))
axes[0].set_ylabel("Loss (log scale)")
handles, labels = axes[0].get_legend_handles_labels()
fig.tight_layout(w_pad=1.2, rect=(0, 0.09, 1, 1))
fig.legend(handles, labels, loc="lower center", ncol=len(labels), handlelength=2.4)
fig.savefig(HERE / "loss_curves.png")
for name, d in data.items():
    last = d.iloc[-1]
    print(f"{name}: {len(d)} points, last step {int(last['_step'])}, loss {last['train/loss']:.6f}, "
          f"l1 {last['train/l1_loss']:.6f}, kld {last['train/kld_loss']:.6f}, epochs {last['train/epochs']:.2f}")
