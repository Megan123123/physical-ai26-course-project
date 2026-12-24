#!/usr/bin/env bash
# G04: act_v3 tests, one after the other (alone on the machine, like the act_v2 tests).
set -uo pipefail
cd "$HOME/physical-ai26-course-project"
export PATH="$HOME/.local/bin:$HOME/g04/ffmpeg/bin:$PATH" PYTHONUNBUFFERED=1
source scripts/sim_env.sh
mkdir -p outputs/logs
run() {  # run <name> <eval file> <seed>
    date -u "+START $1 %F %T"
    python scripts/rollout.py --task="$2" --policy_type=lerobot-act --policy_checkpoint_path=checkpoints/act_v3 \
        --policy_action_horizon=100 --num_envs=1 --device=cuda --enable_cameras --headless \
        --eval_rounds=50 --seed="$3" > "outputs/logs/stress_act_v3_$1.log" 2>&1
    echo "$1: $(grep -E 'Final success rate' "outputs/logs/stress_act_v3_$1.log") $(date -u '+%F %T')"
}
for t in "$@"; do
  case "$t" in
    public) run public_h100 eval/toy_blocks_collection_eval.py 42 ;;
    6cm) run 6cm_h100 my_eval/toy_blocks_6cm_eval.py 7 ;;
    10cm) run 10cm_h100 my_eval/toy_blocks_10cm_eval.py 7 ;;
  esac
done
echo "SEQ DONE $(date -u '+%F %T')"
