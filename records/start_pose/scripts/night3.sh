#!/usr/bin/env bash
# G04, 2026-12-25. After the warm-start diagnostic of act_v3 (public evaluation, 20 rounds):
#   confirmed (at least 14 of 20; act_v3 alone solved 7 of these 20)  -> record part C with the first 5 steps kept, merge with toyblocks_v3,
#                                                                         then warm-start diagnostics on the 6 cm test
#   not confirmed                                                      -> act_v2_200k on the public evaluation and the 10 cm test (the earlier plan)
set -uo pipefail
cd "$HOME/physical-ai26-course-project"
export PATH="$HOME/.local/bin:$HOME/g04/ffmpeg/bin:$PATH" PYTHONUNBUFFERED=1
PY="$HOME/g04/dvenv/bin/python"
while pgrep -f "scripts/rollout" > /dev/null; do sleep 10; done
ok=$(grep -c "round done: 1/1" outputs/logs/warm_act_v3_public.log); n=$(grep -c "round done" outputs/logs/warm_act_v3_public.log)
echo "warm act_v3 public: $ok of $n  $(date -u '+%F %T')"
if [ "$n" -lt 20 ] || [ "$ok" -lt 14 ]; then
    echo "GATE: not confirmed -> act_v2_200k tests"
    ( source scripts/sim_env.sh
      for t in "public_h100 eval/toy_blocks_collection_eval.py 42" "10cm_h100 my_eval/toy_blocks_10cm_eval.py 7"; do set -- $t
        date -u "+START $1 %F %T"
        python scripts/rollout.py --task="$2" --policy_type=lerobot-act --policy_checkpoint_path=checkpoints/act_v2_200k --policy_action_horizon=100 \
            --num_envs=1 --device=cuda --enable_cameras --headless --eval_rounds=50 --seed="$3" > "outputs/logs/stress_act_v2_200k_$1.log" 2>&1
        echo "$1: $(grep -E 'Final success rate' "outputs/logs/stress_act_v2_200k_$1.log") $(date -u '+%F %T')"
      done )
    echo "NIGHT3 DONE (tests) $(date -u '+%F %T')"; exit 0
fi
echo "GATE: confirmed -> recording"
# test recording: 2 attempts, then check that the episodes start at the reset pose
for seed in 600 601; do
    rm -rf "$HOME/g04/v4c6/datasets/meeggggggg/toyblocks_v4_test"
    SEED=$seed bash "$HOME/g04/record_v4.sh" 6 toyblocks_v4_test 2 > "$HOME/g04/rec_toyblocks_v4_test.out" 2>&1
    echo "test recording seed $seed exit $? $(grep -aoE '[0-9]+/2 success' "$HOME/g04/rec_toyblocks_v4_test.out" | tail -1) $(date -u '+%T')"
    [ -f "$HOME/g04/v4c6/datasets/meeggggggg/toyblocks_v4_test/meta/info.json" ] && break
done
if ! $PY "$HOME/g04/diag/check_start.py" "$HOME/g04/v4c6/datasets/meeggggggg/toyblocks_v4_test"; then echo "START CHECK FAILED: no recording"; exit 1; fi
echo "start check passed $(date -u '+%T')"
for w in 1 2 3 4; do nohup bash "$HOME/g04/worker_v4.sh" $w > "$HOME/g04/worker_v4_$w.out" 2>&1 & done
wait
echo "RECORDING DONE $(date -u '+%F %T')"; cat "$HOME/g04/v4_progress.log"
# gather the parts and toyblocks_v3 in one folder, merge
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
# warm-start diagnostics on the 6 cm test (one at a time)
bash "$HOME/g04/warm.sh" act_v3 6cm my_eval/toy_blocks_6cm_eval.py 7 50
bash "$HOME/g04/warm.sh" act_v2 6cm my_eval/toy_blocks_6cm_eval.py 7 50
echo "NIGHT3 DONE $(date -u '+%F %T')"
