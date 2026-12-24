"""G04: one closed-loop round against the demonstration whose green block starts nearest. Usage: trace_series.py MODEL ROUND"""
import sys, numpy as np, pandas as pd
sys.argv = [sys.argv[0]] + sys.argv[1:]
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
m, rd = sys.argv[1], int(sys.argv[2])
t = np.load(R + f"trace/{m}/round{rd:02d}.npy"); q, act, gb = t[:, :9], t[:, 9:17], t[:, 17:20]
d = pd.read_parquet(D + "data/chunk-000/file-000.parquet", columns=["observation.state", "action", "object_position.green_block", "episode_index", "frame_index"])
f0 = d[d.frame_index == 0]; g0 = np.stack(f0["object_position.green_block"].values); j = int(f0.episode_index.values[np.hypot(g0[:, 0]-gb[0, 0], g0[:, 1]-gb[0, 1]).argmin()])
e = d[(d.episode_index == j) & (d.frame_index < 480)].sort_values("frame_index"); dq = np.stack(e["observation.state"].values); da = np.stack(e["action"].values); dg = np.stack(e["object_position.green_block"].values)
print(f"{m} round {rd}: green start ({gb[0,0]:.4f}, {gb[0,1]:.4f}); nearest demonstration episode {j}: ({dg[0,0]:.4f}, {dg[0,1]:.4f})")
print("start joints, rollout:", np.round(q[0], 3)); print("start joints, demo:   ", np.round(dq[0], 3))
print("frame | rollout: tool x,y,z measured (cm from green start; z abs) | commanded tool x,y,z | grip cmd, finger gap || demo: measured | commanded | grip, gap")
for f in list(range(0, 300, 25)) + list(range(300, 420, 15)):
    p, pc = tcp(q[f, :7]), tcp(act[f, :7]); dp, dpc = tcp(dq[f, :7]), tcp(da[f, :7])
    s = lambda v, o: f"{100*(v[0]-o[0]):6.1f} {100*(v[1]-o[1]):6.1f} {100*v[2]:5.1f}"
    print(f"{f:4d} | {s(p, gb[0])} | {s(pc, gb[0])} | {act[f,7]:+.0f} {100*(q[f,7]+q[f,8]):4.1f} || {s(dp, dg[0])} | {s(dpc, dg[0])} | {da[f,7]:+.0f} {100*(dq[f,7]+dq[f,8]):4.1f}")
