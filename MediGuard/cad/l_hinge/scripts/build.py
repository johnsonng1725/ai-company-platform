"""L-shaped hinge bracket.

One leg has an 8 mm hole (the 628ZZ bearing's bore size), the other an M4 clearance hole with a hex trap
for an M4 nut on its inner face.

Frame (mm): the L profile is drawn in Y-Z and extruded along X (width), centred on x = 0.
Outer corner at the origin. Nut leg: y 0..NUT_L, z 0..T (lies flat). Hole leg: y 0..T, z 0..HOLE_L (stands up).
"""
import math, os
import numpy as np
from manifold3d import Manifold, CrossSection, OpType

SEG = int(os.environ.get("SEG", "96"))

# ------------------------------------------------------------------ parameters
W = 20.0                    # width (along x)
T = 5.0                     # leg thickness
NUT_L, HOLE_L = 30.0, 30.0  # leg lengths from the outer corner
CH = 5.0                    # 45° web in the inside corner (full width: stiff, and prints without overhangs)

HOLE_D = 8.0 + 0.2          # 8 mm hole, + 0.2 so a printed hole comes out at about 8.0
HOLE_C = 20.0               # hole centre from the outer corner (15 from the inner face)

M4_CL = 4.5                 # M4 clearance
NUT_AF, NUT_H = 7.0, 3.2    # M4 nut: 7 mm across the flats, 3.2 mm thick
NUT_FIT = 0.3               # pocket = 7.3 across the flats: a light press, the nut can't spin
NUT_DEPTH = 3.4             # pocket depth from the inner face (1.6 mm left under the nut)
NUT_C = 20.0                # M4 hole centre from the outer corner

TEARDROP = True             # 45° roof on the horizontal holes when printed on its side
BOSS_D, BOSS_H = 11.5, 1.0  # ring on the outer face round the 8 mm hole: presses on the bearing's inner ring only


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])

def poly(pts):
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    return CrossSection([pts if a > 0 else pts[::-1]])

def hole_cs(d, teardrop=TEARDROP):
    """Round hole; with teardrop, a 45° point toward +u so it prints with no droop when +u is up."""
    c = CrossSection.circle(d / 2, SEG)
    if teardrop:
        r = d / 2
        c += poly([(r * math.sqrt(0.5), r * math.sqrt(0.5)), (0, r * math.sqrt(2)), (-r * math.sqrt(0.5), r * math.sqrt(0.5)),
                   (-r * math.sqrt(0.5), 0), (r * math.sqrt(0.5), 0)]).rotate(-90)   # point toward +u (first axis)
    return c

def hex_cs(af):
    r = af / math.sqrt(3)                       # centre to corner
    return CrossSection([[(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(0, 360, 60)]])


def l_hinge():
    prof = poly([(0, 0), (NUT_L, 0), (NUT_L, T), (T + CH, T), (T, T + CH), (T, HOLE_L), (0, HOLE_L)])   # (y, z)
    body = prof.extrude(W).transform(np.array([[0, 0, 1, -W / 2], [1, 0, 0, 0], [0, 1, 0, 0]], float))
    if BOSS_H > 0:      # boss on the outer face (y < 0), round hole through it (no teardrop: it's only 1 mm long)
        boss = Manifold.cylinder(BOSS_H + 0.01, BOSS_D / 2, circular_segments=SEG).rotate([90, 0, 0]).translate([0, 0.01, HOLE_C])
        boss -= Manifold.cylinder(BOSS_H + 2, HOLE_D / 2, circular_segments=SEG).rotate([90, 0, 0]).translate([0, 1, HOLE_C])
        body += boss
    # 8 mm hole through the standing leg, along y; teardrop point toward +x (up when printed on its side)
    h8 = hole_cs(HOLE_D).extrude(T + 2).transform(np.array([[1, 0, 0, 0], [0, 0, 1, -1], [0, 1, 0, HOLE_C]], float))
    # the cross-section's first axis (u) maps to +x, second (v) to +z
    body -= h8
    # M4 hole through the flat leg, along z; teardrop point toward +x
    h4 = hole_cs(M4_CL).extrude(T + 2).translate([0, 0, -1]).translate([0, NUT_C, 0])
    body -= h4
    # hex nut trap in the inner face (top of the flat leg); a corner points toward +x so the pocket roof is a
    # 120° peak when printed on its side
    nut = hex_cs(NUT_AF + NUT_FIT).extrude(NUT_DEPTH + 1).translate([0, NUT_C, T - NUT_DEPTH])
    body -= nut
    return body


# ------------------------------------------------------------------ dummies for the checks / renders
def m4_nut():
    n = hex_cs(NUT_AF).extrude(NUT_H).translate([0, NUT_C, T - NUT_DEPTH])
    return n - Manifold.cylinder(NUT_H + 2, 2.0, circular_segments=32).translate([0, NUT_C, T - NUT_DEPTH - 1])

def m4_bolt(length=12.0):
    head = Manifold.cylinder(4.0, 3.5, circular_segments=32).translate([0, NUT_C, -4.0])
    return head + Manifold.cylinder(length, 2.0, circular_segments=32).translate([0, NUT_C, 0])

def shaft8(length=24.0):
    return Manifold.cylinder(length, 4.0, circular_segments=SEG).rotate([-90, 0, 0]).translate([0, -length / 2 + T / 2, HOLE_C])

def assembly():
    return {"hinge": (l_hinge(), "#2f6db5"), "nut": (m4_nut(), "#9aa0a6"), "bolt": (m4_bolt(), "#6b7075"),
            "shaft": (shaft8(), "#c0c4c8")}
