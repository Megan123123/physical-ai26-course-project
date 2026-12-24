#!/usr/bin/env bash
# G04, 2026-12-25: 1. closed-loop traces of act_v3 and act_v2 on the first public rounds; 2. act_v2_200k on the public evaluation and on the 10 cm test.
# One simulation at a time.
set -uo pipefail
cd "$HOME/physical-ai26-course-project"
export PATH="$HOME/.local/bin:$HOME/g04/ffmpeg/bin:$PATH" PYTHONUNBUFFERED=1
source scripts/sim_env.sh
mkdir -p outputs/logs
for m in act_v3 act_v2; do
    mkdir -p "outputs/trace/$m"; date -u "+START trace $m %F %T"
    G04_TRACE_DIR="outputs/trace/$m" python scripts/rollout_trace.py --task=eval/toy_blocks_collection_eval.py --policy_type=lerobot-act \
        --policy_checkpoint_path="checkpoints/$m" --policy_action_horizon=100 --num_envs=1 --device=cuda --enable_cameras --headless \
        --eval_rounds=6 --seed=42 > "outputs/logs/trace_${m}_public.log" 2>&1
    echo "trace $m: $(grep -E 'Final success rate' "outputs/logs/trace_${m}_public.log") $(date -u '+%F %T')"
done
echo "TRACE DONE $(date -u '+%F %T')"
run() {  # run <name> <eval file> <seed>
    date -u "+START $1 %F %T"
    python scripts/rollout.py --task="$2" --policy_type=lerobot-act --policy_checkpoint_path=checkpoints/act_v2_200k \
        --policy_action_horizon=100 --num_envs=1 --device=cuda --enable_cameras --headless \
        --eval_rounds=50 --seed="$3" > "outputs/logs/stress_act_v2_200k_$1.log" 2>&1
    echo "$1: $(grep -E 'Final success rate' "outputs/logs/stress_act_v2_200k_$1.log") $(date -u '+%F %T')"
}
run public_h100 eval/toy_blocks_collection_eval.py 42
run 10cm_h100 my_eval/toy_blocks_10cm_eval.py 7
echo "NIGHT DONE $(date -u '+%F %T')"
