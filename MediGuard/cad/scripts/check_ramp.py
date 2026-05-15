import sys; sys.argv=["build.py","out"]
exec(open("build.py").read())
CAMENV = cyl_z(28.0, CAM_BASE_Z, CAM_BASE_Z + 72.0, CAM_X, CAM_Y, 64)
cm = container_mod
tm = to_tm(cm); print("container watertight", tm.is_watertight, "pieces", len(tm.split(only_watertight=False)), "vol cm3 %.1f" % (tm.volume/1000))
print("ramp gap to camera envelope %.1f, to deck %.1f, to layer2 %.1f" % (cm.min_gap(CAMENV, 30), ramp.min_gap(deck_mod, 30), cm.min_gap(layer2, 30)))
print("ramp overlap with deck %.2f mm3" % (ramp ^ deck_mod).volume())
ga = gg = 1e9; wa = wg = None
for th in np.arange(THETA_GRAB, 85.01, 0.5):
    am, tip = arm_pose(th); g = gripper_at(th, 0.0)
    body = g["jawA"] + g["jawB"] + g["frame"] + g["servo"] + g["ball"] + g["capR"] + g["capL"] + g["tube"] + g["sleeveR"] + g["sleeveL"]
    d1 = cm.min_gap(body, 30); d2 = cm.min_gap(am, 30)
    if d1 < gg: gg, wg = d1, th
    if d2 < ga: ga, wa = d2, th
print("sweep: min gap container<->gripper+ball %.1f at %.1f deg; container<->arm %.1f at %.1f deg" % (gg, wg, ga, wa))
# release window
t_ = np.tan(np.radians(RAMP_DEG))
lo_ok = None
for th in np.arange(40, 85.01, 0.5):
    g = gripper_at(th, 0.0); bb = g["ball"].bounding_box(); cy = (bb[1] + bb[4]) / 2; cz = (bb[2] + bb[5]) / 2
    contact_y = cy - BALL_R * np.sin(np.radians(RAMP_DEG))   # contact point sits uphill of the centre
    on_ramp = contact_y >= RAMP_FRONT + 2 and cy <= WALL_IN
    into_box = cy > WALL_IN and bb[2] > z_rear + 2   # past the wall face, above the cut-down wall
    ok = on_ramp or into_box
    if ok and lo_ok is None: lo_ok = th
    if th in (45, 47, 48, 48.5, 49, 50, 55, 60, 65, 70, 85):
        g2 = gripper_at(th, 30.0, with_ball=False)
        jg = cm.min_gap(g2["jawA"] + g2["jawB"], 30)
        print(f"  arm {th:5.1f}: ball centre Y {cy:7.1f} Z {cz:6.1f}  -> {'ramp' if on_ramp else ('container' if into_box else 'MISS')}"
              f"{'  drop %.1f mm' % (bb[2] - zs_(cy)) if on_ramp else ''}  jaws-open-30 gap {jg:.1f}")
print("lowest release angle that lands the ball: %.1f deg" % lo_ok)
# open jaws during release at every angle from lo_ok up
mj = min(cm.min_gap(sum((gripper_at(th, al, False)[k] for k in ("jawA", "jawB")), Manifold()), 30) for th in np.arange(lo_ok, 85.01, 2) for al in (20, 30))
print("open jaws (20-30) from %.1f deg up: min gap %.1f" % (lo_ok, mj))
