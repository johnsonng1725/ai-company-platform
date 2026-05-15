import sys; sys.argv=["build.py","out"]
exec(open("build.py").read())
statics = dict(static)
def vol(a,b): return (a ^ b).volume()
for th in np.arange(44, 64, 1.0):
    am, tip = arm_pose(th)
    for al in (0, 30):
        g = gripper_at(th, al, with_ball=(al==0))
        body = g["jawA"]+g["jawB"]+g["frame"]+g["servo"]+(g["ball"] if "ball" in g else Manifold())
        gaps = {k: round(body.min_gap(v, 40),1) for k,v in statics.items()}
        if min(gaps.values())<12: print(f"theta {th:4.0f} alpha {al:2d} gaps {gaps}")
am, tip = arm_pose(THETA_GRAB); g = gripper_at(THETA_GRAB)
for k in ("capR","capL","tube","sleeveR","sleeveL"):
    print(k, "x arm vol", round(vol(g[k], am),2), " gap", round(g[k].min_gap(am, 5),2))
print("sleeve-hanger overlap", round(vol(g["sleeveR"], g["frame"]),2), "tube-hanger", round(vol(g["tube"], g["frame"]),2))
# ball approach: open jaws (30 deg) lowered onto ball: sweep ball upward 0..70 mm in gripper frame
A,B = jaw_pose(30)
sweep = Manifold.hull(ball_local + ball_local.translate([0,0,-70]))
print("open-jaw x ball sweep vol:", round(vol(A+B, sweep),2), " min gap", round((A+B).min_gap(sweep,20),2))
A,B = jaw_pose(20)
print("20deg open-jaw x ball sweep vol:", round(vol(A+B, sweep),2))
# lowest jaw point vs ground at grab pose for alphas
for al in (0,15,30):
    g = gripper_at(THETA_GRAB, al)
    print("alpha",al,"lowest jaw Z above ground:", round(min(g['jawA'].bounding_box()[2], g['jawB'].bounding_box()[2]) - GROUND,2))
