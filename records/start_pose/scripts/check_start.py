"""G04: does a recorded dataset start at the reset pose? usage: check_start.py DATASET_DIR. Exit 0 if every episode's first frame is within 0.01 rad of the home pose."""
import sys, glob, json, numpy as np, pandas as pd
root = sys.argv[1]; info = json.load(open(root + "/meta/info.json"))
d = pd.concat(pd.read_parquet(p, columns=["observation.state", "action", "episode_index", "frame_index"]) for p in sorted(glob.glob(root + "/data/**/*.parquet", recursive=True)))
home = np.array([0, -0.785398, 0, -2.356194, 0, 1.570796, 0.785398])
f0 = d[d.frame_index == 0]; s = np.stack(f0["observation.state"].values)[:, :7]; n = d.groupby("episode_index").size()
print("episodes", info["total_episodes"], "frames per episode", sorted(set(n.values)), "| first frame minus home, largest abs (rad):", np.round(np.abs(s - home).max(), 4))
e = d[d.episode_index == d.episode_index.min()].sort_values("frame_index")
for f in range(8): print(f, "state", np.round(np.asarray(e["observation.state"].iloc[f])[:7], 3), "action", np.round(np.asarray(e["action"].iloc[f]), 3))
sys.exit(0 if len(s) and np.abs(s - home).max() < 0.01 else 1)
