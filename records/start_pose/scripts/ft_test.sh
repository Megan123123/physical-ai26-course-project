#!/usr/bin/env bash
set -uo pipefail
cd "$HOME/physical-ai26-course-project"
export PATH="$HOME/.local/bin:$HOME/g04/ffmpeg/bin:$PATH" PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1
source scripts/sim_env.sh
rm -rf outputs/train/ft_test
lerobot-train --policy.path=checkpoints/act_v3 --dataset.repo_id=meeggggggg/toyblocks_v4_test --dataset.root=datasets/meeggggggg/toyblocks_v4_test \
  --dataset.video_backend=pyav --steps=40 --batch_size=8 --num_workers=2 --save_freq=40 --log_freq=10 --seed=1000 \
  --output_dir=outputs/train/ft_test --job_name=ft_test --wandb.enable=false --policy.push_to_hub=false --policy.device=cuda
echo "exit $?"
