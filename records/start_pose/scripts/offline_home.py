"""G04: what does a model predict at the reset pose? For episodes recorded with the first 5 steps kept (frame 0 = reset pose),
each model gets the recorded observation of frame T0 through the code path of scripts/rollout.py and its 100 predicted actions are
compared with the 100 recorded ones (forward kinematics -> gripper tip).
usage (from the repository root): offline_home.py DATASET_DIR OUT.csv NAME=CHECKPOINT_DIR [NAME=CHECKPOINT_DIR ...]"""
import sys, json, glob, subprocess, numpy as np, pandas as pd, torch
from lerobot.async_inference.helpers import raw_observation_to_observation
from lerobot.policies.factory import get_policy_class, make_pre_post_processors
D = sys.argv[1].rstrip("/") + "/"; OUT = sys.argv[2]; MODELS = dict(a.split("=", 1) for a in sys.argv[3:]); FF = "/home/glows/g04/ffmpeg/bin/ffmpeg"; T0 = [0, 5, 100, 200, 300]
info = json.load(open(D + "meta/info.json")); NAMES = info["features"]["observation.state"]["names"]
e = pd.concat(pd.read_parquet(p) for p in sorted(glob.glob(D + "meta/episodes/**/*.parquet", recursive=True))).set_index("episode_index")
d = pd.concat(pd.read_parquet(p, columns=["action", "observation.state", "object_position.green_block", "episode_index", "frame_index"]) for p in sorted(glob.glob(D + "data/**/*.parquet", recursive=True)))
d = d[d.frame_index < 420]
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
for m, path in MODELS.items():
    p = get_policy_class("act").from_pretrained(path, local_files_only=True).to("cuda").eval()
    pre, post = make_pre_post_processors(p.config, pretrained_path=path, preprocessor_overrides={"device_processor": {"device": "cuda"}, "rename_observations_processor": {"rename_map": {}}}, postprocessor_overrides={"device_processor": {"device": "cuda"}})
    pol[m] = (p, pre, post)
def chunk(m, raw):
    p, pre, post = pol[m]; p.reset()
    obs = pre(raw_observation_to_observation(dict(raw), FEATS, p.config.image_features)); acts = []
    with torch.inference_mode():
        for _ in range(100): acts.append(post(p.select_action(obs)).to("cpu").numpy().reshape(-1))
    return np.stack(acts)
eps = sorted(d.episode_index.unique()); 
if len(eps) > 24: eps = list(np.array(eps)[np.linspace(0, len(eps) - 1, 24).round().astype(int)])
rows = []
for ep in eps:
    g = d[d.episode_index == ep].sort_values("frame_index"); act = np.stack(g["action"].values); st = np.stack(g["observation.state"].values)
    for t0 in T0:
        raw = {"wrist": frame(ep, "wrist", t0), "front": frame(ep, "front", t0), "task": ""}
        for j, nm in enumerate(NAMES): raw[nm] = float(st[t0, j])
        true = act[t0:t0 + 100]; tt = np.stack([tcp(q) for q in true[:, :7]])
        for m in MODELS:
            pr = chunk(m, raw); pt = np.stack([tcp(q) for q in pr[:, :7]])
            rows.append(dict(ep=ep, t0=t0, model=m, joint_l1=float(np.abs(pr[:, :7] - true[:, :7]).mean()), end_xy=100 * float(np.hypot(pt[-1, 0] - tt[-1, 0], pt[-1, 1] - tt[-1, 1])), max_xy=100 * float(np.hypot(pt[:, 0] - tt[:, 0], pt[:, 1] - tt[:, 1]).max()), max_z=100 * float(np.abs(pt[:, 2] - tt[:, 2]).max())))
r = pd.DataFrame(rows); r.to_csv(OUT, index=False); pd.set_option("display.width", 200)
print("episodes:", len(eps), "| predicted minus recorded over the 100 actions after frame t0: gripper tip error at the last action (end_xy), largest on the way (max_xy, max_z), cm; mean joint error (rad)")
print(r.groupby(["t0", "model"], sort=False).agg(end_xy=("end_xy", "mean"), max_xy=("max_xy", "mean"), max_z=("max_z", "mean"), joint_l1=("joint_l1", "mean")).round(3).to_string())
