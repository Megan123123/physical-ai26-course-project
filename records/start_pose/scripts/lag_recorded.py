"""G04: in a recording with the first steps kept the arm jumps between frame 0 and frame 1. At which frame does the picture jump?
Mean absolute difference between each of the first 10 pictures and the picture of frame 0, per camera. usage: lag_recorded.py DATASET_DIR"""
import sys, glob, subprocess, numpy as np, pandas as pd
D = sys.argv[1].rstrip("/") + "/"; FF = "/home/glows/g04/ffmpeg/bin/ffmpeg"
e = pd.concat(pd.read_parquet(p) for p in sorted(glob.glob(D + "meta/episodes/**/*.parquet", recursive=True))).set_index("episode_index")
d = pd.concat(pd.read_parquet(p, columns=["observation.state", "episode_index", "frame_index"]) for p in sorted(glob.glob(D + "data/**/*.parquet", recursive=True)))
for ep in sorted(d.episode_index.unique())[:2]:
    st = np.stack(d[(d.episode_index == ep) & (d.frame_index < 10)].sort_values("frame_index")["observation.state"].values)
    print(f"episode {ep}: joint 2 by frame:", np.round(st[:, 1], 3))
    for cam in ("wrist", "front"):
        p = f"videos/observation.images.{cam}/"; path = D + f"videos/observation.images.{cam}/chunk-{int(e.loc[ep, p+'chunk_index']):03d}/file-{int(e.loc[ep, p+'file_index']):03d}.mp4"
        t = float(e.loc[ep, p + "from_timestamp"])
        out = subprocess.run([FF, "-v", "error", "-ss", f"{max(t - 0.004, 0):.6f}", "-i", path, "-frames:v", "10", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        im = np.frombuffer(out, np.uint8).reshape(-1, 480, 640, 3).astype(np.int16)
        print(f"   {cam}: mean abs difference to the picture of frame 0, frames 0-9:", np.round(np.abs(im - im[0]).mean((1, 2, 3)), 1))
