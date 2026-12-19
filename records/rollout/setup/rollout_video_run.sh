#!/usr/bin/env bash
# G04: evaluate one checkpoint. usage: rollout_run.sh <v1|v2> <hf commit> <rounds>
set -euo pipefail
V=$1; REV=$2; N=$3
cd "$HOME/physical-ai26-course-project"
export PATH="$HOME/.local/bin:$HOME/g04/ffmpeg/bin:$PATH" PYTHONUNBUFFERED=1
CK=checkpoints/act_$V
[ -f "$CK/model.safetensors" ] || "$HOME/g04/tools/bin/hf" download "sunnyrch/act_$V" --repo-type model --revision "$REV" --local-dir "$CK"
source scripts/sim_env.sh
date '+START %F %T'
python scripts/rollout_video.py \
    --task=eval/toy_blocks_collection_eval.py \
    --policy_type=lerobot-act \
    --policy_checkpoint_path="$CK" \
    --device=cuda --enable_cameras --headless \
    --eval_rounds="$N" --seed=42
date '+END %F %T'
