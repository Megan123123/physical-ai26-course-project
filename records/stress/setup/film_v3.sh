#!/usr/bin/env bash
# G04: after the 6 cm test, film two failed rounds of act_v3 on the public evaluation (seed 42): rounds 1 and 4 (episodes 0 and 3).
while pgrep -f test_v3_seq.sh >/dev/null; do sleep 20; done
cd "$HOME/physical-ai26-course-project"
export PATH="$HOME/.local/bin:$HOME/g04/ffmpeg/bin:$PATH" PYTHONUNBUFFERED=1
source scripts/sim_env.sh
python records/rollout/setup/make_video_rollout.py || exit 1
for S in 0 3; do
  date -u "+START ep$S %F %T"
  G04_START_EPISODE=$S G04_VIDEO_DIR="$PWD/outputs/videos/act_v3_public" python scripts/rollout_video.py \
    --task=eval/toy_blocks_collection_eval.py --policy_type=lerobot-act --policy_checkpoint_path=checkpoints/act_v3 \
    --num_envs=1 --device=cuda --enable_cameras --headless --eval_rounds=$((S+1)) --seed=42 > "outputs/logs/film_v3_ep$S.log" 2>&1
  echo "ep$S exit $? $(grep -E 'round done' outputs/logs/film_v3_ep$S.log | tail -1)"
done
date -u "+FILM DONE %F %T"
