"""Snap-cup gripper (replaces the SG90 jaw gripper) and the fixed ejector fin that pushes the ball out.

Pitch frame P: origin on the pitch axis, X lateral, at th2 = 0 the cup axis points +Y (forward), Z up.
P -> bucket frame: rotate th2 about X (+ lifts +Y towards +Z), then translate to PIVOT_B.

How it works
- The cup is a 40 mm ball socket whose top and bottom petals reach 21 deg past the equator, so the
  opening is 38 mm across: the ball snaps in when the cup is pressed down onto it (1 mm squeeze per petal).
- One SG90/MG90S pitches the cup. Range -62 deg (pressing down onto a ball on the ground) to +112 deg (174 deg).
- From +70 deg a fixed fin bolted to the bucket's front wall slides through a slot in the top of the cup
  and pushes the ball out along the cup axis (22 mm by +112 deg). The ball rolls off the fin into the bucket.
  No jaw servo, no gears.
"""
import numpy as np
from manifold3d import Manifold, CrossSection
from dsmall import box, cyl_x, union, cs_of, M3, BALL_R

C0 = np.array([70.0, -7.9])          # ball centre in P (Y, Z) at th2 = 0 (same spot as the jaw gripper's ball)
R_IN, R_OUT = BALL_R + 0.4, BALL_R + 2.8
LIP_DEG = 21.4                        # petal lips this far past the equator: opening = 2 * R_IN * cos(21.4) = 38 mm
LIP_Y = R_IN * np.sin(np.radians(LIP_DEG))
TH_MIN, TH_S, TH_E = -62.0, 70.0, 112.0   # pitch range; ejection runs from TH_S to TH_E
S_MAX = 22.0                          # ball pushed this far out along the axis by TH_E (free from 13.6 mm)
LUG_X = (40.0, 45.5)                  # yoke lugs |X| (cheek inner faces at 46)
FIN_HT = 2.0                          # fin half thickness (X)
SLOT_HT = 2.6                         # cup slot half width

def s_sched(th):
    t = np.clip((th - TH_S) / (TH_E - TH_S), 0.0, 1.0)
    return S_MAX * t * t              # slow start: the petals let go in the first half

def rot2(p, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    return np.array([c * p[0] - s * p[1], s * p[0] + c * p[1]])

def ball_centre(th, s):
    return rot2(C0 + [s, 0.0], th)

def disk(c, r, n=72):
    return CrossSection.circle(r, n).translate([float(c[0]), float(c[1])])

def sector(a0, a1, r0, r1, n=60):
    a = np.radians(np.linspace(a0, a1, n))
    return cs_of([(r1 * np.cos(t), r1 * np.sin(t)) for t in a] + [(r0 * np.cos(t), r0 * np.sin(t)) for t in a[::-1]])

def to_bucket(m, th2, pivot):
    """P -> bucket frame."""
    return m.rotate([th2, 0, 0]).translate([0, pivot[0], pivot[1]])

def x_extrude(cs, x0, x1):
    """CrossSection in (Y, Z) extruded along X."""
    return cs.extrude(x1 - x0).transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], float))

# ---------------------------------------------------------------- fin (2D, in P)
def protected_cup_2d():
    """Cup section at X = 0 that the fin must never enter: the shell below the axis (bottom petal) + margin."""
    ring = disk(C0, R_OUT + 1.0) - disk(C0, R_IN - 1.0)
    keep = cs_of([(C0[0] - 14, C0[1] - 40), (C0[0] + LIP_Y + 1.5, C0[1] - 40), (C0[0] + LIP_Y + 1.5, C0[1] - 2.5), (C0[0] - 14, C0[1] - 2.5)])
    return ring ^ keep

def build_fin_2d(pivot):
    ths = np.arange(TH_MIN, TH_E + 0.01, 1.0)
    foot_u, foot_v = (71.0, 79.5), (12.0, 36.0)                         # foot block behind the front wall (bucket frame)
    fy = [u - pivot[0] for u in foot_u]; fz = [v - pivot[1] for v in foot_v]
    env = sector(55.0, 135.0, 30.0, 82.0) + cs_of([(fy[0], fz[0]), (fy[1], fz[0]), (fy[1], -3.0), (-6.0, 30.0), (-30.0, 22.0)])
    cut = []
    P = protected_cup_2d()
    for th in ths:
        s = s_sched(th)
        cut.append(disk(ball_centre(th, s), BALL_R + (0.6 if s == 0 else 0.3)))
        cut.append(P.rotate(float(th)))
    fin = env - CrossSection.batch_boolean(cut, OpType_add())
    pieces = fin.decompose()
    stem_pt = ((fy[0] + fy[1]) / 2, fz[1] - 1.0)
    keep = [p for p in pieces if p.area() > 20 and contains(p, stem_pt)]
    fin = keep[0]
    # trim to what does the work (within 7 mm of the ball while it is being pushed) + a stem down to the foot,
    # so the fin blocks as little of the camera's view as possible
    work = CrossSection.batch_boolean([disk(ball_centre(th, s_sched(th)), BALL_R + 7.0) for th in np.arange(TH_S, TH_E + 0.01, 1.0)], OpType_add()) ^ fin
    base = cs_of([(fy[0], fz[0]), (fy[1], fz[0]), (fy[1], fz[1]), (fy[0], fz[1])])
    fin = (work + base).hull() ^ fin
    fin = [p for p in fin.decompose() if contains(p, stem_pt)][0]
    # nothing of the fin behind / above the last contact point: the freed ball must roll off the tip backwards,
    # not settle in a hollow on the fin. Cut along a line falling 40 deg backwards from the last contact.
    ax = rot2([1.0, 0.0], TH_E)
    K = ball_centre(TH_E, S_MAX) - BALL_R * ax
    d = np.array([-np.cos(np.radians(40)), -np.sin(np.radians(40))])
    fin = fin - cs_of([tuple(K + [0.5, 0]), tuple(K + 200 * d), (K[0] - 300, K[1] + 300), (K[0] + 0.5, K[1] + 300)])
    fin = [p for p in fin.decompose() if contains(p, stem_pt)][0]
    return fin, (fy, fz)

def OpType_add():
    from manifold3d import OpType
    return OpType.Add

def contains(cs, pt):
    return (cs ^ disk(pt, 0.2, 8)).area() > 1e-3

def follower(fin2d):
    """Real ball travel along the cup axis vs pitch: the smallest s that clears the fin (ball pushed only by contact)."""
    out, s = [], 0.0
    for th in np.arange(TH_MIN, TH_E + 0.01, 1.0):
        while (disk(ball_centre(th, s), BALL_R, 72) ^ fin2d).area() > 0.05 and s < 40:
            s += 0.1
        out.append((float(th), round(s, 2)))
    return out

# ---------------------------------------------------------------- cup (3D, in P)
def build_cup(fin2d):
    cy, cz = C0
    shell = Manifold.sphere(R_OUT, 96) - Manifold.sphere(R_IN, 96)               # local frame L (centre at origin, axis +Y)
    shell = shell ^ box(-30, 30, -30, LIP_Y, -30, 30)
    # side petals stop at the equator (rigid, carried by the side bars); top + bottom petals carry the lips
    bow = cs_of([(0, 0), (40, 40), (40, -40)]) + cs_of([(0, 0), (-40, -40), (-40, 40)])           # |X| > |Z| in the (X, Z) plane
    side = bow.extrude(40).transform(np.array([[1, 0, 0, 0], [0, 0, 1, -0.5], [0, 1, 0, 0]], float))
    shell = shell - side
    for a in (45, -45):                                                           # four diagonal slits -> flexing petals
        shell = shell - box(-0.8, 0.8, -12.0, 30, -30, 30).rotate([0, a, 0])
    cup = shell.translate([0, cy, cz])
    # yoke: side bars from the cup's equator to the lugs, arms to the pitch axis
    for sx in (1, -1):
        x0, x1 = sorted([sx * 15.0, sx * LUG_X[1]])
        cup = cup + box(x0, x1, cy - 14.0, cy - 1.0, cz - 5.0, cz + 5.0)
        lx0, lx1 = sorted([sx * LUG_X[0], sx * LUG_X[1]])
        arm = (CrossSection.circle(7.0, 48) + CrossSection.circle(5.0, 32).translate([cy - 7.5, cz])).hull()
        cup = cup + x_extrude(arm, lx0, lx1)
    cup = cup - Manifold.sphere(R_IN, 96).translate([0, cy, cz])
    # left lug: M3 pivot bolt; right lug: SG90 cross-horn recess on its outer face + horn screws + centre screw
    cup = cup - cyl_x(M3, LUG_X[0] - 1, LUG_X[1] + 1, 0, 0, 24)
    xo = -LUG_X[1]
    horn = (cyl_x(3.9, xo - 0.1, xo + 2.5, 0, 0) + box(xo - 0.1, xo + 2.5, -10.5, 10.5, -2.9, 2.9)
            + box(xo - 0.1, xo + 2.5, -2.9, 2.9, -10.5, 10.5))
    for dy, dz in [(8, 0), (-8, 0), (0, 8), (0, -8)]:
        horn = horn + cyl_x(0.75, xo - 0.1, xo + 5.0, dy, dz, 16)
    cup = cup - horn - cyl_x(1.25, xo - 1, -LUG_X[0] + 1, 0, 0, 24)
    # slot for the fin: everything the fin passes through, seen from the cup, over the whole pitch range
    sw = CrossSection.batch_boolean([fin2d.offset(0.6, join_type_round()).rotate(-float(th)) for th in np.arange(TH_MIN, TH_E + 0.01, 1.0)], OpType_add())
    cup = cup - x_extrude(sw, -SLOT_HT, SLOT_HT)
    return cup

def join_type_round():
    from manifold3d import JoinType
    return JoinType.Round

def build_fin_3d(fin2d, foot, pivot):
    """Fin in the bucket frame: 4 mm plate + foot block bolted through the front wall (2 x M3 along u)."""
    fy, fz = foot
    fin = x_extrude(fin2d, -FIN_HT, FIN_HT) + box(-11, 11, fy[0], fy[1], fz[0], fz[1])
    for hx in (-6.0, 6.0):
        fin = fin - Manifold.cylinder(20, M3, circular_segments=24).rotate([-90, 0, 0]).translate([hx, fy[0] - 1, (fz[0] + fz[1]) / 2 - 2])
    return fin.translate([0, pivot[0], pivot[1]])

def fin_bolt_holes(pivot, foot, u0, u1):
    fy, fz = foot
    return union([Manifold.cylinder(u1 - u0, M3, circular_segments=24).rotate([-90, 0, 0]).translate([hx, u0, pivot[1] + (fz[0] + fz[1]) / 2 - 2]) for hx in (-6.0, 6.0)])
