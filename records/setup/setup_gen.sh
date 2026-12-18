#!/usr/bin/env bash
# G04: clone the fork, install uv + ffmpeg in user space, install the general environment.
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH"
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
uv --version
[ -x "$HOME/g04/ffmpeg/bin/ffmpeg" ] || "$HOME/miniconda3/bin/conda" create -y -q -p "$HOME/g04/ffmpeg" --override-channels -c conda-forge "ffmpeg=7"
export PATH="$HOME/g04/ffmpeg/bin:$PATH"
ffmpeg -version | head -1
[ -d "$HOME/physical-ai26-course-project/.git" ] || git clone https://github.com/Megan123123/physical-ai26-course-project "$HOME/physical-ai26-course-project"
cd "$HOME/physical-ai26-course-project"
git remote get-url upstream >/dev/null 2>&1 || git remote add upstream https://github.com/HCIS-lab/physical-ai26-course-project
git log -1 --oneline
mkdir -p datasets outputs/logs
make install-gen
echo "GEN DONE"
