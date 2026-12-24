#!/usr/bin/env bash
# G04, 2026-12-25: after the act_v3 trace: trace of act_v2, then calibration of the warm start (diagnostic).
set -uo pipefail
cd "$HOME/physical-ai26-course-project"
export PATH="$HOME/.local/bin:$HOME/g04/ffmpeg/bin:$PATH" PYTHONUNBUFFERED=1
source scripts/sim_env.sh
while pgrep -f "scripts/rollout" > /dev/null; do sleep 5; done
echo "trace act_v3: $(grep -E 'Final success rate' outputs/logs/trace_act_v3_public.log) $(date -u '+%F %T')"
mkdir -p outputs/trace/act_v2 outputs/trace/calib
date -u "+START trace act_v2 %F %T"
G04_TRACE_DIR=outputs/trace/act_v2 python scripts/rollout_g04diag.py --task=eval/toy_blocks_collection_eval.py --policy_type=lerobot-act \
    --policy_checkpoint_path=checkpoints/act_v2 --policy_action_horizon=100 --num_envs=1 --device=cuda --enable_cameras --headless \
    --eval_rounds=6 --seed=42 > outputs/logs/trace_act_v2_public.log 2>&1
echo "trace act_v2: $(grep -E 'Final success rate' outputs/logs/trace_act_v2_public.log) $(date -u '+%F %T')"
date -u "+START calib %F %T"
G04_TRACE_DIR=outputs/trace/calib G04_CALIB=1 G04_WARM="5:1.0,5:1.5,5:2.0,5:3.0,4:2.0,6:1.5,8:1.0,10:1.0,3:3.0,6:2.0" python scripts/rollout_g04diag.py --task=eval/toy_blocks_collection_eval.py --policy_type=lerobot-act \
    --policy_checkpoint_path=checkpoints/act_v3 --policy_action_horizon=100 --num_envs=1 --device=cuda --enable_cameras --headless \
    --eval_rounds=10 --seed=42 > outputs/logs/calib.log 2>&1
echo "NIGHT2 DONE $(date -u '+%F %T')"
