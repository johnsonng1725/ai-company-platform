import sys, time
sys.argv = ["build.py", "out_cam"]
exec(open("build.py").read())
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

# Cytron KIT-PT-SG90 + small camera board: conservative keep-out while panning +/-90
ENV_R, ENV_H, LENS_H = 28.0, 72.0, 55.0
CANDS = {
    "N1 (0,-100) base -27": (0.0, -100.0, -27.0),
    "N2 (0,-100) base -20": (0.0, -100.0, -20.0),
    "N3 (0,-104) base -27": (0.0, -104.0, -27.0),
}

statics_all = dict(static)
for i, b in enumerate(drive):
    if b.is_watertight and b.volume > 50: statics_all[f"drive{i}"] = to_mf(b)

print("== keep-out sweep (arm grab..85 deg, jaws closed with ball and 30 deg open)")
for name, (cx, cy, cz) in CANDS.items():
    env = cyl_z(ENV_R, cz + 0.5, cz + ENV_H, cx, cy, 48)
    worst = (1e9, None)
    for th in np.arange(THETA_GRAB, 86, 2.0):
        am, tip = arm_pose(th)
        for al in (0, 30):
            g = gripper_at(th, al, with_ball=(al == 0))
            mov = am
            for v in g.values(): mov = mov + v
            gap = env.min_gap(mov, 60)
            if gap < worst[0]: worst = (gap, th)
    sgap = {k: round(env.min_gap(v, 60),1) for k, v in statics_all.items() if k in ('deck','layer2','container','spacers')}
    print(f" {name:36s} min gap to arm/gripper {worst[0]:5.1f} mm (at {worst[1]:.0f} deg) | static gaps {sgap}")

