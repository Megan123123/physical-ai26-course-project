#!/usr/bin/env bash
# G04: control run. act_v2 on the public evaluation, first 12 rounds, alone on this machine.
# On 2026-12-19 act_v2 solved rounds 1 to 7 and 9 to 12 and failed round 8.
set -uo pipefail
cd "$HOME/physical-ai26-course-project"
export PATH="$HOME/.local/bin:$HOME/g04/ffmpeg/bin:$PATH" PYTHONUNBUFFERED=1
source scripts/sim_env.sh
date -u "+START control_act_v2_public %F %T"
python scripts/rollout.py --task=eval/toy_blocks_collection_eval.py --policy_type=lerobot-act --policy_checkpoint_path=checkpoints/act_v2 \
    --policy_action_horizon=100 --num_envs=1 --device=cuda --enable_cameras --headless \
    --eval_rounds=12 --seed=42 > outputs/logs/control_act_v2_public.log 2>&1
echo "control: $(grep -E 'Final success rate' outputs/logs/control_act_v2_public.log) $(date -u '+%F %T')"
echo "CONTROL DONE"
