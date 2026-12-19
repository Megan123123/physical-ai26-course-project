#!/usr/bin/env bash
# G04: same pins as install_sim_noflash.sh, with the PyPI wheels served by a mirror and checked against pypi.org SHA-256 values.
set -euo pipefail
export PATH="$HOME/.local/bin:$HOME/g04/ffmpeg/bin:$PATH" UV_CONCURRENT_DOWNLOADS=24 UV_HTTP_TIMEOUT=120
cd "$HOME/physical-ai26-course-project"
uv pip install --python .venv-sim/bin/python --no-deps --only-binary :all: --require-hashes \
    --default-index https://pypi.tuna.tsinghua.edu.cn/simple -r "$HOME/g04/wheels-hashed.txt"
echo "WHEELS DONE"
bash "$HOME/g04/install_sim_noflash.sh"
echo "SETUP DONE"
