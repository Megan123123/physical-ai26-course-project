#!/usr/bin/env bash
# G04 Physical AI course project: helper for the GlowsAI L40S VM (host install, no Docker).
#
#   bash g04_host.sh record <name> <attempts>   record with the state machine (headless)
#   bash g04_host.sh check  <name>              episode count, columns, start positions, light
#   bash g04_host.sh verify <name>              ingest + verify with my_specs/
#   bash g04_host.sh upload <name>              upload datasets/<HF_USER>/<name> to Hugging Face
#
# HF_USER defaults to meeggggggg.
set -euo pipefail

REPO_DIR="${REPO_DIR:-$HOME/physical-ai26-course-project}"
TASK="HCIS-ToyBlocksCollection-SingleArm-v0"
export PATH="$HOME/.local/bin:$HOME/g04/ffmpeg/bin:$PATH"

export HF_USER="${HF_USER:-meeggggggg}"
need_hf_user() { :; }

export PYTHONUNBUFFERED=1
sim() {
    # Host simulator environment (.venv-sim), as `make launch-sim` opens it.
    bash -c 'source scripts/sim_env.sh && exec "$@"' _ "$@"
}

cmd_record() {
    need_hf_user
    local name="$1" attempts="$2"
    cd "$REPO_DIR"
    mkdir -p outputs/logs
    sim python scripts/datagen/generate.py \
        --task "$TASK" --num_demos "$attempts" --num_envs "${NUM_ENVS:-1}" \
        ${SEED:+--seed "$SEED"} \
        --device cuda --enable_cameras --headless \
        --record --use_lerobot_recorder \
        --lerobot_dataset_repo_id "${HF_USER}/${name}" 2>&1 | tee "outputs/logs/record_${name}.log"
    echo "RECORD DONE"
}

cmd_check() {
    need_hf_user
    cd "$REPO_DIR"
    "$HOME/g04/tools/bin/python" - "datasets/${HF_USER}/$1" <<'PY'
import glob, json, sys
import pandas as pd
root = sys.argv[1]
info = json.load(open(f"{root}/meta/info.json"))
print("episodes", info["total_episodes"], "| frames", info["total_frames"], "| fps", info["fps"])
df = pd.concat(pd.read_parquet(p) for p in sorted(glob.glob(f"{root}/data/**/*.parquet", recursive=True)))
first = df.sort_values(["episode_index", "frame_index"]).groupby("episode_index").first()
for col in sorted(c for c in df.columns if c.startswith(("object_position.", "lighting."))):
    v = pd.DataFrame(first[col].tolist())
    print(col, "| " + " | ".join(f"{v[i].min():.3f} to {v[i].max():.3f}" for i in range(min(2, v.shape[1]))))
PY
    find "datasets/${HF_USER}/$1" -name '*.mp4' | wc -l
    du -sh "datasets/${HF_USER}/$1"
}

cmd_verify() {
    need_hf_user
    cd "$REPO_DIR"
    if grep -hvE '^[[:space:]]*#' my_specs/object_pose.ttl my_specs/image_augmentation.ttl | grep -q '"TODO"'; then
        echo "Fill in every TODO in my_specs/ first." >&2; exit 1
    fi
    [ -d "stores/$1" ] || "$HOME/g04/tools/bin/python" scripts/store.py ingest --dataset "datasets/${HF_USER}/$1"
    "$HOME/g04/tools/bin/python" scripts/store.py verify --store "stores/$1" \
        --spec my_specs/object_pose.ttl my_specs/image_augmentation.ttl | tee "outputs/logs/verify_$1.log"
}

cmd_upload() {
    need_hf_user
    cd "$REPO_DIR"
    "$HOME/g04/tools/bin/hf" upload "${HF_USER}/$1" "datasets/${HF_USER}/$1" --repo-type dataset
}

action="${1:-}"; shift || true
case "$action" in
    record) [ $# -eq 2 ] || { echo "usage: record <name> <attempts>" >&2; exit 2; }; cmd_record "$@" ;;
    check|verify|upload) [ $# -eq 1 ] || { echo "usage: $action <name>" >&2; exit 2; }; "cmd_$action" "$@" ;;
    *) sed -n '2,10p' "$0"; exit 2 ;;
esac
