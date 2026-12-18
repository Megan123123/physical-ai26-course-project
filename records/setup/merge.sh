#!/usr/bin/env bash
set -euo pipefail
cd "$HOME/physical-ai26-course-project"; export PATH="$HOME/g04/ffmpeg/bin:$PATH" HF_HUB_OFFLINE=1
source scripts/sim_env.sh >/dev/null; python "$HOME/g04/merge.py" "$@"
