#!/usr/bin/env bash
# G04: official evaluation of both checkpoints (50 rounds, seed 42, unmodified scripts/rollout.py), then compare, then film a few rounds.
cd "$HOME/physical-ai26-course-project"
R1=33bbf31a90ef118404e576103b84bd43a627637c; R2=7febf99f9846d6f9b7c03b77460dfb1eefb7c5a7
bash "$HOME/g04/rollout_run.sh" v1 $R1 50 > outputs/logs/rollout_act_v1.log 2>&1 &
P1=$!
sleep 240
bash "$HOME/g04/rollout_run.sh" v2 $R2 50 > outputs/logs/rollout_act_v2.log 2>&1 &
P2=$!
wait $P1; echo "v1 exit $?"; wait $P2; echo "v2 exit $?"
for V in v1 v2; do
  mkdir -p stores/toyblocks_$V && cp records/$V/dataset.ttl stores/toyblocks_$V/
  L=$(grep -oE 'outputs/rollout/[0-9-]+\.jsonl' outputs/logs/rollout_act_$V.log | head -1)
  cp "$L" outputs/rollout_act_$V.jsonl
  "$HOME/g04/tools/bin/python" scripts/store.py compare --store stores/toyblocks_$V --spec my_specs/object_pose.ttl my_specs/image_augmentation.ttl \
    --rollout-log "$L" --format text --json outputs/compare_act_$V.json > outputs/logs/compare_act_$V.log 2>&1; echo "compare $V exit $?"
done
echo "EVAL DONE $(date '+%F %T')"
for V in v1 v2; do
  R=R${V#v}
  G04_VIDEO_DIR="$PWD/outputs/videos/act_$V" bash "$HOME/g04/rollout_video_run.sh" $V ${!R} 6 > outputs/logs/video_act_$V.log 2>&1 &
  sleep 5
done
wait
echo "ALL DONE $(date '+%F %T')"
