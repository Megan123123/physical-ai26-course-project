#!/usr/bin/env python3
"""G04: write scripts/rollout_video.py, a copy of scripts/rollout.py that also saves each episode as an MP4.

Only used to film episodes for the presentation. The reported success rates come from the unmodified
scripts/rollout.py. The copy saves the two camera images the policy receives, side by side, at 30 fps.
G04_START_EPISODE=7 starts at round 8 (episodes count from 0), which is how the failed act_v2 round was filmed.
"""
from pathlib import Path

src = Path("scripts/rollout.py")
text = src.read_text()


def replace_once(old: str, new: str) -> None:
    global text
    assert text.count(old) == 1, (text.count(old), old)
    text = text.replace(old, new)


replace_once(
    "def preprocess_obs_dict(obs_dict: dict, language_instruction: str):\n",
    '''class EpisodeFilm:
    """Pipe front and wrist images of env 0 to ffmpeg, every second step (60 Hz -> 30 fps)."""

    def __init__(self, folder):
        self.folder, self.proc, self.step = folder, None, 0
        os.makedirs(folder, exist_ok=True)

    def add(self, obs):
        self.step += 1
        if self.step % 2 == 0:
            return
        frame = torch.cat([obs["front"][0], obs["wrist"][0]], dim=1)[..., :3].to(torch.uint8).cpu().numpy()
        if self.proc is None:
            import subprocess

            h, w = frame.shape[:2]
            self.tmp = os.path.join(self.folder, "current.mp4")
            self.proc = subprocess.Popen(
                ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                 "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", self.tmp],
                stdin=subprocess.PIPE,
            )
        self.proc.stdin.write(frame.tobytes())

    def finish(self, episode, status):
        if self.proc is not None:
            self.proc.stdin.close()
            self.proc.wait()
            os.replace(self.tmp, os.path.join(self.folder, f"ep{episode:03d}_{status}.mp4"))
        self.proc, self.step = None, 0


def preprocess_obs_dict(obs_dict: dict, language_instruction: str):
''',
)
replace_once("    num_envs = env.num_envs\n    success_count,", "    num_envs = env.num_envs\n    film = EpisodeFilm(os.environ[\"G04_VIDEO_DIR\"])\n    success_count,")
replace_once(
    "                actions = policy.get_action(policy_obs_dict).to(env.device)\n",
    "                film.add(policy_obs_dict)\n                actions = policy.get_action(policy_obs_dict).to(env.device)\n",
)
replace_once(
    "            rollout_log.write_episode(episodes_done + e, status, round_factors[e], instruction)\n",
    "            rollout_log.write_episode(episodes_done + e, status, round_factors[e], instruction)\n            film.finish(episodes_done + e, status)\n",
)
START = 'int(os.environ.get("G04_START_EPISODE", "0"))'
replace_once("obs_dict, _ = reset_rollout_round(env, 0)", f"obs_dict, _ = reset_rollout_round(env, {START})")
replace_once("success_count, episodes_done = 0, 0", f"success_count, episodes_done = 0, {START}")
Path("scripts/rollout_video.py").write_text(text)
print("wrote scripts/rollout_video.py")
