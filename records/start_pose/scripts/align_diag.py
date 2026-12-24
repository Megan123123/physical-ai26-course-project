"""G04 diagnosis: are the video frames of toyblocks_v3 aligned with the recorded states?
For sampled episodes we read frames of the front camera the way training does (time = from_timestamp + frame/60) and
1. compare the position of the green block in the first frame with its recorded start position,
2. compare the frame at which the green block starts to rise in the picture with the frame at which it rises in the recorded data.
"""
import numpy as np, pandas as pd, subprocess, sys
D = "/home/glows/g04/diag/v3/"; FF = "/home/glows/g04/ffmpeg/bin/ffmpeg"; W, H = 320, 240
e = pd.read_parquet(D + "meta/episodes/chunk-000/file-000.parquet").set_index("episode_index")
d = pd.read_parquet(D + "data/chunk-000/file-000.parquet", columns=["object_position.green_block", "episode_index", "frame_index"])
def frames(ep, f0, n):
    p = "videos/observation.images.front/"
    path = D + f"videos/observation.images.front/chunk-{int(e.loc[ep, p+'chunk_index']):03d}/file-{int(e.loc[ep, p+'file_index']):03d}.mp4"
    t = float(e.loc[ep, p + "from_timestamp"]) + f0 / 60.0
    out = subprocess.run([FF, "-v", "error", "-ss", f"{t:.6f}", "-i", path, "-frames:v", str(n), "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(out, np.uint8).reshape(-1, H, W, 3)
def green(img):
    r, g, b = [img[..., i].astype(int) for i in range(3)]
    m = (g > 110) & (g > 1.6 * r) & (g > 1.6 * b)
    if m.sum() < 8: return np.nan, np.nan, int(m.sum())
    v, u = np.nonzero(m); return u.mean(), v.mean(), int(m.sum())
rng = np.random.default_rng(0)
eps = sorted(set(rng.choice(142, 24, replace=False)) | set(142 + rng.choice(60, 24, replace=False)) | set(202 + rng.choice(59, 24, replace=False)) | {0, 141, 142, 201, 202, 260})
rows = []
for ep in eps:
    g = np.stack(d.loc[d.episode_index == ep, "object_position.green_block"].values)
    f_lift = int(np.argmax(g[:, 2] > g[0, 2] + 0.01))
    u0, v0, n0 = green(frames(ep, 0, 1)[0])
    win = frames(ep, f_lift - 40, 80)
    vs = np.array([green(x)[1] for x in win])
    base = np.nanmedian(vs[:10]); mv = np.where(vs < base - 2.0)[0]
    f_img = (f_lift - 40 + int(mv[0])) if len(mv) else np.nan
    rows.append(dict(ep=ep, part="v2" if ep < 142 else ("A" if ep < 202 else "B"), gx=g[0, 0], gy=g[0, 1], u0=u0, v0=v0, n0=n0, f_lift=f_lift, f_img=f_img, lag=f_img - f_lift))
r = pd.DataFrame(rows); r.to_csv("/home/glows/g04/diag/align.csv", index=False)
ok = r.dropna(subset=["u0"]); ref = ok[ok.part == "v2"]
X = np.c_[ref.gx, ref.gy, np.ones(len(ref))]; cu, *_ = np.linalg.lstsq(X, ref.u0, rcond=None); cv, *_ = np.linalg.lstsq(X, ref.v0, rcond=None)
Xa = np.c_[ok.gx, ok.gy, np.ones(len(ok))]; ok = ok.assign(res=np.hypot(Xa @ cu - ok.u0, Xa @ cv - ok.v0))
pd.set_option("display.width", 200)
print("first frame: distance (pixels, 320 x 240 picture) between the green block in the picture and where its recorded start position says it should be")
print(ok.groupby("part").agg(n=("ep", "size"), median=("res", "median"), p90=("res", lambda s: s.quantile(0.9)), max=("res", "max")).round(2).to_string())
print("\nframe at which the green block starts to rise: picture minus recorded data (frames at 60 per second)")
print(r.groupby("part").agg(n=("ep", "size"), missing=("lag", lambda s: int(s.isna().sum())), median=("lag", "median"), min=("lag", "min"), max=("lag", "max")).to_string())
print(r[["ep", "part", "f_lift", "f_img", "lag"]].sort_values("lag").tail(6).to_string(index=False)); print(r[["ep", "part", "f_lift", "f_img", "lag"]].sort_values("lag").head(6).to_string(index=False))
