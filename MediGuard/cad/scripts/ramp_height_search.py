import sys; ARGS = sys.argv[1:]; sys.argv=["build.py","out"]
exec(open("build.py").read())
import time
cont0 = to_mf(container_tm)
CAMENV = cyl_z(28.0, CAM_BASE_Z, CAM_BASE_Z + 72.0, CAM_X, CAM_Y, 64)
LIP, T = 10.0, 4.0
def make_ramp(Yf, Zf, s_deg):
    t_ = np.tan(np.radians(s_deg))
    zs = lambda y: Zf - (y - Yf) * t_
    slab = yz_extrude([(Yf, Zf), (WALL_IN, zs(WALL_IN)), (WALL_IN, zs(WALL_IN) - T), (Yf, Zf - T)], -RW, RW)
    zb_w = Zf - T - (WALL_OUT - Yf)
    side = [(Yf, Zf + LIP), (WALL_IN, zs(WALL_IN) + LIP), (WALL_IN, 1.0)]
    if zb_w >= 1.0: side += [(WALL_OUT, 1.0), (WALL_OUT, zb_w)]
    else: side += [(Yf + (Zf - T - 1.0), 1.0)]
    side += [(Yf, Zf - T)]
    sides = yz_extrude(side, -RW - 2, -RW + 1) + yz_extrude(side, RW - 1, RW + 2)
    cut = yz_extrude([(WALL_OUT - 1, zs(WALL_OUT - 1)), (WALL_IN + 0.5, zs(WALL_IN + 0.5)), (WALL_IN + 0.5, 200), (WALL_OUT - 1, 200)], -RW + 1, RW - 1)
    return slab + sides, cut, zs(WALL_IN)
# moving bodies per pose
poses = []
for th in np.arange(THETA_GRAB, 85.01, 1.5):
    am, tip = arm_pose(th)
    g = gripper_at(th, 0.0)
    poses.append((th, am, g["jawA"] + g["jawB"] + g["frame"] + g["servo"] + g["ball"] + g["capR"] + g["capL"] + g["tube"]))
def ball_at(th):
    g = gripper_at(th, 0.0); bb = g["ball"].bounding_box()
    return (bb[1] + bb[4]) / 2, (bb[2] + bb[5]) / 2
def check(ramp, th_rel, clr):
    gmin = 1e9
    for th, am, mv in poses:
        gmin = min(gmin, ramp.min_gap(mv, clr + 1), ramp.min_gap(am, clr + 1) + (clr - 4.0))
        if gmin < clr: return gmin
    for al in (20, 30):
        g = gripper_at(th_rel, al, with_ball=False)
        gmin = min(gmin, ramp.min_gap(g["jawA"] + g["jawB"], clr + 1))
    return gmin
CLR = float(ARGS[0]) if len(ARGS) > 0 else 8.0
S = float(ARGS[1]) if len(ARGS) > 1 else 12.0
for th_rel in np.arange(47, 50.1, 0.5):
    cy, cz = ball_at(th_rel)
    Yf = cy - 8.0
    lo, hi = cz - 80, cz - 20
    if not check(make_ramp(Yf, lo, S)[0], th_rel, CLR) >= CLR: print(th_rel, "infeasible even low"); continue
    for _ in range(12):
        mid = (lo + hi) / 2
        if check(make_ramp(Yf, mid, S)[0], th_rel, CLR) >= CLR: lo = mid
        else: hi = mid
    ramp, cut, zr = make_ramp(Yf, lo, S)
    cam = ramp.min_gap(CAMENV, 20)
    print(f"release {th_rel:4.0f}: ball c ({cy:6.1f},{cz:6.1f})  front Y {Yf:6.1f} Zf {lo:5.1f} (ball drops {cz-20-lo:4.1f})  rear Z {zr:5.1f}  cam gap {cam:5.1f}", flush=True)
