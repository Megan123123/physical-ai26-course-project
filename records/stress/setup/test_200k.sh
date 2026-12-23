#!/usr/bin/env bash
# G04: act_v2_200k on the +-6 cm test, same seed and settings as act_v2 (records/stress, 6cm_h100).
set -uo pipefail
cd "$HOME/physical-ai26-course-project"
export PATH="$HOME/.local/bin:$HOME/g04/ffmpeg/bin:$PATH" PYTHONUNBUFFERED=1
source scripts/sim_env.sh
mkdir -p outputs/logs
run() {  # run <name> <checkpoint> <eval file> <seed>
    date -u "+START $1 %F %T"
    python scripts/rollout.py --task="$3" --policy_type=lerobot-act --policy_checkpoint_path="$2" \
        --policy_action_horizon=100 --num_envs=1 --device=cuda --enable_cameras --headless \
        --eval_rounds=50 --seed="$4" > "outputs/logs/stress_$1.log" 2>&1
    echo "$1: $(grep -E 'Final success rate' "outputs/logs/stress_$1.log") $(date -u '+%F %T')"
}
run 200k_6cm_h100 checkpoints/act_v2_200k my_eval/toy_blocks_6cm_eval.py 7
echo "TEST1 DONE"
