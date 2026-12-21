#!/usr/bin/env bash
# G04 version 3: record from the worktree ~/g04/v3<part>. usage: record_v3.sh <a|b> <name> <attempts> (SEED=n)
set -euo pipefail
part=$1; shift
export SIM_VENV="$HOME/physical-ai26-course-project/.venv-sim" PYTHONPATH="$HOME/g04/v3$part/packages/simulator/src" PYTHONUNBUFFERED=1
export REPO_DIR="$HOME/g04/v3$part" HF_USER=meeggggggg PATH="$HOME/.local/bin:$HOME/g04/ffmpeg/bin:$PATH"
exec bash "$HOME/g04/g04_host.sh" record "$@"
