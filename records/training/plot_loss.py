"""G04: training loss curves from the W&B exports of the training runs.

usage: python records/training/plot_loss.py
Reads <name>_wandb_metrics.csv next to this file (one row every 200 steps) and writes loss_curves.png.
A run is drawn only if its CSV file is present.
Panels a and b show the logged total loss with no smoothing (b only after step 20,000, linear scale).
Panels c and d show the logged L1 and KL values as faint lines and their centred rolling mean over 10 logged points.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
import pandas as pd

HERE = Path(__file__).resolve().parent
RUNS = {  # name: (label, colour, line style)
    "act_v1": ("act_v1: toyblocks_v1, 100k steps", "#6B6B6B", (0, (4, 2))),
    "act_v2": ("act_v2: toyblocks_v2, 100k steps", "#0B5FA5", "-"),
    "act_v2_200k": ("act_v2_200k: toyblocks_v2, 200k steps", "#B8510D", (0, (6, 1.5, 1.5, 1.5))),
    "act_v3": ("act_v3: toyblocks_v3, 200k steps", "#3B7A2A", (0, (1.2, 1.2))),
}
WINDOW = 10  # rolling window in logged points (10 x 200 steps)

plt.rcParams.update({"font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "legend.fontsize": 8,
                     "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titlelocation": "left", "legend.frameon": False,
                     "savefig.dpi": 400, "savefig.bbox": "tight"})
data = {k: pd.read_csv(HERE / f"{k}_wandb_metrics.csv") for k in RUNS if (HERE / f"{k}_wandb_metrics.csv").exists()}


def draw(ax, column, smooth, first_step=0):
    for name, d in data.items():
        label, colour, style = RUNS[name]
        d = d[d["_step"] >= first_step]
        x = d["_step"] / 1000
        if smooth:
            ax.plot(x, d[column], color=colour, lw=0.4, alpha=0.22)
            ax.plot(x, d[column].rolling(WINDOW, center=True, min_periods=1).mean(), color=colour, ls=style, lw=1.3, label=label)
        else:
            ax.plot(x, d[column], color=colour, ls=style, lw=1.3, label=label)
    ax.set_xlabel("Training step (thousands)")
    ax.margins(x=0.03)


fig, ((axa, axb), (axc, axd)) = plt.subplots(2, 2, figsize=(7.2, 5.2))
draw(axa, "train/loss", False)
axa.set_yscale("log"); axa.set_ylim(top=20); axa.set_title("Total loss (L1 + 10 x KL)"); axa.set_ylabel("Loss (log scale)")
draw(axb, "train/loss", False, first_step=20000)
axb.set_title("Total loss after step 20,000"); axb.set_ylabel("Loss (linear scale)"); axb.set_ylim(0.02, 0.08)
draw(axc, "train/l1_loss", True)
axc.set_yscale("log"); axc.set_title("L1 loss on the action chunk"); axc.set_ylabel("Loss (log scale)")
axc.set_yticks([0.03, 0.1, 0.3]); axc.yaxis.set_major_formatter(mt.FormatStrFormatter("%g"))
draw(axd, "train/kld_loss", True)
axd.set_yscale("log"); axd.set_title("KL term of the VAE"); axd.set_ylabel("Loss (log scale)")
for ax in (axa, axc, axd):
    ax.yaxis.set_minor_formatter(mt.NullFormatter())
for ax, letter in zip((axa, axb, axc, axd), "abcd"):
    ax.text(-0.2, 1.02, letter, transform=ax.transAxes, fontsize=10, fontweight="bold", va="bottom")
handles, labels = axa.get_legend_handles_labels()
fig.tight_layout(w_pad=1.5, h_pad=1.4, rect=(0, 0.09, 1, 1))
fig.legend(handles, labels, loc="lower center", ncol=2, handlelength=3.2, columnspacing=2.5)
fig.savefig(HERE / "loss_curves.png")
for name, d in data.items():
    last = d.iloc[-1]
    print(f"{name}: {len(d)} points, last step {int(last['_step'])}, loss {last['train/loss']:.6f}, "
          f"l1 {last['train/l1_loss']:.6f}, kld {last['train/kld_loss']:.6f}, epochs {last['train/epochs']:.2f}")
