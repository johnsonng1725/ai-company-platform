"""Arm lift stand: a 628ZZ bearing in a low stand, and a holder that grabs an N20 gear motor
and turns in the bearing on a printed 8 mm shaft.

Frame (mm): X = across the stand, Y = bearing axis (front face of the stand at y = 0, the
holder sits in front at y < 0), Z = up, table at z = 0. The bearing axis is at (x = 0, z = AX_Z).
The holder is modelled in its own frame (axis at the origin, motor shaft pointing +Z) and placed
with holder_at(angle).
"""
import math, os
import numpy as np
from manifold3d import Manifold, CrossSection, OpType, FillRule
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))

SEG = int(os.environ.get("SEG", "96"))

# ------------------------------------------------------------------ bought parts
BRG_OD, BRG_ID, BRG_W = 24.0, 8.0, 8.0      # 628ZZ
BRG_IN_RACE = 12.0                          # inner ring outer diameter (shoulder and washer stay inside it)
BRG_OUT_RACE = 20.0                         # outer ring inner diameter (the lip stays outside it)
N20_W, N20_T = 12.0, 10.0                   # N20 can / gearbox: 12 wide, 10 across the flats
N20_L = 24.0                                # can + gearbox, without terminals and shaft (shortest gearbox)
N20_POCKET_L = 27.5                         # pocket length: takes N20s up to 27.5 mm (longer gearboxes, end cap)
N20_BOSS_D, N20_SHAFT_L = 4.0, 10.0
N20_HOLE_SP = 9.0                           # 2 x M1.6 in the gearbox face

# ------------------------------------------------------------------ stand
FIT_BRG = 0.20                              # bearing pocket diameter over OD (press fit when printed)
WALL_UNDER = 3.0                            # plastic under the bearing
AX_Z = BRG_OD / 2 + WALL_UNDER              # 15.0: as low as the bearing allows
LIP_T, LIP_D = 1.0, 21.0                    # front lip the bearing presses against (touches the outer ring only)
ST_D = LIP_T + BRG_W                        # 9: stand depth along the axis
ST_R = BRG_OD / 2 + 3.0                     # 15: wall round the bearing
FL_T, FL_HX, FL_Y1 = 4.0, 28.0, 30.0        # base flange, flush with the front face
FL_HOLES = [(sx * 22.0, y) for sx in (-1, 1) for y in (15.0, 25.0)]
M3_CL = 3.4
RIB_T = 2.5                                 # two back ribs, outside the bearing pocket (v1 stand only)
# topology-optimised stand (scripts/topo_run.py): front profile extruded ST_D, feet pads behind for the bolts
RING_T = 2.0                                # solid ring kept round the bearing
FOOT_X0, FOOT_T, FOOT_Y1 = 18.0, 4.0, 18.0  # feet: |x| > 18, 4 mm thick, 18 mm deep
FOOT_HOLES = [(sx * 23.0, y) for sx in (-1, 1) for y in (4.5, 13.5)]

# ------------------------------------------------------------------ holder
GAP = 1.0                                   # holder back face to stand front face
SHAFT_D = 7.90                              # into the 8 mm bore (sand to a slip fit)
SHOULDER_D = 11.0                           # spacer that bears on the inner ring only
SHAFT_SHORT = 0.4                           # shaft ends short of the inner ring, so the washer clamps the ring
PILOT_D, PILOT_L = 2.5, 12.0                # M3 self-tapping screw from the back
H_Y0, H_Y1 = -GAP, -GAP - 14.7              # holder body: back face, front face (y); 1.2 mm wall behind the tie slot
H_R = 12.0                                  # round lower end of the holder (clears the table)
MOT_CL = 0.5                                # pocket over the motor's 12 x 10 section
MOT_Z0 = 12.0                               # pocket bottom, above the axis (as drawn)
CAP_T = 1.6
MOT_Z1 = MOT_Z0 + N20_POCKET_L              # gearbox face, screwed against the cap; spare length is at the bottom
H_TOP = MOT_Z1 + CAP_T
H_HX = (N20_W + MOT_CL) / 2 + 1.25          # body half-width: 1.25 mm side walls (3 perimeters)
TERM_D = 3.0                                # room under the motor for the terminals and wires
TIE_W, TIE_T = 3.5, 1.8                     # zip-tie slot behind the motor


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])

def cyl_y(r, y0, y1, x=0.0, z=0.0, seg=SEG):
    """Cylinder along Y from y0 to y1."""
    lo, hi = sorted((y0, y1))
    return Manifold.cylinder(hi - lo, r, circular_segments=seg).rotate([-90, 0, 0]).translate([x, lo, z])

def cyl_z(r, z0, z1, x=0.0, y=0.0, seg=SEG):
    return Manifold.cylinder(z1 - z0, r, circular_segments=seg).translate([x, y, z0])

def xz_prism(pts, y0, y1):
    """Polygon drawn in (x, z), extruded along Y from y0 to y1."""
    lo, hi = sorted((y0, y1))
    a = sum(x0 * z1 - x1 * z0 for (x0, z0), (x1, z1) in zip(pts, pts[1:] + pts[:1]))
    cs = CrossSection([pts if a > 0 else pts[::-1]])
    return cs.extrude(hi - lo).rotate([90, 0, 0]).translate([0, hi, 0])

def yz_prism(pts, x0, x1):
    """Polygon drawn in (y, z), extruded along X from x0 to x1."""
    a = sum(y0 * z1 - y1 * z0 for (y0, z0), (y1, z1) in zip(pts, pts[1:] + pts[:1]))
    cs = CrossSection([pts if a > 0 else pts[::-1]])
    x0, x1 = sorted((x0, x1))
    return cs.extrude(x1 - x0).transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], float))

def union(parts):
    return Manifold.batch_boolean(parts, OpType.Add) if len(parts) > 1 else parts[0]


# ------------------------------------------------------------------ topology-optimised profiles
def topo_cs(name, min_hole_mm2=8.0, min_island_mm2=4.0, smooth=0.7):
    """Front profile (x, z) from a density field saved by topo_run.py: threshold, fill pin-holes that would only
    add perimeters, drop specks, smooth the staircase, contour -> CrossSection."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    d = np.load(os.path.join(HERE, f"topo_{name}.npz"))
    h, nx, nz, x0, z0 = float(d["h"]), int(d["nx"]), int(d["nz"]), float(d["x0"]), float(d["z0"])
    sol = d["rho"].reshape(nx, nz) > 0.5
    lab, n = ndimage.label(~sol)
    for i in range(1, n + 1):
        m = lab == i
        touches = m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any()
        if not touches and m.sum() * h * h < min_hole_mm2:
            sol |= m
    lab, n = ndimage.label(sol)
    for i in range(1, n + 1):
        if (lab == i).sum() * h * h < min_island_mm2:
            sol &= lab != i
    f = ndimage.gaussian_filter(np.pad(sol.astype(float), 2), smooth)
    xs = x0 + (np.arange(nx + 4) - 1.5) * h
    zs = z0 + (np.arange(nz + 4) - 1.5) * h
    fig = plt.figure(); cs = plt.contour(xs, zs, f.T, levels=[0.5]); plt.close(fig)
    polys = [[tuple(p) for p in poly] for path in cs.get_paths() for poly in path.to_polygons() if len(poly) > 3]
    return CrossSection(polys, FillRule.EvenOdd).simplify(0.02)

def cs_prism_y(cs, y0, y1):
    lo, hi = sorted((y0, y1))
    return cs.extrude(hi - lo).rotate([90, 0, 0]).translate([0, hi, 0])


# ------------------------------------------------------------------ stand (topology-optimised A-frame)
def stand():
    cs = topo_cs("stand")
    ring = CrossSection.circle((BRG_OD + FIT_BRG) / 2 + RING_T, SEG).translate([0, AX_Z])
    feet = [CrossSection.square([28 - FOOT_X0, FOOT_T]).translate([sx * (FOOT_X0 + 5) - 5, 0]) for sx in (-1, 1)]
    cs = cs + ring + feet[0] + feet[1]
    cs = cs ^ CrossSection.square([56, 40]).translate([-28, 0])                   # nothing below the table
    s = cs_prism_y(cs, 0, ST_D)
    for sx in (-1, 1):                                                            # feet pads behind, for the bolts
        s += box(sx * FOOT_X0 if sx > 0 else -28, 28 if sx > 0 else -FOOT_X0, 0, FOOT_Y1, 0, FOOT_T)
    s -= cyl_y((BRG_OD + FIT_BRG) / 2, LIP_T, ST_D + 1, z=AX_Z)                   # bearing pocket, from the back
    s -= cyl_y(LIP_D / 2, -1, LIP_T + 0.01, z=AX_Z)                               # lip
    for x, y in FOOT_HOLES:
        s -= cyl_z(M3_CL / 2, -1, FOOT_T + 1, x, y, 24)
    return s

# ------------------------------------------------------------------ stand
def stand_v1():
    body = box(-ST_R, ST_R, 0, ST_D, 0, AX_Z) + cyl_y(ST_R, 0, ST_D, z=AX_Z)
    flange = box(-FL_HX, FL_HX, 0, FL_Y1, 0, FL_T)
    # side gussets: the trapezoid in the sketch
    gus = [xz_prism([(sx * ST_R, FL_T), (sx * (FL_HX - 1), FL_T), (sx * ST_R, AX_Z + 4)], 0, ST_D) for sx in (-1, 1)]
    # back ribs, in line with the side walls, clear of the bearing pocket
    rib_x = BRG_OD / 2 + FIT_BRG / 2 + 0.4
    ribs = [yz_prism([(ST_D - 0.01, FL_T), (FL_Y1 - 2, FL_T), (ST_D - 0.01, AX_Z + 6)], sx * rib_x, sx * (rib_x + RIB_T))
            for sx in (-1, 1)]
    s = union([body, flange] + gus + ribs)
    s -= cyl_y((BRG_OD + FIT_BRG) / 2, LIP_T, ST_D + 1, z=AX_Z)          # bearing pocket, from the back
    s -= cyl_y(LIP_D / 2, -1, LIP_T + 0.01, z=AX_Z)                    # lip
    for x, y in FL_HOLES:
        s -= cyl_z(M3_CL / 2, -1, FL_T + 1, x, y, 24)
    return s


# ------------------------------------------------------------------ holder (own frame: axis = origin, along Y)
def holder_local():
    # body: topology-optimised front profile (neck from the motor block to the shaft hub), full depth
    cs = topo_cs("holder") + CrossSection.circle(6.5, SEG) + CrossSection.square([2 * H_HX, H_TOP - (MOT_Z0 - TERM_D)]).translate([-H_HX, MOT_Z0 - TERM_D])
    cs = cs ^ CrossSection.square([2 * H_HX, 80]).translate([-H_HX, -20])        # keep the body within the walls
    body = cs_prism_y(cs, H_Y1, H_Y0)
    # shaft through the bearing
    y_ring0 = LIP_T                                                   # bearing front face
    sh = cyl_y(SHOULDER_D / 2, H_Y0 - 0.01, y_ring0) + cyl_y(SHAFT_D / 2, y_ring0 - 0.01, y_ring0 + BRG_W - SHAFT_SHORT)
    h = body + sh
    h -= cyl_y(PILOT_D / 2, y_ring0 + BRG_W, y_ring0 + BRG_W - SHAFT_SHORT - PILOT_L, seg=24)
    # motor pocket: open at the front, gearbox face against the cap
    mx, mt = (N20_W + MOT_CL) / 2, N20_T + MOT_CL
    h -= box(-mx, mx, H_Y1 - 1, H_Y1 + mt, MOT_Z0, MOT_Z1)
    h -= box(-mx + 1.5, mx - 1.5, H_Y1 - 1, H_Y1 + mt, MOT_Z0 - TERM_D, MOT_Z0 + 0.01)   # terminals / wires
    ym = H_Y1 + mt / 2                                                 # motor axis
    h -= cyl_z((N20_BOSS_D + 0.6) / 2, MOT_Z1 - 0.01, H_TOP + 1, 0, ym, 32)
    for sx in (-1, 1):
        h -= cyl_z(0.9, MOT_Z1 - 0.01, H_TOP + 1, sx * N20_HOLE_SP / 2, ym, 16)    # M1.6 clearance
    # zip-tie slot behind the motor, through the body
    yt = H_Y1 + mt + 1.2
    h -= box(-H_HX - 1, H_HX + 1, yt, yt + TIE_T, (MOT_Z0 + MOT_Z1) / 2 - TIE_W / 2, (MOT_Z0 + MOT_Z1) / 2 + TIE_W / 2)
    return h

def holder_at(deg=0.0, part=None):
    """Holder (or any part in the holder frame) turned deg about the bearing axis, placed on the stand."""
    p = holder_local() if part is None else part
    return p.rotate([0, -deg, 0]).translate([0, 0, AX_Z])


# ------------------------------------------------------------------ dummies
def bearing():
    y0 = LIP_T
    return cyl_y(BRG_OD / 2, y0, y0 + BRG_W, z=AX_Z) - cyl_y(BRG_ID / 2, y0 - 1, y0 + BRG_W + 1, z=AX_Z)

def n20_local():
    ym = H_Y1 + (N20_T + MOT_CL) / 2
    z0 = MOT_Z1 - N20_L                                                # shortest N20, gearbox face on the cap
    can = box(-N20_W / 2, N20_W / 2, ym - N20_T / 2, ym + N20_T / 2, z0, MOT_Z1 - 9) ^ cyl_z(N20_W / 2, z0, MOT_Z1, 0, ym)
    gb = box(-N20_W / 2, N20_W / 2, ym - N20_T / 2, ym + N20_T / 2, MOT_Z1 - 9, MOT_Z1 - 0.05)
    boss = cyl_z(N20_BOSS_D / 2, MOT_Z1, H_TOP + 0.6, 0, ym, 24)
    shaft = cyl_z(1.5, H_TOP, H_TOP + N20_SHAFT_L, 0, ym, 24) - box(0.5, 3, ym - 3, ym + 3, H_TOP + 1, H_TOP + 20)
    term = box(-3, 3, ym - 1, ym + 1, z0 - 2, z0)
    return union([can, gb, boss, shaft, term])

def screw_washer():
    y = LIP_T + BRG_W
    return cyl_y(4.5, y, y + 0.8, z=AX_Z) + cyl_y(2.75, y + 0.8, y + 3.8, z=AX_Z)    # M3 DIN 9021 washer + head


def assembly(deg=0.0):
    return {
        "stand": (stand(), "#2b2b2b"),
        "bearing": (bearing(), "#c0c4c8"),
        "holder": (holder_at(deg), "#d23b2a"),
        "n20": (holder_at(deg, n20_local()), "#d9a441"),
        "screw": (screw_washer(), "#8a8f96"),
    }
