#!/usr/bin/env bash
set -uo pipefail
exec > "$HOME/g04/setup.log" 2>&1
echo "START $(date -u '+%F %T')"
export PATH="$HOME/.local/bin:$PATH"
cd "$HOME"
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
REPO="$HOME/physical-ai26-course-project"
[ -d "$REPO/.git" ] || git clone -q https://github.com/Megan123123/physical-ai26-course-project "$REPO"
cd "$REPO" && git log -1 --format='%H %s'
cp records/setup/* records/rollout/setup/* "$HOME/g04/"
mkdir -p outputs/logs checkpoints datasets/meeggggggg stores
bash "$HOME/g04/setup_tools.sh" >"$HOME/g04/tools.log" 2>&1; echo "tools exit $? $(date -u '+%T')"
( "$HOME/g04/tools/bin/hf" download meeggggggg/toyblocks_v2 --repo-type dataset --revision 9d03902942fc67d2bb0e33409b5d404b8f3812d8 --local-dir datasets/meeggggggg/toyblocks_v2 >"$HOME/g04/dl_v2.log" 2>&1; echo "v2 download exit $? $(date -u '+%T')"
  "$HOME/g04/tools/bin/hf" download sunnyrch/act_v2_200k --repo-type model --local-dir checkpoints/act_v2_200k >"$HOME/g04/dl_200k.log" 2>&1; echo "200k download exit $?"
  "$HOME/g04/tools/bin/hf" download sunnyrch/act_v2 --repo-type model --revision 7febf99f9846d6f9b7c03b77460dfb1eefb7c5a7 --local-dir checkpoints/act_v2 >"$HOME/g04/dl_v2m.log" 2>&1; echo "act_v2 download exit $?" ) &
git submodule update --init --recursive --depth 1; echo "submodule exit $?"
mkdir -p "$HOME/g04/leisaac" && cd "$HOME/g04/leisaac" && git init -q && git remote add origin https://github.com/LightwheelAI/leisaac.git
git fetch -q --depth 1 origin 24d3bcd3f1e4585740fc79921782c41617237812 && git checkout -q FETCH_HEAD; echo "leisaac $(git rev-parse HEAD)"
sed -i 's|^leisaac @ .*|leisaac @ file:///home/glows/g04/leisaac/source/leisaac|' "$HOME/g04/requirements-sim-noflash.txt"; grep '^leisaac' "$HOME/g04/requirements-sim-noflash.txt"
cd "$REPO"
"$HOME/miniconda3/bin/conda" create -y -q -p "$HOME/g04/ffmpeg" --override-channels -c conda-forge "ffmpeg=7" >/dev/null 2>&1; echo "ffmpeg exit $?"
echo "STEP2 $(date -u '+%F %T')"
uv venv .venv-sim --python 3.11 --seed >/dev/null 2>&1; echo "venv exit $?"
bash "$HOME/g04/install_fast.sh" >"$HOME/g04/install.log" 2>&1; echo "install exit $?"
wait
echo "ALL DONE $(date -u '+%F %T')"
