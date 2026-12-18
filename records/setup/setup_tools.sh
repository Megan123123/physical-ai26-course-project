#!/usr/bin/env bash
# G04: small environment for scripts/store.py and hf upload on this recording VM (no PyTorch, no training here).
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH"
cd "$HOME/physical-ai26-course-project"
uv venv --python 3.11 "$HOME/g04/tools"
uv pip install --python "$HOME/g04/tools/bin/python" -e packages/data_verification pandas "huggingface_hub[hf_xet]"
echo "TOOLS DONE"
