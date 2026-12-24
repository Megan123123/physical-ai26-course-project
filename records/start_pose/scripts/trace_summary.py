"""G04: closed-loop traces (scripts/rollout_trace.py). Where is the tool point relative to the green block during the reach,
compared with the demonstrations at the same frame?  Usage: trace_summary.py MODEL [MODEL...]"""
import sys, glob, re, numpy as np, pandas as pd
R = "/home/glows/physical-ai26-course-project/outputs/"; D = "/home/glows/g04/diag/v3/"
A = [0, 0, 0, 0.0825, -0.0825, 0, 0.088]; DD = [0.333, 0, 0.316, 0, 0.384, 0, 0]; AL = [0, -np.pi/2, np.pi/2, np.pi/2, -np.pi/2, np.pi/2, np.pi/2]
def T(a, d_, al, th):
    ca, sa, ct, st = np.cos(al), np.sin(al), np.cos(th), np.sin(th)
    return np.array([[ct, -st, 0, a], [st*ca, ct*ca, -sa, -d_*sa], [st*sa, ct*sa, ca, d_*ca], [0, 0, 0, 1]])
BASE = np.eye(4); BASE[:3, :3] = [[0, -1, 0], [1, 0, 0], [0, 0, 1]]; BASE[:3, 3] = [3.3, 0.35, 0.28]
def tcp(q):
    M = BASE.copy()
    for i in range(7): M = M @ T(A[i], DD[i], AL[i], q[i])
    return (M @ T(0, 0.107 + 0.1034, 0, 0))[:3, 3]
F = [0, 100, 200, 300, 345, 400]
d = pd.read_parquet(D + "data/chunk-000/file-000.parquet", columns=["observation.state", "action", "object_position.green_block", "episode_index", "frame_index"])
d = d[d.frame_index.isin(F)]
ref = []
for (ep, f), g in d.groupby(["episode_index", "frame_index"]):
    p = tcp(g["observation.state"].iloc[0][:7]); b = g["object_position.green_block"].iloc[0]; ref.append(dict(ep=ep, f=f, ex=100*(p[0]-b[0]), ey=100*(p[1]-b[1]), z=100*p[2], bz=100*b[2]))
ref = pd.DataFrame(ref); gy0 = ref[ref.f == 0].set_index("ep"); 
print("Demonstrations (261 episodes): tool point minus green block, cm (measured joint positions); z = tool height")
print(ref.groupby("f").agg(ex=("ex", "mean"), ex_sd=("ex", "std"), ey=("ey", "mean"), ey_sd=("ey", "std"), z=("z", "mean"), z_sd=("z", "std"), block_z=("bz", "mean")).round(2).to_string())
for m in sys.argv[1:]:
    log = open(R + f"logs/trace_{m}_public.log").read(); res = re.findall(r"round done: (\d)/1", log)
    print(f"\n{m}: closed loop, public evaluation seed 42")
    rows = []
    for i, fn in enumerate(sorted(glob.glob(R + f"trace/{m}/round*.npy"))):
        t = np.load(fn); q, act, gb = t[:, :9], t[:, 9:17], t[:, 17:20]
        cl = np.where(act[:, 7] < 0)[0]; r = dict(round=i + 1, ok=res[i] if i < len(res) else "?", steps=len(t), dy=round(100*(gb[0, 1]-0.82), 1), dx=round(100*(gb[0, 0]-3.45), 1), close=int(cl[0]) if len(cl) else -1)
        for f in (100, 200, 300, 345):
            if f < len(t): p = tcp(q[f, :7]); r[f"ey{f}"] = round(100*(p[1]-gb[f, 1]), 2); r[f"ex{f}"] = round(100*(p[0]-gb[f, 0]), 2)
        if len(t) > 345: r["z345"] = round(100*tcp(q[345, :7])[2], 2); r["blk_moved345"] = round(100*np.hypot(*(gb[345, :2]-gb[0, :2])), 2)
        if len(t) > 400: r["blk_z400"] = round(100*gb[400, 2], 1)
        rows.append(r)
    print(pd.DataFrame(rows).to_string(index=False))
