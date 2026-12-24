#!/usr/bin/env bash
# G04: offline predictions of the three models on recorded observations.
set -uo pipefail
cd "$HOME/physical-ai26-course-project"
export PATH="$HOME/.local/bin:$HOME/g04/ffmpeg/bin:$PATH" PYTHONUNBUFFERED=1
source scripts/sim_env.sh
date -u "+START %T"
python "$HOME/g04/diag/offline_diag.py" "$HOME/g04/diag/offline_pred.csv"
date -u "+END %T"
