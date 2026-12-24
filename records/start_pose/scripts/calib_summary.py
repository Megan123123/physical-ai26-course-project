"""G04: calibration of the warm start. After K warm steps, how far are the joints from frame 0 of the demonstrations, and the following steps from frames 1-20?"""
import os, numpy as np, pandas as pd
R = "/home/glows/physical-ai26-course-project/outputs/trace/calib/"; D = "/home/glows/g04/diag/v3/"
pairs = [(int(p.split(":")[0]), float(p.split(":")[1])) for p in "5:1.0,5:1.5,5:2.0,5:3.0,4:2.0,6:1.5,8:1.0,10:1.0,3:3.0,6:2.0".split(",")]
d = pd.read_parquet(D + "data/chunk-000/file-000.parquet", columns=["observation.state", "episode_index", "frame_index"]); d = d[d.frame_index < 30]
S = np.stack([np.stack(g.sort_values("frame_index")["observation.state"].values) for _, g in d.groupby("episode_index")])[:, :, :7]  # episodes x 30 x 7
mu, sd = S.mean(0), S.std(0)
print("demonstration frame 0: mean", np.round(mu[0], 3), "sd", np.round(sd[0], 3))
for i, (K, s) in enumerate(pairs):
    f = R + f"round{i+1:02d}.npy"
    if not os.path.exists(f): continue
    q = np.load(f)[:, :7]
    # nearest demonstration frame (mean trajectory) to the state at the first policy step
    dist = np.abs(q[K] - mu).max(1); j = int(dist.argmin())
    z = np.abs(q[K] - mu[0]) / sd[0]
    print(f"K={K} s={s}: joints at step {K}: {np.round(q[K], 3)} | max abs diff to frame 0 mean {np.abs(q[K]-mu[0]).max():.3f} rad (joint {int(np.abs(q[K]-mu[0]).argmax())+1}) | nearest mean frame {j}: {dist[j]:.3f} | +5 steps vs frame 5: {np.abs(q[K+5]-mu[5]).max():.3f}, +15 vs frame 15: {np.abs(q[K+15]-mu[15]).max():.3f}")
