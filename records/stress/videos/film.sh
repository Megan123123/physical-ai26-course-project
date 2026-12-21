#!/usr/bin/env bash
# G04: film two far-side green failures of the stress test 6cm_h100 (seed 7), rounds 4 and 28 (episodes 3 and 27).
cd "$HOME/physical-ai26-course-project"
export PATH="$HOME/.local/bin:$HOME/g04/ffmpeg/bin:$PATH" PYTHONUNBUFFERED=1
source scripts/sim_env.sh
python records/rollout/setup/make_video_rollout.py || exit 1
for S in 3 27; do
  date "+START ep$S %F %T"
  G04_START_EPISODE=$S G04_VIDEO_DIR="$PWD/outputs/videos/stress_6cm_h100" python scripts/rollout_video.py \
    --task=my_eval/toy_blocks_6cm_eval.py --policy_type=lerobot-act --policy_checkpoint_path=checkpoints/act_v2 \
    --num_envs=1 --device=cuda --enable_cameras --headless --eval_rounds=$((S+1)) --seed=7 > "outputs/logs/film_ep$S.log" 2>&1
  echo "ep$S exit $? $(grep -E 'round done' outputs/logs/film_ep$S.log | tail -1)"
done
date "+FILM DONE %F %T"
