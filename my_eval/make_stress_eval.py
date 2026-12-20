#!/usr/bin/env python3
"""G04: write harder copies of the public evaluation file, with wider block positions.

Our own extra test. The official file eval/toy_blocks_collection_eval.py stays unchanged, and the
success check, time limit, cameras and lighting of the copies are the same as in that file.

    python my_eval/make_stress_eval.py

writes my_eval/toy_blocks_6cm_eval.py (the whole area covered by toyblocks_v2)
and    my_eval/toy_blocks_10cm_eval.py (also positions outside the training data).
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
official = (ROOT / "eval" / "toy_blocks_collection_eval.py").read_text()
TASK = 'TASK_ID = "Public-ToyBlocksCollection-Eval-v0"'

for cm in (6, 10):
    text = official
    for axis in "xy":
        old = f'"{axis}": (-0.03, 0.03),'
        assert text.count(old) == 3, (axis, text.count(old))  # green, blue and red block
        text = text.replace(old, f'"{axis}": (-{cm / 100}, {cm / 100}),')
    assert text.count(TASK) == 1
    text = text.replace(TASK, f'TASK_ID = "G04-ToyBlocksCollection-{cm}cm-Eval-v0"')
    out = ROOT / "my_eval" / f"toy_blocks_{cm}cm_eval.py"
    out.write_text(f"# Made by my_eval/make_stress_eval.py from eval/toy_blocks_collection_eval.py: blocks start within +/-{cm} cm.\n" + text)
    print("wrote", out.relative_to(ROOT))
