"""G04 diagnosis: does the model take the target from the pictures or from the joint positions?
At frame 200 of recorded episodes (arm still about 5 cm from the green block, moving towards it) each model gets the recorded pictures of frame 200
together with the joint positions of frame 200 (baseline), of frame 190 (arm about 1 cm further back on its path) or of frame 210 (about 1 cm further on).
Output: where the predicted joint targets put the gripper tip at the end of the 100 actions (it then hovers above the block), relative to the baseline.
If the model located the block in the pictures, that point would not move. usage (repository root): state_swap.py OUT.csv NAME=CKPT ..."""
import sys, json, subprocess, numpy as np, pandas as pd, torch
from lerobot.async_inference.helpers import raw_observation_to_observation
from lerobot.policies.factory import get_policy_class, make_pre_post_processors
D = "/home/glows/g04/diag/v3/"; FF = "/home/glows/g04/ffmpeg/bin/ffmpeg"; OUT = sys.argv[1]; MODELS = dict(a.split("=", 1) for a in sys.argv[2:]); T0 = 200
info = json.load(open(D + "meta/info.json")); NAMES = info["features"]["observation.state"]["names"]
e = pd.read_parquet(D + "meta/episodes/chunk-000/file-000.parquet").set_index("episode_index")
d = pd.read_parquet(D + "data/chunk-000/file-000.parquet", columns=["action", "observation.state", "object_position.green_block", "episode_index", "frame_index"]); d = d[d.frame_index < 320]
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
eps = list(np.linspace(0, 260, 40).round().astype(int)); rows = []
for ep in eps:
    g = d[d.episode_index == ep].sort_values("frame_index"); st = np.stack(g["observation.state"].values); act = np.stack(g["action"].values)
    img = {"wrist": frame(ep, "wrist", T0), "front": frame(ep, "front", T0), "task": ""}
    true_end = tcp(act[T0 + 99, :7]); base = {}
    for shift in (0, -10, 10):
        raw = dict(img)
        for j, nm in enumerate(NAMES): raw[nm] = float(st[T0 + shift, j])
        moved = 100 * (tcp(st[T0 + shift, :7]) - tcp(st[T0, :7]))
        for m in MODELS:
            end = tcp(chunk(m, raw)[-1, :7])
            if shift == 0: base[m] = end
            rows.append(dict(ep=ep, model=m, shift=shift, arm_dx=moved[0], arm_dy=moved[1], end_dx=100 * (end[0] - base[m][0]), end_dy=100 * (end[1] - base[m][1]), base_err_x=100 * (base[m][0] - true_end[0]), base_err_y=100 * (base[m][1] - true_end[1])))
r = pd.DataFrame(rows); r.to_csv(OUT, index=False); pd.set_option("display.width", 200)
s = r[r["shift"] != 0].copy(); s["arm"] = np.hypot(s.arm_dx, s.arm_dy); s["follow"] = (s.end_dx * s.arm_dx + s.end_dy * s.arm_dy) / s.arm ** 2
print("40 episodes, frame 200. arm_*: how far the swapped joint positions put the gripper tip from its true place (cm); end_*: how far the predicted hover point moves (cm); follow = part of the arm's shift that the hover point follows (0 = target from the pictures, 1 = target from the joints)")
print(s.groupby(["model", "shift"], sort=False).agg(arm_dx=("arm_dx", "mean"), arm_dy=("arm_dy", "mean"), end_dx=("end_dx", "mean"), end_dy=("end_dy", "mean"), follow_mean=("follow", "mean"), follow_sd=("follow", "std")).round(2).to_string())
print(r[r["shift"] == 0].groupby("model", sort=False).agg(base_err_x=("base_err_x", "mean"), base_err_y=("base_err_y", "mean")).round(2).to_string())
