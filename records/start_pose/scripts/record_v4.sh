#!/usr/bin/env bash
# G04 version 4 (part C): record WITHOUT dropping the first 5 steps, from the worktree ~/g04/v4c<6|9>. usage: record_v4.sh <6|9> <name> <attempts> (SEED=n)
set -euo pipefail
part=$1; shift
export SIM_VENV="$HOME/physical-ai26-course-project/.venv-sim" PYTHONPATH="$HOME/g04/v4c$part/packages/simulator/src" PYTHONUNBUFFERED=1
export REPO_DIR="$HOME/g04/v4c$part" HF_USER=meeggggggg PATH="$HOME/.local/bin:$HOME/g04/ffmpeg/bin:$PATH" G04_SKIP_FRAMES=0
exec bash "$HOME/g04/g04_host.sh" record "$@"
