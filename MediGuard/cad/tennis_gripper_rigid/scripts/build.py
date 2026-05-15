"""Rigid tennis-ball gripper: stiffer version of cad/tennis_gripper_compact.

Same drive (pinion, SG90/MG90S position, pitch bracket, 66 mm horn span). What changed:
  frame   plate, rails and both pitch lugs are one part; the jaw servo sits in a walled pocket
  jaw     rack is backed by the side wall; one V-ridge is solid, the other side has an adjustable gib
  gib     loose V-strip pushed into the rail by 2 x M3 screws: takes out all play in the slide
  finger  tongue goes down through the jaw and is bolted flat to a wall with 2 x M3 bolts + captive nuts
  stops   one M3 screw per side stops the jaw at the open end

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
SK_GAP = 0.3
SK_Y0 = RAIL_Y1 + SK_GAP                    # 16.3 fixed-side skirt inner face
TUBE_Z = RAIL_H / 2                         # height of the groove centre line on the rail
GV_D = 2.0                                  # groove depth into the rail face (90 deg V, vertex at y = 14.0)
GV_TIP = 0.4                                # ridge tip is cut flat this far back so it never bottoms in the groove
SK_T = 4.2                                  # fixed-side skirt thickness (was 3.0)
SK_Y1 = SK_Y0 + SK_T                        # 20.5
SK_IN = 25.0                                # skirts reach this far inboard of the grip face
RAIL_THICK, RAIL_THICK_X = 1.0, 13.5        # rails are 1 mm thicker on the inside, except beside the pinion flange
# gib (rack side of each jaw)
GIB_T, GIB_Z0, GIB_Z1 = 2.4, 0.7, 7.7
GIB_GAP = 0.3                               # room behind the gib with the screws backed off
GB_Y0 = SK_Y0 + GIB_T + GIB_GAP             # 19.0 gib-side skirt inner face
GB_Y1 = GB_Y0 + 3.6                         # 22.6 outer face
GIB_SX = (-1.5, 18.5)                       # gib screws, x from the grip face (inboard +)

# carriage (jaw) = bridge over the rails + skirts + rack, all one part
CA_OUT, CA_IN = 7.0, 9.0                    # carriage spans [face - 9, face + 7] measured outward
BR_Z0, CAR_Z1 = RAIL_H + 0.3, GEAR_Z1 - 0.2  # bridge 8.3 .. 14.3
SK_Z0 = 0.5
RACK_Z0 = GEAR_Z0 + 0.3                     # 8.6 (clears the pinion flange)
RACK_Y0, RACK_Y1 = A_RACK - M, A_RACK + 1.25 * M + 4.0   # 7.95 .. 15.33
RACK_FREE = 17.0                            # free end of the rack (x, closed position, for the -X jaw)
# finger joint: tongue between the rails, bolted to a cross wall of the jaw (M3 x 12, nut trap open downward)
TG_HW, TG_CL, TG_Z0 = 10.4, 0.15, 1.0       # tongue half-width, side clearance, bottom
WALL_T = 6.9                                # cross wall, from the grip-face plane inboard
FB_Y, FB_Z = 6.5, 9.5                       # finger bolts
CB_D, CB_H = 6.4, 2.0                       # head counterbore in the finger
NT_X0, NT_T, NT_AF = 3.0, 2.7, 5.7          # nut trap: start behind the wall face, thickness, across flats
# open-end stop: M3 x 6 up through the plate, head below
ST_X, ST_R = 39.5, 1.5
XF_STOP = XF_OPEN + 0.7                     # the wall meets the screw here
ST_HW, ST_Z1 = 2.2, 4.2                     # slot in the tongue / wall that clears the screw

# finger (frame style): grip face vertical, tapers in thickness and width, big window
Z_BALL = GEAR_Z1 + 1.5 + BALL_R            # 49.5 ball centre when gripped (1.5 mm over the pinion)
Z_TIP = Z_BALL + 10.0
FT_ROOT, FT_TIP = 7.0, 4.0                  # thickness (X)
FW_ROOT, FW_TIP = 13.0, 8.0                 # half-width (Y)
F_BAR, F_WIN_Z0, F_WIN_TOP = 4.0, 20.0, 4.0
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
LUG_RIB_W, LUG_RIB_TOP, LUG_RIB_BOT = 2.4, 5.5, 2.0   # edge ribs on the outside of each lug (width, height at plate / at axis)
GUS_IN, GUS_OUT = 5.0, 9.0                  # gussets between lug and plate
CHK_T, CHK_CL, CHK_Z0 = 1.8, 0.25, -14.5    # servo pocket side walls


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
    """-X jaw at the closed position. Fixed V-ridge on -Y, gib and rack on +Y."""
    xg = -XF_CLOSED
    x0, x1, xs1 = xg - CA_OUT, xg + CA_IN, xg + SK_IN         # -38, -21, -5
    tw = TG_HW + TG_CL
    j = box(xg, x1, -SK_Y1, GB_Y1, BR_Z0, CAR_Z1)             # bridge over both rails
    j += box(x0, xs1, -SK_Y1, -SK_Y0, SK_Z0, CAR_Z1)          # fixed skirt
    j += box(x0, xg + 0.01, -SK_Y1, -tw, BR_Z0, CAR_Z1)       # cheeks either side of the finger tongue
    j += box(x0, xg + 0.01, tw, GB_Y1, BR_Z0, CAR_Z1)
    j += box(x0, xs1, GB_Y0, GB_Y1, SK_Z0, CAR_Z1)            # gib-side skirt
    j += yz_profile_x(v_ridge(-1), x0, xs1)
    j += box(xg, xg + WALL_T, -tw, tw, TG_Z0, BR_Z0 + 0.01)   # cross wall the finger is bolted to
    # rack: plain section, backbone (tied to the skirt as far as the skirt goes), teeth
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
    # bed-side chamfer on the teeth (the jaw prints top face down): trim the top BED_CH of the tooth zone
    zone = (tcs + CrossSection.square([RACK_FREE + 19.0, RACK_Y1 - (A_RACK + 1.25 * M)]).translate([-19.0, A_RACK + 1.25 * M])
            + CrossSection.square([x_teeth0 + 19.0, RACK_Y1 - RACK_Y0]).translate([-19.0, RACK_Y0]))
    zone = zone ^ CrossSection.square([RACK_FREE + 20.0, 13.0]).translate([-19.0, 0])
    band = CrossSection.square([RACK_FREE + 19.5, 12.5]).translate([-18.5, 0])
    h = BED_CH / 2
    j += rack
    j -= (band - zone.offset(-h, JoinType.Round)).extrude(2 * h + 0.5).translate([0, 0, CAR_Z1 - 2 * h])
    j -= (band - zone.offset(-2 * h, JoinType.Round)).extrude(h + 0.5).translate([0, 0, CAR_Z1 - h])
    j += box(x1 - 0.01, xs1, RACK_Y1 - 0.5, GB_Y0 + 0.01, BR_Z0, CAR_Z1)   # rack backing
    # finger bolts and nut traps (nuts go in from below before the jaw goes on the rails)
    for s in (-1, 1):
        j -= cyl_x(1.7, xg - 1, xg + WALL_T + 0.6, s * FB_Y, FB_Z, 24)
        hexa = CrossSection.circle(NT_AF / math.sqrt(3), 6)             # corners at top/bottom after the swap below
        prof = hexa.rotate(90) + CrossSection.square([NT_AF, 20]).translate([-NT_AF / 2, -20])
        j -= yz_profile_x(prof.translate([s * FB_Y, FB_Z]), xg + NT_X0, xg + NT_X0 + NT_T)
    # slot that clears the open-end stop screw, closed at the inboard end
    j -= box(xg - 1, xg + (XF_STOP - ST_X) + ST_R, -ST_HW, ST_HW, 0, ST_Z1)
    # gib screws (M3 x 6, self-tapping in the skirt)
    for gx in GIB_SX:
        j -= cyl_z(1.3, 0, GB_Y1 - GB_Y0 + 2, seg=24).rotate([-90, 0, 0]).translate([xg + gx, GB_Y0 - 1, TUBE_Z])
    return j

def gib_L(seated=True):
    """V-strip of the -X jaw. seated = pushed into the rail groove by its screws."""
    xg = -XF_CLOSED
    x0, x1 = xg - CA_OUT + 0.5, xg + SK_IN - 0.5
    g = box(x0, x1, SK_Y0, SK_Y0 + GIB_T, GIB_Z0, GIB_Z1) + yz_profile_x(v_ridge(+1), x0, x1)
    for gx in GIB_SX:                                         # dimples for the screw tips
        c = Manifold.cylinder(1.0, 0.7, 1.7, circular_segments=24).rotate([-90, 0, 0])
        g -= c.translate([xg + gx, SK_Y0 + GIB_T - 0.9, TUBE_Z])
    return g if seated else g.translate([0, GIB_GAP - 0.05, 0])

def gib_R():
    return gib_L().rotate([0, 0, 180])

def jaw_R():
    return jaw_L().rotate([0, 0, 180])


# ------------------------------------------------------------------ finger (frame style, bolts onto the jaw)
def finger_L():
    xg = -XF_CLOSED
    side = poly([(xg, CAR_Z1), (xg, Z_TIP), (xg - FT_TIP, Z_TIP), (xg - FT_ROOT, CAR_Z1)])
    front = poly([(-FW_ROOT, CAR_Z1), (FW_ROOT, CAR_Z1), (FW_TIP, Z_TIP), (-FW_TIP, Z_TIP)])
    f = xz_profile_y(side, -FW_ROOT - 1, FW_ROOT + 1) ^ yz_profile_x(front, xg - FT_ROOT - 1, xg + 1)
    f += box(xg - FT_ROOT, xg, -TG_HW, TG_HW, TG_Z0, CAR_Z1 + 0.01)       # tongue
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
        f -= cyl_x(1.7, xg - FT_ROOT - 1, xg + 1, s * FB_Y, FB_Z, 24)
        f -= cyl_x(CB_D / 2, xg - FT_ROOT - 1, xg - FT_ROOT + CB_H, s * FB_Y, FB_Z, 32)
    f -= box(xg - FT_ROOT - 1, xg + 1, -ST_HW, ST_HW, 0, 11.0)            # clears the open-end stop screw
    return f

def finger_R():
    return finger_L().rotate([0, 0, 180])

def at_xf(m, xf, side):
    """Move a part modelled at XF_CLOSED to grip-face position xf. side=+1 for the +X jaw."""
    return m.translate([side * (xf - XF_CLOSED), 0, 0])


# ------------------------------------------------------------------ base plate
def v_groove(sy):
    yv, e = RAIL_Y1 - GV_D, 1.5                                # vertex, overshoot past the rail face
    cs = poly([(sy * yv, TUBE_Z), (sy * (RAIL_Y1 + e), TUBE_Z + GV_D + e), (sy * (RAIL_Y1 + e), TUBE_Z - GV_D - e)])
    return yz_profile_x(cs, -P_HX - 1, P_HX + 1)

def v_ridge(sy):
    """(y, z) section of a V-ridge that sits exactly on the groove flanks (the gib takes up the play), tip cut flat."""
    ya = RAIL_Y1 - GV_D
    yt, yb = ya + GV_TIP, SK_Y0 + 0.5
    return poly([(sy * yb, TUBE_Z - (yb - ya)), (sy * yb, TUBE_Z + (yb - ya)), (sy * yt, TUBE_Z + GV_TIP), (sy * yt, TUBE_Z - GV_TIP)])

def lug_part_R():
    """+X pitch lug, grown out of the plate: web, two edge ribs outside, gussets both sides."""
    top = CrossSection.square([2 * P_HY, 2.0]).translate([-P_HY, -PT - 1.0 - Z_AXIS])   # runs 1 mm into the plate
    prof = CrossSection.batch_hull([top, CrossSection.circle(LUG_R, SEG)])
    # one block, tapered on the outside, then hollowed to leave the web and the edge ribs
    taper = poly([(LUG_IN, -PT + 1), (LUG_OUT + LUG_RIB_TOP, -PT + 1), (LUG_OUT + LUG_RIB_TOP, -PT), (LUG_OUT + LUG_RIB_BOT, Z_AXIS),
                  (LUG_OUT + LUG_RIB_BOT, Z_AXIS - LUG_R - 1), (LUG_IN, Z_AXIS - LUG_R - 1)])
    l = yz_profile_x(prof.translate([0, Z_AXIS]), LUG_IN, LUG_OUT + LUG_RIB_TOP) ^ xz_profile_y(taper, -P_HY - 1, P_HY + 1)
    l -= yz_profile_x(prof.offset(-LUG_RIB_W, JoinType.Miter).translate([0, Z_AXIS]), LUG_OUT, LUG_OUT + 20)
    go = poly([(LUG_OUT - 0.01, -PT + 1), (LUG_OUT + GUS_OUT, -PT + 1), (LUG_OUT + GUS_OUT, -PT), (LUG_OUT - 0.01, -PT - GUS_OUT)])
    gi = poly([(LUG_IN + 0.01, -PT + 1), (LUG_IN - GUS_IN, -PT + 1), (LUG_IN - GUS_IN, -PT), (LUG_IN + 0.01, -PT - GUS_IN)])
    for y in (-P_HY, P_HY - LUG_RIB_W):
        l += xz_profile_y(go, y, y + LUG_RIB_W)
    for y in (-P_HY, -LUG_RIB_W / 2, P_HY - LUG_RIB_W):
        l += xz_profile_y(gi, y, y + LUG_RIB_W)
    win = poly([(-8.0, -9.0), (8.0, -9.0), (5.5, -22.0), (-5.5, -22.0)])    # lightening window above the horn slot
    l -= yz_profile_x(win, LUG_IN - 0.5, LUG_OUT + 0.5)
    # horn-arm slot, open at the bottom; horn screw access; M2 screws into the horn arm holes
    l -= box(LUG_IN - 1, XH, -SLOT_W / 2, SLOT_W / 2, Z_AXIS - LUG_R - 1, Z_AXIS + SLOT_UP)
    l -= box(LUG_OUT, LUG_OUT + 20, -4.5, 4.5, Z_AXIS - LUG_R - 1, -PT)   # ribs open down the middle: screwdriver access
    l -= cyl_x(2.8, LUG_IN - 1, LUG_OUT + 1, 0, Z_AXIS, 32)
    for dz in (8.0, 11.0, 14.0, -8.0, -10.5):
        l -= cyl_x(1.15, LUG_IN - 1, LUG_OUT + 1, 0, Z_AXIS + dz, 16)
    return l

def frame():
    p = box(-P_HX, P_HX, -P_HY, P_HY, -PT, 0)
    for s in (-1, 1):
        lo, hi = sorted((s * RAIL_Y0, s * RAIL_Y1))
        p += box(-P_HX, P_HX, lo, hi, -0.01, RAIL_H)
        lo, hi = sorted((s * (RAIL_Y0 - RAIL_THICK), s * (RAIL_Y0 + 0.01)))
        for sx in (-1, 1):
            a, b_ = sorted((sx * RAIL_THICK_X, sx * P_HX))
            p += box(a, b_, lo, hi, -0.01, RAIL_H)
        p -= v_groove(s)
    # servo pocket: two screw posts (tabs sit 6.5 mm under the plate) joined by side walls that hug the case
    th = (SG["tab_span"] - SG["L"]) / 2
    xa, xb = SG_X0 - th - 1.7, SG_X1 + th + 1.7
    yi = SG["W"] / 2 + CHK_CL
    for x0, x1 in ((xa, SG_X0 - 0.3), (SG_X1 + 0.3, xb)):
        p += box(x0, x1, -yi - 0.01, yi + 0.01, SG_TAB_TOP, -PT + 0.01)
    for s in (-1, 1):
        lo, hi = sorted((s * yi, s * (yi + CHK_T)))
        p += box(xa, xb, lo, hi, CHK_Z0, -PT + 0.01)
    for hx in (SG_XC - SG["hole_sp"] / 2, SG_XC + SG["hole_sp"] / 2):
        p -= cyl_z(0.9, SG_TAB_TOP - 1, -1.0, hx, 0, 24)       # blind: 8.5 mm deep for the servo tab screws
    p -= cyl_z(SG_HOLE_R, -PT - 1, 1)                          # gear tower / horn hub
    p -= box(-28.5, -15.5, -7.0, 7.0, -PT - 1, 1)              # lightening window beside the servo
    p += lug_part_R() + lug_part_R().mirror([1, 0, 0])
    for sx in (-1, 1):
        p -= cyl_z(1.3, -PT - 1, 1, sx * ST_X, 0, 24)          # open-end stop screw, self-tapping from below
    return p

def stop_screws():
    return union([cyl_z(ST_R, -PT, 3.0, sx * ST_X, 0, 24) + cyl_z(2.8, -PT - 2.0, -PT, sx * ST_X, 0, 24) for sx in (-1, 1)])

def finger_bolts_L():
    xg, o = -XF_CLOSED, []
    for s in (-1, 1):
        xh = xg - FT_ROOT + CB_H
        o.append(cyl_x(1.5, xh, xh + 12, s * FB_Y, FB_Z, 24) + cyl_x(2.8, xh - 2.4, xh, s * FB_Y, FB_Z, 24))
        o.append(yz_profile_x((CrossSection.circle(5.5 / math.sqrt(3), 6).rotate(90) - CrossSection.circle(1.55, 24)).translate([s * FB_Y, FB_Z]), xg + NT_X0 + 0.1, xg + NT_X0 + 2.5))
    return union(o)

def gib_screws_L():
    return union([cyl_z(1.25, 0, 6.0, seg=24).rotate([-90, 0, 0]).translate([-XF_CLOSED + gx, SK_Y0 + GIB_T - 0.5, TUBE_Z])
                  + cyl_z(2.8, 0, 2.0, seg=24).rotate([-90, 0, 0]).translate([-XF_CLOSED + gx, SK_Y0 + GIB_T + 5.5, TUBE_Z]) for gx in GIB_SX])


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

def ball(xc=0.0, zc=Z_BALL):
    return sphere(BALL_R, (xc, 0, zc), SEG)


def assembly(xf, pitch_deg=0.0, with_ball=True, ball_z=Z_BALL):
    """Dict name -> (manifold in gripper frame, colour)."""
    pa = pinion_angle(xf)
    parts = {
        "frame": (frame(), "#6b7a3a"),
        "pinion": (pinion().rotate([0, 0, pa]), "#4a5628"),
        "jaw_L": (at_xf(jaw_L(), xf, -1), "#7d8c45"),
        "jaw_R": (at_xf(jaw_R(), xf, +1), "#7d8c45"),
        "gib_L": (at_xf(gib_L(), xf, -1), "#e08a2e"),
        "gib_R": (at_xf(gib_R(), xf, +1), "#e08a2e"),
        "bolts_L": (at_xf(finger_bolts_L() + gib_screws_L(), xf, -1), "#c9ccd1"),
        "bolts_R": (at_xf((finger_bolts_L() + gib_screws_L()).rotate([0, 0, 180]), xf, +1), "#c9ccd1"),
        "stops": (stop_screws(), "#c9ccd1"),
        "finger_L": (at_xf(finger_L(), xf, -1), "#3a3a3a"),
        "finger_R": (at_xf(finger_R(), xf, +1), "#3a3a3a"),
        "sg90": (sg90(), "#2a4fbf"),
        "sg_horn": (sg_horn().rotate([0, 0, pa]), "#f2f2f2"),
        "mg_horns": (to_gripper(mg_horns_local()), "#f2f2f2"),
    }
    if with_ball:
        parts["ball"] = (ball(0, ball_z), "#d7e83a")
    if pitch_deg:
        parts = {k: (pitch_rot(m, pitch_deg), c) for k, (m, c) in parts.items()}
    parts["bracket"] = (to_gripper(bracket_local()), "#555b63")
    parts["mg90s_x2"] = (to_gripper(mg90s_pair_local()), "#1d3a8f")
    return parts
