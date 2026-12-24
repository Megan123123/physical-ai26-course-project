"""G04 diagnosis: what do act_v2, act_v2_200k and act_v3 predict from the recorded observations of toyblocks_v3?
For sampled episodes and the frames at which a rollout with 100 actions per inference asks the model (0, 100, 200, 300),
each model gets the recorded state and the two recorded pictures through the same code path as scripts/rollout.py
(raw_observation_to_observation -> preprocessor -> select_action x 100 -> postprocessor).
Compared with the recorded actions: mean absolute joint error, and (forward kinematics) where the predicted joint targets
put the tool point relative to the recorded ones.
Usage: offline_diag.py OUT.csv  (run from the repository root)
"""
import sys, json, subprocess, numpy as np, pandas as pd, torch
from lerobot.async_inference.helpers import raw_observation_to_observation
from lerobot.policies.factory import get_policy_class, make_pre_post_processors
D = "/home/glows/g04/diag/v3/"; FF = "/home/glows/g04/ffmpeg/bin/ffmpeg"; CK = "checkpoints/"; OUT = sys.argv[1]
MODELS = ["act_v2", "act_v2_200k", "act_v3"]; T0 = [0, 100, 200, 300]
info = json.load(open(D + "meta/info.json")); NAMES = info["features"]["observation.state"]["names"]
e = pd.read_parquet(D + "meta/episodes/chunk-000/file-000.parquet").set_index("episode_index")
d = pd.read_parquet(D + "data/chunk-000/file-000.parquet", columns=["action", "observation.state", "object_position.green_block", "episode_index", "frame_index"])
d = d[d.frame_index < 400]
A = [0, 0, 0, 0.0825, -0.0825, 0, 0.088]; DD = [0.333, 0, 0.316, 0, 0.384, 0, 0]; AL = [0, -np.pi/2, np.pi/2, np.pi/2, -np.pi/2, np.pi/2, np.pi/2]
def T(a, d_, al, th):
    ca, sa, ct, st = np.cos(al), np.sin(al), np.cos(th), np.sin(th)
    return np.array([[ct, -st, 0, a], [st*ca, ct*ca, -sa, -d_*sa], [st*sa, ct*sa, ca, d_*ca], [0, 0, 0, 1]])
BASE = np.eye(4); BASE[:3, :3] = [[0, -1, 0], [1, 0, 0], [0, 0, 1]]; BASE[:3, 3] = [3.3, 0.35, 0.28]
def tcp(q):
    M = BASE.copy()
    for i in range(7): M = M @ T(A[i], DD[i], AL[i], q[i])
    return (M @ T(0, 0.107 + 0.1034, 0, 0))[:3, 3]
def frame(ep, cam, f):
    p = f"videos/observation.images.{cam}/"
    path = D + f"videos/observation.images.{cam}/chunk-{int(e.loc[ep, p+'chunk_index']):03d}/file-{int(e.loc[ep, p+'file_index']):03d}.mp4"
    t = max(float(e.loc[ep, p + "from_timestamp"]) + f / 60.0 - 0.004, 0)
    out = subprocess.run([FF, "-v", "error", "-ss", f"{t:.6f}", "-i", path, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(out, np.uint8).reshape(480, 640, 3).copy()
FEATS = {"observation.state": {"dtype": "float32", "shape": (9,), "names": NAMES}}
for cam in ("wrist", "front"): FEATS[f"observation.images.{cam}"] = {"dtype": "image", "shape": (480, 640, 3), "names": ["height", "width", "channels"]}
pol = {}
for m in MODELS:
    p = get_policy_class("act").from_pretrained(CK + m, local_files_only=True).to("cuda").eval()
    pre, post = make_pre_post_processors(p.config, pretrained_path=CK + m, preprocessor_overrides={"device_processor": {"device": "cuda"}, "rename_observations_processor": {"rename_map": {}}}, postprocessor_overrides={"device_processor": {"device": "cuda"}})
    pol[m] = (p, pre, post); print(m, "loaded, n_action_steps", p.config.n_action_steps, flush=True)
def chunk(m, raw):
    p, pre, post = pol[m]; p.reset()
    obs = pre(raw_observation_to_observation(dict(raw), FEATS, p.config.image_features)); acts = []
    with torch.inference_mode():
        for _ in range(100): acts.append(post(p.select_action(obs)).to("cpu").numpy().reshape(-1))
    return np.stack(acts)
gy0 = d[d.frame_index == 0].set_index("episode_index")["object_position.green_block"].map(lambda v: v[1])
rng = np.random.default_rng(3); eps = []
for lo, hi, n in ((0, 142, 48), (142, 202, 16), (202, 261, 16)):
    c = np.arange(lo, hi); c = c[np.argsort(gy0.loc[c].values)]; eps += list(c[np.linspace(0, len(c) - 1, n).round().astype(int)])
rows = []
for k, ep in enumerate(eps):
    g = d[d.episode_index == ep].sort_values("frame_index"); act = np.stack(g["action"].values); st = np.stack(g["observation.state"].values); gb = np.stack(g["object_position.green_block"].values)
    for t0 in T0:
        raw = {"wrist": frame(ep, "wrist", t0), "front": frame(ep, "front", t0), "task": ""}
        for j, nm in enumerate(NAMES): raw[nm] = float(st[t0, j])
        true = act[t0:t0 + 100]; tt = np.stack([tcp(q) for q in true[:, :7]])
        for m in MODELS:
            pr = chunk(m, raw); pt = np.stack([tcp(q) for q in pr[:, :7]]); cl = np.where(pr[:, 7] < 0)[0]
            r = dict(ep=ep, part="v2" if ep < 142 else ("A" if ep < 202 else "B"), dy_cm=100 * (gb[0, 1] - 0.82), dx_cm=100 * (gb[0, 0] - 3.45), t0=t0, model=m,
                     joint_l1=float(np.abs(pr[:, :7] - true[:, :7]).mean()), end_ex=100 * (pt[-1, 0] - tt[-1, 0]), end_ey=100 * (pt[-1, 1] - tt[-1, 1]), end_ez=100 * (pt[-1, 2] - tt[-1, 2]),
                     max_xy_err=100 * float(np.hypot(pt[:, 0] - tt[:, 0], pt[:, 1] - tt[:, 1]).max()), close_idx=int(cl[0]) if len(cl) else -1)
            if t0 == 300: r.update(g_ex=100 * (pt[45, 0] - tt[45, 0]), g_ey=100 * (pt[45, 1] - tt[45, 1]), g_ez=100 * (pt[45, 2] - tt[45, 2]))
            rows.append(r)
    if k % 8 == 0: print(k, "of", len(eps), flush=True); pd.DataFrame(rows).to_csv(OUT, index=False)
pd.DataFrame(rows).to_csv(OUT, index=False); print("DONE", len(rows))
