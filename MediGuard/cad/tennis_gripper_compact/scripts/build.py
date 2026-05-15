"""Compact tennis-ball gripper (flat-plate layout).

One SG90 under a flat base plate turns a pinion between two racks. Each rack is printed in one
piece with its carriage. The carriage straddles both side rails and runs on two short pieces of
4 mm PTFE tube that sit in V-grooves in the rails. A frame-style finger bolts onto each carriage.
Two separate lugs hang under the plate and clamp onto the horns of the twin-MG90S pitch bracket.

Frame (gripper, mm): Z = approach direction (fingers point +Z), X = jaw travel, Y = across.
Origin = pinion axis on the top face of the plate. Pitch axis is parallel to X at (y=0, z=Z_AXIS).
"""
import math, os
import numpy as np
from manifold3d import Manifold, CrossSection, OpType, JoinType

SEG = int(os.environ.get("SEG", "72"))

# ------------------------------------------------------------------ parameters
BALL_R = 33.5                       # tennis ball 65.4-68.6 mm -> nominal 67
XF_CLOSED, XF_OPEN = 30.0, 39.0     # grip-face position: 60 .. 78 mm between the faces
XF_REF = XF_CLOSED                  # parts are modelled at the closed position

# gear: pinion m1.5 z12, +0.3 profile shift, racks on both sides
M, ZT, XS, PA = 1.5, 12, 0.30, math.radians(20)
BL = 0.30                           # total backlash: room for FDM oversize + jaw play on the runners
R_P = M * ZT / 2                    # 9.0 = mm of rack travel per radian
A_RACK = R_P + XS * M               # 9.45 rack reference line
R_TIP = 10.6                        # trimmed from 10.95 (R_P + M(1+XS)) so the shifted teeth keep a ~1 mm tip
BED_CH = 0.3                        # 45 deg-ish chamfer (2 steps) on the bed-side edge of pinion and rack teeth
R_ROOT = R_P - M * (1.25 - XS)      # 7.575
PITCH = math.pi * M

# SG90 hangs under the plate on two screw posts, shaft at the origin, body toward +X.
# arm_above_case = case top to the underside of the horn arms, as measured on the real build
# (the horn sits 6.5 mm higher than the 4.0 mm first assumed, so the servo hangs 6.5 mm lower).
SG = dict(L=22.8, W=12.6, H=22.7, tab_span=32.4, tab_t=2.5, tab_below_top=4.3,
          hole_sp=27.8, shaft_off=6.0, arm_above_case=10.5)
PT = 3.0                                    # plate thickness
SG_DROP = 6.5                               # screw posts: plate underside -> servo tab top
SG_TAB_TOP = -PT - SG_DROP                  # -9.5
SG_TOP = SG_TAB_TOP + SG["tab_below_top"]   # -5.2  case top (now below the plate)
SG_BOT = SG_TOP - SG["H"]                   # -27.9
SG_HOLE_R = 7.5                             # plate hole round the gear tower / spline / horn hub
SG_X0 = -SG["shaft_off"]; SG_X1 = SG_X0 + SG["L"]
SG_XC = (SG_X0 + SG_X1) / 2

# pinion stack
FL_Z0 = SG_TOP + SG["arm_above_case"]       # 5.3  horn arms / pinion flange underside
FL_T, FL_R = 3.0, 11.5                      # flange that takes the cross horn (arms trimmed to r <= 10)
HORN_REC, HORN_ARM_R, HORN_ARM_W = 1.8, 10.2, 6.0
GEAR_Z0 = FL_Z0 + FL_T                      # 8.3
GEAR_Z1 = 14.5
SCREW_ACCESS_D = 5.5

# plate + rails
P_HX, P_HY = 46.0, 16.0
RAIL_Y0, RAIL_Y1, RAIL_H = 12.0, 16.0, 8.0  # rails run the full length on both long edges
# Jaw guide. "printed": a 90 deg V-ridge on each jaw skirt runs in a V-groove in each rail (no extra parts;
# print the jaws in PETG so they slide against PLA rails). "ptfe": two 4 mm PTFE tube runners per jaw instead.
GUIDE = os.environ.get("GUIDE", "printed")
SK_GAP = 0.3
SK_Y0 = RAIL_Y1 + SK_GAP                    # 16.3 skirt inner face
TUBE_Z = RAIL_H / 2                         # height of the groove centre line on the rail
# -- ptfe runners
TUBE_R, TUBE_CL = 2.0, 0.1
TUBE_Y = SK_Y0 + 0.5                        # 16.8 tube centre (0.5 inside the skirt -> held, 1.2 mm into the rail)
# -- printed V-way
GV_D = 2.0                                  # groove depth into the rail face (90 deg V, vertex at y = 14.0)
GV_CL = 0.15                                # normal clearance on each flank -> about +-0.2 mm play
GV_TIP = 0.4                                # ridge tip is cut flat this far back so it never bottoms in the groove
SK_Y1 = 19.3 if GUIDE == "printed" else 20.3   # skirt outer face
SK_IN = 25.0 if GUIDE == "printed" else 9.0    # skirts reach this far inboard of the grip face: long guide = no jamming

# carriage (jaw) = bridge over the rails + skirts + rack, all one part
CA_OUT, CA_IN = 7.0, 9.0                    # carriage spans [face - 9, face + 7] measured outward
BR_Z0, CAR_Z1 = RAIL_H + 0.3, GEAR_Z1 - 0.2  # bridge 8.3 .. 14.3
SK_Z0 = 0.5
RACK_Z0 = GEAR_Z0 + 0.3                     # 8.6 (clears the pinion flange)
RACK_Y0, RACK_Y1 = A_RACK - M, A_RACK + 1.25 * M + 4.0   # 7.95 .. 15.33
RACK_FREE = 17.0                            # free end of the rack (x, closed position, for the -X jaw)
FS_DX, FS_Y = 3.5, 6.0                      # finger screws: from the grip face outward, +-Y

# finger (frame style): grip face vertical, tapers in thickness and width, big window
Z_BALL = GEAR_Z1 + 1.5 + BALL_R            # 49.5 ball centre when gripped (1.5 mm over the pinion)
Z_TIP = Z_BALL + 10.0
FT_ROOT, FT_TIP = 7.0, 3.5                  # thickness (X)
FW_ROOT, FW_TIP = 12.0, 7.0                 # half-width (Y)
F_BAR, F_WIN_Z0, F_WIN_TOP = 3.5, 24.0, 4.0
KNURL_P, KNURL_D = 2.0, 0.6

def f_half_w(z):
    return FW_ROOT + (FW_TIP - FW_ROOT) * (z - CAR_Z1) / (Z_TIP - CAR_Z1)

W_CONTACT = f_half_w(Z_BALL) - F_BAR        # inner edge of the side bars at ball height
XF_CONTACT = math.sqrt(BALL_R ** 2 - W_CONTACT ** 2)   # the ball sits on both bars, a little into the window

# pitch joint: two MG90S back to back (same bracket as before)
MG = dict(L=22.8, W=12.2, case_h=22.5, dome_h=26.5, horn_face=31.0, tab_under=15.9, tab_t=2.5,
          tab_span=32.2, hole_sp=27.8, shaft_off=6.0)
CABLE_STUB, CABLE_W = 1.2, 6.0
SLOT_SPAN = 66.0                            # slot floor to slot floor = horn face to horn face
XH = SLOT_SPAN / 2                          # 33.0
SPINE_T = 3.0
X_CASE_BOT = XH - MG["horn_face"]           # 2.0  servo case bottom (0.5 mm off the spine)
CASE_GAP = X_CASE_BOT - SPINE_T / 2
assert CASE_GAP >= 0.1, "MG90S pair too long for SLOT_SPAN: reduce SPINE_T or check MG[horn_face]"
X_TAB0 = X_CASE_BOT + MG["tab_under"]
X_PL1 = X_TAB0; X_PL0 = X_PL1 - 3.0
SLOT_D, SLOT_W, SLOT_UP = 2.0, 7.4, 17.0
LUG_T = 5.0
LUG_IN, LUG_OUT = XH - SLOT_D, XH - SLOT_D + LUG_T   # 31.0 .. 36.0
LUG_R = 12.0
MG_Z1 = MG["shaft_off"]; MG_Z0 = MG_Z1 - MG["L"]
MG_ZC = (MG_Z0 + MG_Z1) / 2
BRK_R = 15.5
BRK_HY = 8.6
BRK_FL = (-27.5, -24.0)
BRK_FX, BRK_FY = 29.0, 11.0
AX_CLEAR = 18.0
Z_AXIS = SG_BOT - AX_CLEAR                  # -45.9
LUG_FL_T, LUG_FL_X1 = 3.0, 44.0             # lug top flange under the plate
LUG_BOLT_X, LUG_BOLT_Y = 40.5, 8.5          # 2 x M3 per lug, nut on top of the plate


# ------------------------------------------------------------------ helpers
def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])

def cyl_z(r, z0, z1, x=0, y=0, seg=SEG):
    return Manifold.cylinder(z1 - z0, r, circular_segments=seg).translate([x, y, z0])

def cyl_x(r, x0, x1, y=0, z=0, seg=SEG):
    return Manifold.cylinder(x1 - x0, r, circular_segments=seg).rotate([0, 90, 0]).translate([x0, y, z])

def sphere(r, c, seg=SEG):
    return Manifold.sphere(r, circular_segments=seg).translate(list(c))

def union(parts):
    parts = [p for p in parts if p is not None]
    return Manifold.batch_boolean(parts, OpType.Add) if len(parts) > 1 else parts[0]

def yz_profile_x(cs, x0, x1):
    """Extrude a CrossSection drawn in (y, z) along +X from x0 to x1."""
    m = cs.extrude(x1 - x0)
    return m.transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], dtype=float))

def xz_profile_y(cs, y0, y1):
    """Extrude a CrossSection drawn in (x, z) along Y from y0 to y1."""
    return cs.extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])

def poly(pts):
    """CrossSection from a point list, whichever way round it is."""
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    return CrossSection([pts if a > 0 else pts[::-1]])


# ------------------------------------------------------------------ gear
def rack_tooth_poly(xc, s, add, ded, ref, sgn, body=0.0):
    t = math.tan(PA)
    yt, yr = ref + sgn * add, ref - sgn * (ded + body)
    ht, hr = s / 2 - add * t, s / 2 + ded * t
    pts = [(xc - hr, yr), (xc + hr, yr), (xc + ht, yt), (xc - ht, yt)]
    return pts if sgn > 0 else pts[::-1]

def pinion_cs():
    """Pinion outline generated by rolling the rack cutter around a blank."""
    blank = CrossSection.circle(R_TIP, 180)
    s_cut = PITCH / 2 + BL / 2
    cutters = []
    for phi in np.linspace(-1.25, 1.25, 241):
        teeth = [CrossSection([rack_tooth_poly(k * PITCH + PITCH / 2, s_cut, 1.25 * M, 2 * M, -A_RACK, +1)])
                 for k in range(-5, 6)]
        c = CrossSection.batch_boolean(teeth, OpType.Add).translate([R_P * phi, 0]).rotate(math.degrees(-phi))
        cutters.append(c)
    g = blank - CrossSection.batch_boolean(cutters, OpType.Add)
    w = math.pi / ZT
    wedge = CrossSection([[(0, 0)] + [(30 * math.cos(-math.pi / 2 + a), 30 * math.sin(-math.pi / 2 + a))
                                       for a in np.linspace(-w, w, 9)]])
    tooth = g ^ wedge
    out = CrossSection.batch_boolean([tooth.rotate(360.0 / ZT * i) for i in range(ZT)], OpType.Add)
    return out + CrossSection.circle(R_ROOT + 0.05, 96)

def bed_chamfered(cs, z0, z1):
    """Extrude cs from z0 to z1; the top BED_CH (the face that lies on the bed) steps in by BED_CH/2 then BED_CH."""
    h = BED_CH / 2
    out = cs.extrude(z1 - z0 - 2 * h).translate([0, 0, z0])
    out += cs.offset(-h, JoinType.Round).extrude(h + 0.01).translate([0, 0, z1 - 2 * h - 0.005])
    out += cs.offset(-2 * h, JoinType.Round).extrude(h + 0.005).translate([0, 0, z1 - h - 0.005])
    return out

def pinion():
    p = bed_chamfered(pinion_cs(), GEAR_Z0, GEAR_Z1) + cyl_z(FL_R, FL_Z0, GEAR_Z0 + 0.01)
    cut = [box(-HORN_ARM_R, HORN_ARM_R, -HORN_ARM_W / 2, HORN_ARM_W / 2, FL_Z0 - 1, FL_Z0 + HORN_REC),
           box(-HORN_ARM_W / 2, HORN_ARM_W / 2, -HORN_ARM_R, HORN_ARM_R, FL_Z0 - 1, FL_Z0 + HORN_REC),
           cyl_z(4.2, FL_Z0 - 1, FL_Z0 + HORN_REC),
           cyl_z(SCREW_ACCESS_D / 2, FL_Z0 - 1, GEAR_Z1 + 1)]
    return p - union(cut)

def pinion_angle(xf):
    """CCW pinion rotation (deg) for grip-face position xf (CCW opens)."""
    return math.degrees((xf - XF_REF) / R_P)


# ------------------------------------------------------------------ jaw = carriage + rack (one part)
def jaw_L():
    """-X jaw at the closed position: carriage on the rails, rack in the +Y lane reaching past the pinion."""
    xg = -XF_CLOSED
    x0, x1 = xg - CA_OUT, xg + CA_IN                          # -37 .. -21
    j = box(x0, x1, -SK_Y1, SK_Y1, BR_Z0, CAR_Z1)             # bridge over both rails
    xs1 = xg + SK_IN                                          # inner end of the skirts (longer than the bridge)
    for s in (-1, 1):
        lo, hi = sorted((s * SK_Y0, s * SK_Y1))
        j += box(x0, xs1, lo, hi, SK_Z0, CAR_Z1)              # skirt outside each rail
        if GUIDE == "printed":
            j += yz_profile_x(v_ridge(s), x0, xs1)
    # rack: plain section, backbone, teeth
    x_teeth0 = -8.0
    rack = box(x1 - 0.01, x_teeth0, RACK_Y0, RACK_Y1, RACK_Z0, CAR_Z1)
    rack += box(x1 - 0.01, RACK_FREE, A_RACK + 1.25 * M + 0.01, RACK_Y1, RACK_Z0, CAR_Z1)
    s_t = PITCH / 2 - BL / 2
    k0 = math.floor((x_teeth0 - PITCH / 2) / PITCH) - 1
    k1 = math.ceil((RACK_FREE - PITCH / 2) / PITCH) + 1
    teeth = [CrossSection([rack_tooth_poly(k * PITCH + PITCH / 2, s_t, M, 1.25 * M + 0.02, A_RACK, -1)])
             for k in range(k0, k1 + 1)]
    tcs = CrossSection.batch_boolean(teeth, OpType.Add) ^ CrossSection.square([RACK_FREE - x_teeth0, 20]).translate([x_teeth0, 0])
    rack += tcs.extrude(CAR_Z1 - RACK_Z0).translate([0, 0, RACK_Z0])
    j += rack
    # bed-side chamfer on the teeth (the jaw prints top face down): trim the top BED_CH of the tooth zone
    zone = (tcs + CrossSection.square([RACK_FREE + 19.0, RACK_Y1 - (A_RACK + 1.25 * M)]).translate([-19.0, A_RACK + 1.25 * M])
            + CrossSection.square([x_teeth0 + 19.0, RACK_Y1 - RACK_Y0]).translate([-19.0, RACK_Y0]))
    zone = zone ^ CrossSection.square([RACK_FREE + 20.0, 13.0]).translate([-19.0, 0])
    band = CrossSection.square([RACK_FREE + 19.5, 12.5]).translate([-18.5, 0])
    h = BED_CH / 2
    j -= (band - zone.offset(-h, JoinType.Round)).extrude(2 * h + 0.5).translate([0, 0, CAR_Z1 - 2 * h])
    j -= (band - zone.offset(-2 * h, JoinType.Round)).extrude(h + 0.5).translate([0, 0, CAR_Z1 - h])
    # PTFE tube channels (tube is pushed in from the end before the jaw goes on the rail)
    if GUIDE == "ptfe":
        for s in (-1, 1):
            j -= cyl_x(TUBE_R + 0.05, x0 - 1, x1 + 1, s * TUBE_Y, TUBE_Z, 32)
    # finger screws (M3 x 12 up through the bridge into the finger)
    for s in (-1, 1):
        j -= cyl_z(1.65, BR_Z0 - 1, CAR_Z1 + 1, xg - FS_DX, s * FS_Y, 24)
    # lightening window in the inboard half of the bridge (keeps the rack root solid)
    j -= box(xg + 2.0, x1 - 2.0, -SK_Y0 + 2.5, RACK_Y0 - 2.5, BR_Z0 - 1, CAR_Z1 + 1)
    return j

def jaw_R():
    return jaw_L().rotate([0, 0, 180])


# ------------------------------------------------------------------ finger (frame style, bolts onto the jaw)
def finger_L():
    xg = -XF_CLOSED
    side = poly([(xg, CAR_Z1), (xg, Z_TIP), (xg - FT_TIP, Z_TIP), (xg - FT_ROOT, CAR_Z1)])
    front = poly([(-FW_ROOT, CAR_Z1), (FW_ROOT, CAR_Z1), (FW_TIP, Z_TIP), (-FW_TIP, Z_TIP)])
    f = xz_profile_y(side, -FW_ROOT - 1, FW_ROOT + 1) ^ yz_profile_x(front, xg - FT_ROOT - 1, xg + 1)
    zw1 = Z_TIP - F_WIN_TOP
    win = poly([(-(f_half_w(F_WIN_Z0) - F_BAR), F_WIN_Z0), (f_half_w(F_WIN_Z0) - F_BAR, F_WIN_Z0),
                (f_half_w(zw1) - F_BAR, zw1), (-(f_half_w(zw1) - F_BAR), zw1)])
    f -= yz_profile_x(win, xg - FT_ROOT - 2, xg + 2)
    # knurl: V-grooves across the grip face
    grooves = []
    z = CAR_Z1 + 3.0
    while z < Z_TIP - 1.0:
        grooves.append(poly([(xg + 0.5, z - KNURL_D - 0.5), (xg - KNURL_D, z), (xg + 0.5, z + KNURL_D + 0.5)]))
        z += KNURL_P
    f -= xz_profile_y(CrossSection.batch_boolean(grooves, OpType.Add), -FW_ROOT - 1, FW_ROOT + 1)
    for s in (-1, 1):
        f -= cyl_z(1.25, CAR_Z1 - 1, CAR_Z1 + 8.0, xg - FS_DX, s * FS_Y, 24)   # M3 self-tapping pilots
    return f

def finger_R():
    return finger_L().rotate([0, 0, 180])

def at_xf(m, xf, side):
    """Move a part modelled at XF_CLOSED to grip-face position xf. side=+1 for the +X jaw."""
    return m.translate([side * (xf - XF_CLOSED), 0, 0])


# ------------------------------------------------------------------ base plate
def v_groove(sy):
    if GUIDE == "printed":
        yv, e = RAIL_Y1 - GV_D, 1.5                            # vertex, overshoot past the rail face
        cs = poly([(sy * yv, TUBE_Z), (sy * (RAIL_Y1 + e), TUBE_Z + GV_D + e), (sy * (RAIL_Y1 + e), TUBE_Z - GV_D - e)])
    else:
        d = (TUBE_R + TUBE_CL) * math.sqrt(2)                 # half-diagonal of the square the tube fits in
        cs = CrossSection([[(sy * TUBE_Y + d, TUBE_Z), (sy * TUBE_Y, TUBE_Z + d), (sy * TUBE_Y - d, TUBE_Z), (sy * TUBE_Y, TUBE_Z - d)]])
    return yz_profile_x(cs, -P_HX - 1, P_HX + 1)

def v_ridge(sy):
    """(y, z) section of the V-ridge on a jaw skirt: the groove shape moved out by the flank clearance, tip cut flat."""
    ya = RAIL_Y1 - GV_D + GV_CL * math.sqrt(2)                # where the ridge apex would be
    yt, yb = ya + GV_TIP, SK_Y0 + 0.5                         # flat tip / root (0.5 into the skirt)
    return poly([(sy * yb, TUBE_Z - (yb - ya)), (sy * yb, TUBE_Z + (yb - ya)), (sy * yt, TUBE_Z + GV_TIP), (sy * yt, TUBE_Z - GV_TIP)])

def plate():
    p = box(-P_HX, P_HX, -P_HY, P_HY, -PT, 0)
    for s in (-1, 1):
        lo, hi = sorted((s * RAIL_Y0, s * RAIL_Y1))
        p += box(-P_HX, P_HX, lo, hi, -0.01, RAIL_H)
        p -= v_groove(s)
    # two screw posts that hold the SG90 tabs 6.5 mm under the plate (M2 pilots up the middle)
    th = (SG["tab_span"] - SG["L"]) / 2
    for x0, x1 in ((SG_X0 - th - 1.7, SG_X0 - 0.3), (SG_X1 + 0.3, SG_X1 + th + 1.7)):
        p += box(x0, x1, -SG["W"] / 2, SG["W"] / 2, SG_TAB_TOP, -PT + 0.01)
    for hx in (SG_XC - SG["hole_sp"] / 2, SG_XC + SG["hole_sp"] / 2):
        p -= cyl_z(0.9, SG_TAB_TOP - 1, -1.0, hx, 0, 24)       # blind: 8.5 mm deep for the SG90 tab screws
    p -= cyl_z(SG_HOLE_R, -PT - 1, 1)                          # gear tower / horn hub
    for sx in (-1, 1):
        # lightening windows under the jaws
        lo, hi = sorted((sx * 24.5, sx * 36.0))
        p -= box(lo, hi, -6.5, 6.5, -PT - 1, 1)
        # lug bolts (M3, nut on top)
        for sy in (-1, 1):
            p -= cyl_z(1.7, -PT - 1, 1, sx * LUG_BOLT_X, sy * LUG_BOLT_Y, 24)
    return p


# ------------------------------------------------------------------ pitch lug (x2, separate, bolts under the plate)
def lug_R():
    """+X lug: plate with the horn-arm slot, plus a top flange that bolts under the base plate."""
    top = CrossSection.square([2 * P_HY, LUG_FL_T]).translate([-P_HY, -PT - LUG_FL_T - Z_AXIS])
    prof = CrossSection.batch_hull([top, CrossSection.circle(LUG_R, SEG)]).translate([0, Z_AXIS])
    l = yz_profile_x(prof, LUG_IN, LUG_OUT)
    l += box(LUG_OUT - 0.01, LUG_FL_X1, -P_HY, P_HY, -PT - LUG_FL_T, -PT)
    # gusset between flange and lug plate (45 deg, prints without support when the lug lies inner-face down)
    gus = poly([(LUG_OUT - 0.01, -PT - LUG_FL_T), (LUG_OUT + 5.0, -PT - LUG_FL_T), (LUG_OUT - 0.01, -PT - LUG_FL_T - 5.0)])
    for y in (-P_HY, P_HY - 2.5):
        l += xz_profile_y(gus, y, y + 2.5)
    # window
    win = poly([(-7.5, -10.0), (7.5, -10.0), (0, -20.5)])
    l -= yz_profile_x(win, LUG_IN - 1, LUG_OUT + 1)
    # horn-arm slot, open at the bottom; horn screw access; M2 screws into the horn arm holes
    l -= box(LUG_IN - 1, XH, -SLOT_W / 2, SLOT_W / 2, Z_AXIS - LUG_R - 1, Z_AXIS + SLOT_UP)
    l -= cyl_x(2.8, LUG_IN - 1, LUG_OUT + 1, 0, Z_AXIS, 32)
    for dz in (8.0, 11.0, 14.0, -8.0, -10.5):
        l -= cyl_x(1.15, LUG_IN - 1, LUG_OUT + 1, 0, Z_AXIS + dz, 16)
    for sy in (-1, 1):
        l -= cyl_z(1.7, -PT - LUG_FL_T - 1, -PT + 1, LUG_BOLT_X, sy * LUG_BOLT_Y, 24)
    return l

def lug_L():
    return lug_R().mirror([1, 0, 0])


# ------------------------------------------------------------------ pitch bracket (pitch frame: z relative to axis)
def bracket_local():
    """Holds two MG90S back to back (pitch frame)."""
    clip = cyl_x(BRK_R, -60, 60, 0, 0) + box(-60, 60, -60, 60, -60, 0)
    z0 = BRK_FL[1]
    parts = [box(-SPINE_T / 2, SPINE_T / 2, -BRK_HY, BRK_HY, z0 - 0.01, MG_Z1 + 2.0)]
    for sx in (-1, 1):
        lo, hi = sorted((sx * X_PL0, sx * X_PL1))
        pl = box(lo, hi, -BRK_HY, BRK_HY, z0 - 0.01, 20)
        pl -= box(lo - 1, hi + 1, -MG["W"] / 2 - 0.25, MG["W"] / 2 + 0.25, MG_Z0 - 0.25, MG_Z1 + 0.25)
        pl -= box(lo - 1, hi + 1, -CABLE_W / 2, CABLE_W / 2, MG_Z0 - CABLE_STUB - 0.3, MG_Z0)
        for zh in (MG_ZC - MG["hole_sp"] / 2, MG_ZC + MG["hole_sp"] / 2):
            pl -= cyl_x(0.85, lo - 1, hi + 1, 0, zh, 16)
        parts.append(pl)
        rlo, rhi = sorted((0.0, sx * X_PL1))
        for y0, y1 in ((-BRK_HY, -MG["W"] / 2 - 0.3), (MG["W"] / 2 + 0.3, BRK_HY)):
            parts.append(box(rlo, rhi, y0, y1, z0 - 0.01, 2.0))
        glo, ghi = sorted((sx * X_PL1, sx * (BRK_FX - 1)))
        g_top = MG_Z0 - (MG["tab_span"] - MG["L"]) / 2 - 0.5
        parts.append(Manifold.hull(box(lo, hi, -BRK_HY, BRK_HY, z0 - 0.01, g_top) + box(glo, ghi, -BRK_HY, BRK_HY, z0 - 0.01, z0 + 0.1)))
    parts.append(box(-BRK_FX, BRK_FX, -BRK_FY, BRK_FY, BRK_FL[0], z0))
    b = union(parts) ^ clip
    rw = CrossSection([[(0, -7.0), (5.0, 0), (0, 7.0), (-5.0, 0)]])
    for sx in (-1, 1):
        b -= rw.translate([sx * (X_PL0 / 2 + SPINE_T / 4), -11.0]).extrude(2 * BRK_HY + 2).rotate([90, 0, 0]).translate([0, BRK_HY + 1, 0])
        for y in (-7.0, 7.0):
            b -= cyl_z(1.7, BRK_FL[0] - 1, 0, sx * 24.0, y, 24)
        lo, hi = sorted((sx * 2.5, sx * 10.0))
        b -= box(lo, hi, -4.0, 4.0, BRK_FL[0] - 1, z0 + 0.5)
    return b

def mg90s_pair_local():
    out = []
    for sx in (-1, 1):
        def bx(a, b_, *r):
            lo, hi = sorted((sx * a, sx * b_)); return box(lo, hi, *r)
        def cx(r, a, b_, *p):
            lo, hi = sorted((sx * a, sx * b_)); return cyl_x(r, lo, hi, *p)
        th = (MG["tab_span"] - MG["L"]) / 2
        out += [bx(X_CASE_BOT, X_CASE_BOT + MG["case_h"], -MG["W"] / 2, MG["W"] / 2, MG_Z0, MG_Z1),
                bx(X_TAB0, X_TAB0 + MG["tab_t"], -MG["W"] / 2, MG["W"] / 2, MG_Z0 - th, MG_Z1 + th),
                bx(X_CASE_BOT + 1.0, X_CASE_BOT + 5.0, -2.0, 2.0, MG_Z0 - CABLE_STUB, MG_Z0 + 0.1),
                cx(5.5, X_CASE_BOT + MG["case_h"] - 0.1, X_CASE_BOT + MG["dome_h"], 0, 0, 32),
                cx(2.4, X_CASE_BOT + MG["dome_h"] - 0.1, XH - 4.5, 0, 0, 24)]
    return union(out)

def mg_horns_local():
    out = []
    for sx in (-1, 1):
        lo, hi = sorted((sx * (XH - 1.8), sx * XH))
        hlo, hhi = sorted((sx * (XH - 4.5), sx * (XH - 1.8)))
        out += [box(lo, hi, -2.8, 2.8, -15.5, 15.5), cyl_x(3.5, hlo, hhi, 0, 0, 24), cyl_x(3.5, lo, hi, 0, 0, 24)]
    return union(out)

def to_gripper(m):
    return m.translate([0, 0, Z_AXIS])

def pitch_rot(m, deg):
    return m.translate([0, 0, -Z_AXIS]).rotate([deg, 0, 0]).translate([0, 0, Z_AXIS])


# ------------------------------------------------------------------ dummies
def sg90():
    body = box(SG_X0, SG_X1, -SG["W"] / 2, SG["W"] / 2, SG_BOT, SG_TOP)
    th = (SG["tab_span"] - SG["L"]) / 2
    tabs = box(SG_X0 - th, SG_X1 + th, -SG["W"] / 2, SG["W"] / 2, SG_TAB_TOP - SG["tab_t"], SG_TAB_TOP)
    dome = cyl_z(5.9, SG_TOP - 0.01, SG_TOP + 4.0, 0, 0, 32)
    spline = cyl_z(2.4, SG_TOP + 4.0, FL_Z0 + 0.5, 0, 0, 24)
    return body + tabs + dome + spline

def sg_horn():
    r = HORN_ARM_R - 0.4
    arms = box(-r, r, -2.6, 2.6, FL_Z0, FL_Z0 + 1.6) + box(-2.6, 2.6, -r, r, FL_Z0, FL_Z0 + 1.6)
    return arms + cyl_z(3.6, FL_Z0 - 2.4, FL_Z0 + 1.6, 0, 0, 24)

def tubes_L():
    """The two PTFE runners of the -X jaw (closed position)."""
    xg = -XF_CLOSED
    return union([cyl_x(TUBE_R, xg - CA_OUT + 0.5, xg + CA_IN - 0.5, s * TUBE_Y, TUBE_Z, 24) for s in (-1, 1)])

def ball(xc=0.0, zc=Z_BALL):
    return sphere(BALL_R, (xc, 0, zc), SEG)


def assembly(xf, pitch_deg=0.0, with_ball=True, ball_z=Z_BALL):
    """Dict name -> (manifold in gripper frame, colour)."""
    pa = pinion_angle(xf)
    parts = {
        "plate": (plate(), "#6b7a3a"),
        "lug_L": (lug_L(), "#5d6b31"),
        "lug_R": (lug_R(), "#5d6b31"),
        "pinion": (pinion().rotate([0, 0, pa]), "#4a5628"),
        "jaw_L": (at_xf(jaw_L(), xf, -1), "#7d8c45"),
        "jaw_R": (at_xf(jaw_R(), xf, +1), "#7d8c45"),
        "finger_L": (at_xf(finger_L(), xf, -1), "#3a3a3a"),
        "finger_R": (at_xf(finger_R(), xf, +1), "#3a3a3a"),
        "sg90": (sg90(), "#2a4fbf"),
        "sg_horn": (sg_horn().rotate([0, 0, pa]), "#f2f2f2"),
        "mg_horns": (to_gripper(mg_horns_local()), "#f2f2f2"),
    }
    if GUIDE == "ptfe":
        parts["tubes"] = (at_xf(tubes_L(), xf, -1) + at_xf(tubes_L().rotate([0, 0, 180]), xf, +1), "#e6e1f5")
    if with_ball:
        parts["ball"] = (ball(0, ball_z), "#d7e83a")
    if pitch_deg:
        parts = {k: (pitch_rot(m, pitch_deg), c) for k, (m, c) in parts.items()}
    parts["bracket"] = (to_gripper(bracket_local()), "#555b63")
    parts["mg90s_x2"] = (to_gripper(mg90s_pair_local()), "#1d3a8f")
    return parts
