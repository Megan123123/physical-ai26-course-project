#!/usr/bin/env bash
# G04: prepare a fresh GlowsAI VM for evaluation. Simulator on the host, plus a small environment for store.py.
# The NVIDIA Isaac Sim EULA was accepted on 2026-12-18.
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH"
mkdir -p "$HOME/g04" && cd "$HOME"
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
REPO="$HOME/physical-ai26-course-project"
[ -d "$REPO/.git" ] || git clone https://github.com/Megan123123/physical-ai26-course-project "$REPO"
cd "$REPO" && git log -1 --format='%H %s'
cp records/setup/* "$HOME/g04/"
[ -x "$HOME/g04/ffmpeg/bin/ffmpeg" ] || "$HOME/miniconda3/bin/conda" create -y -q -p "$HOME/g04/ffmpeg" --override-channels -c conda-forge "ffmpeg=7"
export PATH="$HOME/g04/ffmpeg/bin:$PATH"
mkdir -p outputs/logs checkpoints datasets stores
[ -x "$HOME/g04/tools/bin/hf" ] || bash "$HOME/g04/setup_tools.sh"
bash "$HOME/g04/install_sim_noflash.sh"
echo "SETUP DONE"
