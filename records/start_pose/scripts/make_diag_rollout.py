"""G04: write scripts/rollout_g04diag.py = scripts/rollout.py plus diagnostics that are off unless an environment variable turns them on.
G04_TRACE_DIR=dir   save per step: joint positions (9), action (8), positions of the three blocks (9); and the pictures at steps 0 and 5 of round 1
G04_WARM="K:s"      DIAGNOSTIC ONLY, not the course's rollout: for the first K steps of a round the policy is not asked; the arm is sent
                    towards the mean joint positions of frame 0 of our demonstrations (home + s x (frame 0 - home)), gripper open.
G04_CALIB=1         with G04_WARM="K1:s1,K2:s2,...": round i uses pair i and stops after 30 steps (to choose K and s)
"""
s = open("scripts/rollout.py").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
rep("def main():\n", '''import os  # G04 diagnostics
_G04_TRACE_DIR = os.environ.get("G04_TRACE_DIR")
_G04_WARM = [(int(p.split(":")[0]), float(p.split(":")[1])) for p in os.environ.get("G04_WARM", "").split(",") if p]
_G04_CALIB = os.environ.get("G04_CALIB") == "1"
_G04_HOME = [0.0, -0.785398, 0.0, -2.356194, 0.0, 1.570796, 0.785398]
_G04_FRAME0 = [-0.0191, -0.5492, -0.0487, -2.4610, -0.0239, 1.5553, 0.7532]  # mean measured joints at frame 0, toyblocks_v3 (261 episodes)


def main():
''')
rep("        policy.reset()\n        controller.reset()\n        done_mask = torch.zeros",
    "        policy.reset()\n        controller.reset()\n        _g04_trace, _g04_step = [], 0\n"
    "        _g04_K, _g04_s = _G04_WARM[(episodes_done % len(_G04_WARM)) if _G04_CALIB else 0] if _G04_WARM else (0, 0.0)\n"
    "        done_mask = torch.zeros")
rep("                actions = policy.get_action(policy_obs_dict).to(env.device)\n",
'''                if _g04_step < _g04_K:
                    actions = torch.tensor([[h + _g04_s * (f - h) for h, f in zip(_G04_HOME, _G04_FRAME0)] + [1.0]], dtype=torch.float32, device=env.device).repeat(num_envs, 1)
                else:
                    actions = policy.get_action(policy_obs_dict).to(env.device)
                if _G04_TRACE_DIR:
                    _g04_trace.append(np.concatenate([policy_obs_dict["joint_pos"][0].cpu().numpy().ravel(), actions[0].cpu().numpy().ravel()]
                        + [np.asarray(asset_pose(env.scene, n)["pos"]) for n in ("green_block", "blue_block", "red_block")]))
                    if episodes_done == 0 and _g04_step in (0, 5):
                        for _k in ("wrist", "front"):
                            np.save(os.path.join(_G04_TRACE_DIR, f"img_step{_g04_step}_{_k}.npy"), policy_obs_dict[_k][0].cpu().numpy().astype(np.uint8))
                _g04_step += 1
''')
rep("                if bool(done_mask.all()):\n                    break\n", "                if bool(done_mask.all()):\n                    break\n                if _G04_CALIB and _g04_step >= 30:\n                    break\n")
rep("        for e in range(batch):\n            status = \"succeeded\"",
    "        if _G04_TRACE_DIR and _g04_trace:\n            np.save(os.path.join(_G04_TRACE_DIR, f\"round{episodes_done + 1:02d}.npy\"), np.stack(_g04_trace))\n        for e in range(batch):\n            status = \"succeeded\"")
open("scripts/rollout_g04diag.py", "w").write(s); print("written")
