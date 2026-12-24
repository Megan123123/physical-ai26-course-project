import sys, glob, re, numpy as np
sys.path.insert(0, "/home/glows/g04/diag")
R = "/home/glows/physical-ai26-course-project/outputs/"
A = [0, 0, 0, 0.0825, -0.0825, 0, 0.088]; DD = [0.333, 0, 0.316, 0, 0.384, 0, 0]; AL = [0, -np.pi/2, np.pi/2, np.pi/2, -np.pi/2, np.pi/2, np.pi/2]
def T(a, d_, al, th):
    ca, sa, ct, st = np.cos(al), np.sin(al), np.cos(th), np.sin(th)
    return np.array([[ct, -st, 0, a], [st*ca, ct*ca, -sa, -d_*sa], [st*sa, ct*sa, ca, d_*ca], [0, 0, 0, 1]])
BASE = np.eye(4); BASE[:3, :3] = [[0, -1, 0], [1, 0, 0], [0, 0, 1]]; BASE[:3, 3] = [3.3, 0.35, 0.28]
def tcp(q):
    M = BASE.copy()
    for i in range(7): M = M @ T(A[i], DD[i], AL[i], q[i])
    return (M @ T(0, 0.107 + 0.1034, 0, 0))[:3, 3]
name = sys.argv[1]; res = re.findall(r"round done: (\d)/1", open(R + f"logs/{name}.log").read())
print(name, "".join(res), f"{sum(map(int, res))}/{len(res)}")
print("round ok  dy    dx   close | tool minus green block (cm) at the close command: x, y | demonstrations: -0.15, -0.86 at frame 345")
for i, fn in enumerate(sorted(glob.glob(R + f"trace/{name}/round*.npy"))):
    t = np.load(fn); q, act, gb = t[:, :9], t[:, 9:17], t[:, 17:20]; cl = np.where(act[:, 7] < 0)[0]; c = int(cl[0]) if len(cl) else -1
    p = tcp(q[c, :7]) if c >= 0 else np.full(3, np.nan)
    print(f"{i+1:4d}  {res[i] if i < len(res) else '?'} {100*(gb[0,1]-0.82):5.1f} {100*(gb[0,0]-3.45):5.1f} {c:5d} | {100*(p[0]-gb[c,0]):6.2f} {100*(p[1]-gb[c,1]):6.2f}  z {100*p[2]:.1f}")
