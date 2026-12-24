#!/usr/bin/env bash
# G04, 2026-12-25, after the recording of part C (first 5 steps kept):
#   1. merge the parts (toyblocks_v4c = part C alone; toyblocks_v4 = toyblocks_v3 + part C)
#   2. pilot: fine-tune act_v3 on part C for 40,000 steps (same settings as the earlier runs)
#   3. offline check at the reset pose, then the course's rollout (public evaluation, then the 6 cm test), one at a time
set -uo pipefail
cd "$HOME/physical-ai26-course-project"
export PATH="$HOME/.local/bin:$HOME/g04/ffmpeg/bin:$PATH" PYTHONUNBUFFERED=1
PY="$HOME/g04/dvenv/bin/python"
while pgrep -f "worker_v4.sh" > /dev/null; do sleep 20; done
echo "RECORDING DONE $(date -u '+%F %T')"; cat "$HOME/g04/v4_progress.log"
D="$HOME/physical-ai26-course-project/datasets/meeggggggg"; mkdir -p "$D"
ln -sfn "$HOME/g04/diag/v3" "$D/toyblocks_v3"
parts=""
for w in 1 2 3 4; do p=6; [ "$w" -ge 3 ] && p=9; for c in 1 2 3; do
    s="$HOME/g04/v4c$p/datasets/meeggggggg/toyblocks_v4_w${w}c${c}"
    if [ -f "$s/meta/info.json" ]; then ln -sfn "$s" "$D/toyblocks_v4_w${w}c${c}"; parts="$parts toyblocks_v4_w${w}c${c}"; fi
done; done
echo "parts:$parts"
bash "$HOME/g04/merge.sh" toyblocks_v4c $parts > "$HOME/g04/merge_v4c.log" 2>&1; tail -1 "$HOME/g04/merge_v4c.log"
bash "$HOME/g04/merge.sh" toyblocks_v4 toyblocks_v3 $parts > "$HOME/g04/merge_v4.log" 2>&1; tail -1 "$HOME/g04/merge_v4.log"
$PY "$HOME/g04/diag/check_start.py" "$D/toyblocks_v4c" | head -1
echo "MERGE DONE $(date -u '+%F %T')"
[ -f "$D/toyblocks_v4c/meta/info.json" ] || { echo "no merged part C: stop"; exit 1; }
# 2. pilot fine-tune
( export HF_HUB_OFFLINE=1; source scripts/sim_env.sh
  lerobot-train --policy.path=checkpoints/act_v3 --dataset.repo_id=meeggggggg/toyblocks_v4c --dataset.root=datasets/meeggggggg/toyblocks_v4c \
    --dataset.video_backend=pyav --steps=40000 --batch_size=8 --num_workers=4 --save_freq=10000 --log_freq=200 --seed=1000 \
    --output_dir=outputs/train/pilot_v3ft_c --job_name=pilot_v3ft_c --wandb.enable=false --policy.push_to_hub=false --policy.device=cuda \
    > "$HOME/g04/pilot_train.log" 2>&1; echo "pilot training exit $? $(date -u '+%F %T')" )
for s in 010000 020000 030000 040000; do [ -d "outputs/train/pilot_v3ft_c/checkpoints/$s/pretrained_model" ] && cp -r "outputs/train/pilot_v3ft_c/checkpoints/$s/pretrained_model" "checkpoints/pilot_c${s:1:2}k"; done
ls checkpoints
# 3. offline check at the reset pose (2 held-out episodes of the test recording)
bash "$HOME/g04/diag/run_home.sh" datasets/meeggggggg/toyblocks_v4_test "$HOME/g04/diag/home_pilot.csv" act_v3=checkpoints/act_v3 pilot_c10k=checkpoints/pilot_c10k pilot_c20k=checkpoints/pilot_c20k pilot_c30k=checkpoints/pilot_c30k pilot_c40k=checkpoints/pilot_c40k 2>&1 | tail -30
[ -d checkpoints/pilot_c40k ] || { echo "no pilot checkpoint: stop"; exit 1; }
# the course's rollout with the per-step log switched on (no warm start), one at a time
source scripts/sim_env.sh
run() {  # run <name> <eval file> <seed> <rounds>
    mkdir -p "outputs/trace/pilot_c40k_$1" outputs/logs; date -u "+START pilot_c40k $1 %F %T"
    G04_TRACE_DIR="outputs/trace/pilot_c40k_$1" python scripts/rollout_g04diag.py --task="$2" --policy_type=lerobot-act --policy_checkpoint_path=checkpoints/pilot_c40k \
        --policy_action_horizon=100 --num_envs=1 --device=cuda --enable_cameras --headless --eval_rounds="$4" --seed="$3" > "outputs/logs/pilot_c40k_$1.log" 2>&1
    echo "pilot_c40k $1: $(grep -E 'Final success rate' "outputs/logs/pilot_c40k_$1.log") $(date -u '+%F %T')"
}
run public_h100 eval/toy_blocks_collection_eval.py 42 50
run 6cm_h100 my_eval/toy_blocks_6cm_eval.py 7 50
run 10cm_h100 my_eval/toy_blocks_10cm_eval.py 7 50
echo "NIGHT4 DONE $(date -u '+%F %T')"
