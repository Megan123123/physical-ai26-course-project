#!/usr/bin/env bash
set -uo pipefail
exec > "$HOME/g04/build_v3.log" 2>&1
cd "$HOME/g04/bk" && sha256sum -c SHA256SUMS_parts | awk '{print $2}' | sort | uniq -c
D="$HOME/physical-ai26-course-project/datasets/meeggggggg"
for t in toyblocks_v3_w*.tar; do tar -xf "$t" -C "$D"; done; ls "$D"
cd "$HOME/physical-ai26-course-project"
echo "MERGE $(date -u '+%T')"
bash "$HOME/g04/merge.sh" toyblocks_v3 toyblocks_v2 toyblocks_v3_w1c1 toyblocks_v3_w1c2 toyblocks_v3_w1c3 toyblocks_v3_w2c1 toyblocks_v3_w2c2 toyblocks_v3_w2c3 toyblocks_v3_w3c1 toyblocks_v3_w3c2 toyblocks_v3_w3c3 toyblocks_v3_w4c1 toyblocks_v3_w4c2 toyblocks_v3_w4c3 2>&1 | tail -15
echo "merge exit $? $(date -u '+%T')"
python3 -c "import json;d=json.load(open('$D/toyblocks_v3/meta/info.json'));print('episodes',d['total_episodes'],'frames',d['total_frames'],'tasks',d.get('total_tasks'))"
du -sh "$D/toyblocks_v3"
( cd "$D/toyblocks_v3" && sha256sum -c "$HOME/physical-ai26-course-project/records/v3/toyblocks_v3_SHA256SUMS" 2>&1 | awk '{print $NF}' | sort | uniq -c )
echo "VERIFY $(date -u '+%T')"
bash "$HOME/g04/g04_host.sh" verify toyblocks_v3 2>&1 | tail -25
echo "BUILD DONE $(date -u '+%T')"
