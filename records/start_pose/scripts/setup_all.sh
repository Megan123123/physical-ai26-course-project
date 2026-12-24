#!/usr/bin/env bash
set -uo pipefail
exec > "$HOME/g04/setup.log" 2>&1
echo "START $(date -u '+%F %T')"
export PATH="$HOME/.local/bin:$PATH"
cd "$HOME"
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
echo "uv done $(date -u '+%T')"
REPO="$HOME/physical-ai26-course-project"
[ -d "$REPO/.git" ] || git clone -q --depth 1 https://github.com/Megan123123/physical-ai26-course-project "$REPO"
cd "$REPO" && git log -1 --format='%H %s'; echo "clone done $(date -u '+%T')"
cp records/setup/* records/rollout/setup/* "$HOME/g04/"
sed 's|https://pypi.tuna.tsinghua.edu.cn/simple|https://pypi.org/simple|' "$HOME/g04/install_fast.sh" > "$HOME/g04/install_fast_pypi.sh"
mkdir -p outputs/logs checkpoints datasets stores
( bash "$HOME/g04/setup_tools.sh" >"$HOME/g04/tools.log" 2>&1; echo "tools exit $? $(date -u '+%T')"
  "$HOME/g04/tools/bin/hf" download sunnyrch/act_v2_200k --repo-type model --revision b2c6ba82bd83b143fcad00195f74ca04e138b0cb --local-dir checkpoints/act_v2_200k >"$HOME/g04/dl_200k.log" 2>&1; echo "act_v2_200k download exit $?" ) &
git submodule update --init --recursive --depth 1; echo "submodule exit $? $(date -u '+%T')"
mkdir -p "$HOME/g04/leisaac" && cd "$HOME/g04/leisaac" && git init -q && git remote add origin https://github.com/LightwheelAI/leisaac.git
git fetch -q --depth 1 origin 24d3bcd3f1e4585740fc79921782c41617237812 && git checkout -q FETCH_HEAD; echo "leisaac $(git rev-parse HEAD) $(date -u '+%T')"
sed -i 's|^leisaac @ .*|leisaac @ file:///home/glows/g04/leisaac/source/leisaac|' "$HOME/g04/requirements-sim-noflash.txt"; grep '^leisaac' "$HOME/g04/requirements-sim-noflash.txt"
cd "$REPO"
"$HOME/miniconda3/bin/conda" create -y -q -p "$HOME/g04/ffmpeg" --override-channels -c conda-forge "ffmpeg=7" >/dev/null 2>&1; echo "ffmpeg exit $? $(date -u '+%T')"
echo "STEP2 $(date -u '+%F %T')"
uv venv .venv-sim --python 3.11 --seed >/dev/null 2>&1; echo "venv exit $?"
bash "$HOME/g04/install_fast_pypi.sh" >"$HOME/g04/install.log" 2>&1; echo "install exit $? $(date -u '+%T')"
wait
echo "ALL DONE $(date -u '+%F %T')"
