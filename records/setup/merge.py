"""G04: merge recorded parts into one LeRobot dataset. usage: merge.py <out_name> <part> [<part> ...]"""
import json, os, sys
from pathlib import Path
from lerobot.datasets.aggregate import aggregate_datasets
user = os.environ.get("HF_USER", "meeggggggg")
home = Path(os.environ.get("REPO_DIR", Path.home() / "physical-ai26-course-project")) / "datasets" / user
out, parts = sys.argv[1], sys.argv[2:]
assert not (home / out).exists(), f"{home/out} already exists"
aggregate_datasets(repo_ids=[f"{user}/{p}" for p in parts], roots=[home / p for p in parts], aggr_repo_id=f"{user}/{out}", aggr_root=home / out)
n = [json.load(open(home / p / "meta/info.json")) for p in parts]; m = json.load(open(home / out / "meta/info.json"))
assert m["total_episodes"] == sum(i["total_episodes"] for i in n) and m["total_frames"] == sum(i["total_frames"] for i in n)
assert set(m["features"]) == set(n[0]["features"])
print("MERGED", out, "episodes", m["total_episodes"], "frames", m["total_frames"], "tasks", m["total_tasks"])
