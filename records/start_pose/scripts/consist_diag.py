"""G04 diagnosis: for the same block positions, do the new episodes (parts A, B) show the same arm motion as the old ones (v2)?
1. Pairs of one v2 episode and one new episode whose green block starts within 6 mm: largest difference between their action sequences (joint targets, rad) over frames 0-399.
2. Joint targets at the grasp frame as a smooth function of the green start position, fitted on v2 only; residuals of v2 (leave-one-out style check by a held-out fifth) and of the new episodes inside the v2 range.
3. Light, block colours and the other blocks' start positions by part.
"""
import numpy as np, pandas as pd
D = "/home/glows/g04/diag/v3/"
d = pd.read_parquet(D + "data/chunk-000/file-000.parquet")
d = d[d.frame_index < 1300]
part = lambda ep: "v2" if ep < 142 else ("A" if ep < 202 else "B")
ep_act, start = {}, []
for ep, g in d.groupby("episode_index", sort=True):
    a = np.stack(g["action"].values); ep_act[ep] = a
    f = g.iloc[0]
    start.append(dict(ep=ep, part=part(ep), gx=f["object_position.green_block"][0], gy=f["object_position.green_block"][1], bx=f["object_position.blue_block"][0], by=f["object_position.blue_block"][1], rx=f["object_position.red_block"][0], ry=f["object_position.red_block"][1],
                      light=f["lighting.rect_light"][0], temp=f["lighting.rect_light"][1], task=int(f["task_index"]), gcol=str(np.round(np.asarray(f["object_color.green_block"], float), 2)), st0=np.round(np.asarray(f["observation.state"], float), 3)))
s = pd.DataFrame(start); pd.set_option("display.width", 220)
print("3. by part:"); print(s.groupby("part").agg(n=("ep", "size"), light_min=("light", "min"), light_max=("light", "max"), temp_min=("temp", "min"), temp_max=("temp", "max"), bx_sd=("bx", "std"), by_sd=("by", "std"), rx_sd=("rx", "std"), ry_sd=("ry", "std"), gx_min=("gx", "min"), gx_max=("gx", "max"), gy_min=("gy", "min"), gy_max=("gy", "max")).round(3).to_string())
print("task index by part:", s.groupby("part").task.value_counts().to_dict()); print("green colour values by part:", s.groupby("part").gcol.nunique().to_dict(), s.gcol.iloc[0], s.gcol.iloc[150])
print("start state spread (max over episodes minus min), per joint:", np.round(np.ptp(np.stack(s.st0.values), axis=0), 3))
print("\n1. matched pairs (green start within 6 mm):")
v, n = s[s.part == "v2"], s[s.part != "v2"]
rows = []
for _, a in n.iterrows():
    dist = np.hypot(v.gx - a.gx, v.gy - a.gy); j = dist.idxmin()
    if dist[j] < 0.006:
        b = v.loc[j]; da = np.abs(ep_act[a.ep][:400, :7] - ep_act[b.ep][:400, :7])
        rows.append(dict(new=a.ep, part=a.part, old=b.ep, mm=round(1000*dist[j], 1), max_rad=da.max(), at_frame=int(da.max(axis=1).argmax()), joint=int(da.max(axis=0).argmax()) + 1, at345=da[345].max(), grip_same=bool((ep_act[a.ep][:400, 7] == ep_act[b.ep][:400, 7]).all())))
m = pd.DataFrame(rows); print(len(m), "pairs"); print(m.round(4).head(12).to_string(index=False)); print("max joint difference over pairs: median", round(m.max_rad.median(), 4), "max", round(m.max_rad.max(), 4), "| same gripper timing in", int(m.grip_same.sum()), "of", len(m))
# control: v2 against v2
rows = []
for i, a in v.iterrows():
    o = v.drop(i); dist = np.hypot(o.gx - a.gx, o.gy - a.gy); j = dist.idxmin()
    if dist[j] < 0.006: rows.append(np.abs(ep_act[a.ep][:400, :7] - ep_act[o.loc[j].ep][:400, :7]).max())
print("control, v2 against v2:", len(rows), "pairs, median", round(float(np.median(rows)), 4), "max", round(float(np.max(rows)), 4))
print("\n2. joint targets at frame 345 against green start position (quadratic fit on four fifths of v2):")
def feats(t): return np.c_[np.ones(len(t)), t.gx, t.gy, t.gx**2, t.gy**2, t.gx*t.gy]
rng = np.random.default_rng(1); idx = rng.permutation(len(v)); tr, te = v.iloc[idx[:114]], v.iloc[idx[114:]]
Y = lambda t: np.stack([ep_act[e][345, :7] for e in t.ep])
C, *_ = np.linalg.lstsq(feats(tr), Y(tr), rcond=None)
inr = n[(n.gy.between(v.gy.min(), v.gy.max())) & (n.gx.between(v.gx.min(), v.gx.max()))]
for name, t in (("v2 held out", te), ("new, inside v2 range", inr), ("new, outside v2 range", n.drop(inr.index))):
    r = np.abs(Y(t) - feats(t) @ C); print(f"  {name}: n={len(t)}  mean abs residual per joint (rad) {np.round(r.mean(axis=0), 4)}  max {r.max():.4f}")
