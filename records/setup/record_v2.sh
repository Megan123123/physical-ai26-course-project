#!/usr/bin/env bash
# G04: record with the widened ranges from the worktree ~/g04/v2repo. usage: record_v2.sh <name> <attempts> (SEED=n)
set -euo pipefail
export SIM_VENV="$HOME/physical-ai26-course-project/.venv-sim" PYTHONPATH="$HOME/g04/v2repo/packages/simulator/src" PYTHONUNBUFFERED=1
export REPO_DIR="$HOME/g04/v2repo"
exec bash "$HOME/g04/g04_host.sh" record "$@"
