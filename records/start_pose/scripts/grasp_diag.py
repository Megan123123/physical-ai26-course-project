"""G04 diagnosis: where does the gripper close relative to the green block, in the old and in the new episodes of toyblocks_v3?
Episodes 0-141 = toyblocks_v2, 142-201 = part A (green on the far side), 202-260 = part B (wider).
Forward kinematics of the Franka Panda (modified DH parameters of the manufacturer), tool centre point 0.1034 m beyond the flange.
"""
import numpy as np, pandas as pd, json, sys
D = "/home/glows/g04/diag/v3/"
d = pd.read_parquet(D + "data/chunk-000/file-000.parquet", columns=["action", "observation.state", "object_position.green_block", "object_position.blue_block", "object_position.red_block", "episode_index", "frame_index"])
A = [0, 0, 0, 0.0825, -0.0825, 0, 0.088]; DD = [0.333, 0, 0.316, 0, 0.384, 0, 0]; AL = [0, -np.pi/2, np.pi/2, np.pi/2, -np.pi/2, np.pi/2, np.pi/2]
def T(a, d_, al, th):
    ca, sa, ct, st = np.cos(al), np.sin(al), np.cos(th), np.sin(th)
    return np.array([[ct, -st, 0, a], [st*ca, ct*ca, -sa, -d_*sa], [st*sa, ct*sa, ca, d_*ca], [0, 0, 0, 1]])
BASE = np.eye(4); BASE[:3, :3] = [[0, -1, 0], [1, 0, 0], [0, 0, 1]]; BASE[:3, 3] = [3.3, 0.35, 0.28]
def tcp(q):
    M = BASE.copy()
    for i in range(7): M = M @ T(A[i], DD[i], AL[i], q[i])
    M = M @ T(0, 0.107 + 0.1034, 0, 0)
    return M[:3, 3], M[:3, 2]
rows = []
for ep, g in d.groupby("episode_index", sort=True):
    act = np.stack(g["action"].values); st = np.stack(g["observation.state"].values)
    grip = act[:, 7]; gb = np.stack(g["object_position.green_block"].values)
    # first frame at which the gripper command switches from open to closed
    close = np.where((grip[1:] < 0.5) & (grip[:-1] >= 0.5))[0] + 1
    if len(close) == 0: rows.append(dict(ep=ep, n_close=0)); continue
    f = int(close[0])
    # which block is nearest to the tool centre point at that frame
    p, z = tcp(st[f, :7])
    dist = {c: float(np.linalg.norm(np.stack(g[f"object_position.{c}_block"].values)[f][:2] - p[:2])) for c in ("green", "blue", "red")}
    first = min(dist, key=dist.get)
    # fingers: frame at which the finger opening stops shrinking after the close command
    fw = st[f:f+90, 7] + st[f:f+90, 8]
    rows.append(dict(ep=ep, n_close=len(close), f_close=f, first=first, gx0=gb[0, 0], gy0=gb[0, 1], gz0=gb[0, 2],
                     gx=gb[f, 0], gy=gb[f, 1], tx=p[0], ty=p[1], tz=p[2], zx=z[0], zy=z[1], zz=z[2],
                     ex=p[0]-gb[f, 0], ey=p[1]-gb[f, 1], ez=p[2]-gb[f, 2], width_end=float(fw.min()),
                     lift=float(gb[min(f+150, len(gb)-1), 2] - gb[f, 2]), grip_vals=str(sorted(set(np.round(grip, 2)))[:4])))
r = pd.DataFrame(rows)
r["part"] = np.where(r.ep < 142, "v2", np.where(r.ep < 202, "A", "B"))
r.to_csv("/home/glows/g04/diag/grasp_points.csv", index=False)
pd.set_option("display.width", 200)
print(r.head(3).to_string()); print("gripper command values:", r.grip_vals.unique()[:3]); print("first block grasped:", r.groupby("part")["first"].value_counts().to_dict())
g = r[r["first"] == "green"]
print("\nTool point minus green block at the close command, in cm (x = sideways, y = away from the robot, z = up):")
for part, s in g.groupby("part"):
    print(f"  {part}: n={len(s)}  ex {100*s.ex.mean():+.2f} (sd {100*s.ex.std():.2f})  ey {100*s.ey.mean():+.2f} (sd {100*s.ey.std():.2f})  ez {100*s.ez.mean():+.2f} (sd {100*s.ez.std():.2f})  finger width after closing {100*s.width_end.mean():.2f}  frame {s.f_close.mean():.0f}  lifted {100*s.lift.mean():.1f}  approach z-axis ({s.zx.mean():+.2f},{s.zy.mean():+.2f},{s.zz.mean():+.2f})")
g = g.assign(dy=(g.gy0 - 0.82) * 100)
print("\nSame, by the start position of the green block in y (cm from the default):")
g["bin"] = pd.cut(g.dy, [-6.5, -3, -1, 1, 3.5, 6.5, 9.5])
print(g.groupby(["bin", "part"], observed=True).agg(n=("ep", "size"), ey_cm=("ey", lambda s: round(100*s.mean(), 2)), ex_cm=("ex", lambda s: round(100*s.mean(), 2)), ez_cm=("ez", lambda s: round(100*s.mean(), 2)), ty=("ty", lambda s: round(s.mean(), 4)), zy=("zy", lambda s: round(s.mean(), 3))).to_string())
