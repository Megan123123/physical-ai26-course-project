#!/usr/bin/env bash
# G04: test act_v2 without retraining. Runs one evaluation after the other in the simulator environment (source scripts/sim_env.sh).
# 1. Does it still work in the whole area of the training data (6 cm) and outside it (10 cm)?
# 2. Does it work better when it looks at the cameras more often (25 actions per inference instead of 100)?
# Seed 7 is new, so the choice of the setting does not use the 50 rounds of the public test (seed 42).
set -uo pipefail
cd "$(dirname "$0")/.."
CK=${1:-checkpoints/act_v2}; N=${2:-50}
mkdir -p outputs/logs
run() {  # run <name> <eval file> <seed> <actions per inference>
    python scripts/rollout.py --task="$2" --policy_type=lerobot-act --policy_checkpoint_path="$CK" \
        --policy_action_horizon="$4" --num_envs=1 --device=cuda --enable_cameras --headless \
        --eval_rounds="$N" --seed="$3" > "outputs/logs/stress_$1.log" 2>&1
    echo "$1: $(grep -E 'Final success rate' "outputs/logs/stress_$1.log") $(date '+%F %T')"
}
run 6cm_h100 my_eval/toy_blocks_6cm_eval.py 7 100
run 6cm_h25 my_eval/toy_blocks_6cm_eval.py 7 25
run 10cm_h100 my_eval/toy_blocks_10cm_eval.py 7 100
run 10cm_h25 my_eval/toy_blocks_10cm_eval.py 7 25
run public_h25 eval/toy_blocks_collection_eval.py 42 25
echo "STRESS DONE"
