#!/usr/bin/env bash
# usage: run_home.sh DATASET_DIR OUT.csv NAME=CKPT ...
cd "$HOME/physical-ai26-course-project"; export PATH="$HOME/.local/bin:$HOME/g04/ffmpeg/bin:$PATH" PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1
source scripts/sim_env.sh > /dev/null; python "$HOME/g04/diag/offline_home.py" "$@" 2>&1 | grep -v "Warning\|warn"
