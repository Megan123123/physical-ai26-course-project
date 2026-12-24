#!/usr/bin/env bash
# G04 diagnostic (NOT the course's rollout): the arm is first sent to the start pose of our demonstrations (5 steps), then the policy takes over.
# usage: warm.sh <model> <name> <eval file> <seed> <rounds>
set -uo pipefail
cd "$HOME/physical-ai26-course-project"
export PATH="$HOME/.local/bin:$HOME/g04/ffmpeg/bin:$PATH" PYTHONUNBUFFERED=1
source scripts/sim_env.sh
mkdir -p "outputs/trace/warm_$1_$2" outputs/logs
date -u "+START warm $1 $2 %F %T"
G04_TRACE_DIR="outputs/trace/warm_$1_$2" G04_WARM="5:1.5" python scripts/rollout_g04diag.py --task="$3" --policy_type=lerobot-act \
    --policy_checkpoint_path="checkpoints/$1" --policy_action_horizon=100 --num_envs=1 --device=cuda --enable_cameras --headless \
    --eval_rounds="$5" --seed="$4" > "outputs/logs/warm_$1_$2.log" 2>&1
echo "warm $1 $2: $(grep -E 'Final success rate' "outputs/logs/warm_$1_$2.log") $(date -u '+%F %T')"
