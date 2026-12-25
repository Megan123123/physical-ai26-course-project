"""G04: pilot_c40k rollouts: outcome, step of the close command and gripper tip minus green block at that step."""
import sys, glob, re, numpy as np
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
for name in sys.argv[1:]:
    res = [int(x) for x in re.findall(r"round done: (\d)/1", open(R + f"logs/{name}.log").read())]
    off, cl, gap = [], [], []
    for fn in sorted(glob.glob(R + f"trace/{name}/round*.npy")):
        t = np.load(fn); c = np.where(t[:, 16] < 0)[0]
        if not len(c): continue
        c = int(c[0]); p = tcp(t[c, :7]); off.append(100 * (p[:2] - t[c, 17:19])); cl.append(c); gap.append(100 * (t[min(c + 40, len(t) - 1), 7] + t[min(c + 40, len(t) - 1), 8]))
    off = np.array(off)
    print(f"{name}: solved {sum(res)}/{len(res)} | close command at step {min(cl)} to {max(cl)} (median {int(np.median(cl))}) | tip minus green block at that step: x mean {off[:,0].mean():+.2f} (min {off[:,0].min():+.2f}, max {off[:,0].max():+.2f}), y mean {off[:,1].mean():+.2f} (min {off[:,1].min():+.2f}, max {off[:,1].max():+.2f}) cm | finger gap 40 steps later: {np.mean(np.array(gap) > 1.0)*100:.0f}% of rounds hold something (> 1 cm)")
