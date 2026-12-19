#!/usr/bin/env bash
# G04: the act_v1 run (pid 61474) was started by eval_all.sh. Wait for it, then run act_v2 alone, compare both, and film a few rounds.
# One run at a time: two simulators on one GPU competed for the CPU and were slower in total.
cd "$HOME/physical-ai26-course-project"
R1=33bbf31a90ef118404e576103b84bd43a627637c; R2=7febf99f9846d6f9b7c03b77460dfb1eefb7c5a7
tail --pid=61474 -f /dev/null; echo "v1 ended $(date '+%F %T')"
bash "$HOME/g04/rollout_run.sh" v2 $R2 50 > outputs/logs/rollout_act_v2.log 2>&1; echo "v2 exit $? $(date '+%F %T')"
for V in v1 v2; do
  mkdir -p stores/toyblocks_$V && cp records/$V/dataset.ttl stores/toyblocks_$V/
  L=$(grep -oE 'outputs/rollout/[0-9-]+\.jsonl' outputs/logs/rollout_act_$V.log | head -1)
  cp "$L" outputs/rollout_act_$V.jsonl
  "$HOME/g04/tools/bin/python" scripts/store.py compare --store stores/toyblocks_$V --spec my_specs/object_pose.ttl my_specs/image_augmentation.ttl \
    --rollout-log "$L" --format text > outputs/logs/compare_act_$V.log 2>&1; echo "compare $V exit $?"
done
echo "EVAL DONE $(date '+%F %T')"
G04_VIDEO_DIR="$PWD/outputs/videos/act_v1" bash "$HOME/g04/rollout_video_run.sh" v1 $R1 3 > outputs/logs/video_act_v1.log 2>&1
G04_VIDEO_DIR="$PWD/outputs/videos/act_v2" bash "$HOME/g04/rollout_video_run.sh" v2 $R2 5 > outputs/logs/video_act_v2.log 2>&1
echo "ALL DONE $(date '+%F %T')"
