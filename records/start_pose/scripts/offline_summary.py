import pandas as pd, numpy as np
r = pd.read_csv('/home/glows/g04/diag/offline_pred.csv'); pd.set_option('display.width', 220)
r["bin"] = pd.cut(r.dy_cm, [-9.5, -3, -1, 1, 3.5, 6.5, 9.5])
print("episodes:", r.groupby("part").ep.nunique().to_dict())
print("\nA. Tool point at the grasp frame 345 (inference at frame 300): predicted minus recorded, cm. y = away from the robot.")
g = r[r.t0 == 300]
print(g.groupby(["bin", "model"], observed=True).agg(n=("ep", "size"), ex=("g_ex", "mean"), ey=("g_ey", "mean"), ey_min=("g_ey", "min"), ez=("g_ez", "mean"), abs_xy=("g_ey", lambda s: np.nan), close=("close_idx", "mean")).drop(columns="abs_xy").round(2).unstack("model").to_string())
print("\nB. End of each 100-action block: predicted minus recorded tool point (cm), mean over episodes; and mean joint error (rad)")
for t0 in (0, 100, 200, 300):
    g = r[r.t0 == t0]
    print(f"-- inference at frame {t0}")
    print(g.groupby(["bin", "model"], observed=True).agg(ey=("end_ey", "mean"), ex=("end_ex", "mean"), ez=("end_ez", "mean"), max_xy=("max_xy_err", "mean"), l1=("joint_l1", "mean")).round(3).unstack("model").to_string())
print("\nC. all episodes, by model and frame: mean |end error| in xy (cm), mean joint error")
r["end_xy"] = np.hypot(r.end_ex, r.end_ey)
print(r.groupby(["t0", "model"]).agg(end_xy=("end_xy", "mean"), end_ey=("end_ey", "mean"), l1=("joint_l1", "mean")).round(3).unstack("model").to_string())
print("\nD. the same, v2 episodes only / new episodes only")
for nm, s in (("v2", r[r.part == "v2"]), ("new", r[r.part != "v2"])):
    print(nm); print(s.groupby(["t0", "model"]).agg(end_xy=("end_xy", "mean"), end_ey=("end_ey", "mean"), l1=("joint_l1", "mean")).round(3).unstack("model").to_string())
