#!/usr/bin/env bash
# G04: install the simulator environment on the host (make install-sim). The NVIDIA Isaac Sim EULA was accepted on 2026-12-18.
set -euo pipefail
export PATH="$HOME/.local/bin:$HOME/g04/ffmpeg/bin:$PATH"
cd "$HOME/physical-ai26-course-project"
bash ~/g04/install_sim_noflash.sh
echo "SIM DONE"
