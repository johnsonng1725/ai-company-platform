"""Tennis-ball parallel gripper: one SG90 drives a pinion between two racks (rack-and-pinion,
like the reference photo), each rack carries a cupped finger. The root has a clevis that
straddles two MG90S pitch servos (back to back, driven together) held in their own bracket.

Frame (gripper, all mm):  Z = approach direction (fingers point +Z),  X = jaw travel,
Y = rack lanes.  Origin = pinion axis at the top face of the deck.  Pitch axis is parallel
to X at (y=0, z=Z_AXIS).
"""
import math, os
import numpy as np
from manifold3d import Manifold, CrossSection, OpType, JoinType
manifold3d_OpType = OpType

SEG = int(os.environ.get("SEG", "72"))

# ------------------------------------------------------------------ parameters
BALL_R = 33.5            # tennis ball 65.4-68.6 mm  -> nominal 67
# finger: tapered plate with lightening holes and a knurled flat grip face (reference style)
CARR_OFF = 4.0           # grip face sits this far inboard of the carriage (knuckle) inner face
FIN_T = 20.0             # plate thickness (Y) = width of the grip face, centred on the ball
FIN_TIP_W = 7.0          # plate width (X) at the tip
FIN_WEB, FIN_RIM, FIN_ORIM = 2.5, 4.0, 2.5   # finger web (on the +Y side) / grip-edge rim / back rim
COVER_SCREW_X = 21.0     # 2 cover screws on the centre line, into the divider bosses
JAW_HH = 27.0            # finger tip height above the ball centre
Z_FIN0 = 13.5            # underside of the plate where it overhangs the palm
KN_Y0, KN_Z1 = -19.5, 14.0   # knuckle (carriage block) -Y side and top
KNURL_P, KNURL_D = 2.4, 0.8  # knurl groove pitch / depth
HOOK_D, HOOK_ZA, HOOK_TIP_T = 9.0, 57.0, 1.5   # tip hook: reach inward, start height on the grip face, tip thickness
HOLES = ((23, 5.0), (34, 4.3), (45, 3.5), (55, 2.6), (63, 1.8))   # (z, r) lightening holes
FOOT_L = 18.0            # knuckle length (X) that takes the rack end
SOCKET_D = 16.0          # rack socket depth from the knuckle inner face
BOLT_DX = (6.5, 12.5)    # rack bolts (vertical M3) from the knuckle inner face; heads clear the lug ledge
Z_BALL = 47.0            # ball centre height when gripped

# gear: pinion m1.5 z12 with +0.3 profile shift (no undercut), racks on both sides
M, ZT, XS, PA = 1.5, 12, 0.30, math.radians(20)
BL = 0.20                # total backlash
R_P = M * ZT / 2                       # 9.0 pitch radius = mm of rack travel per radian
A_RACK = R_P + XS * M                  # 9.45 rack reference line distance
R_TIP = R_P + M * (1 + XS)             # 10.95
R_ROOT = R_P - M * (1.25 - XS)         # 7.575
PITCH = math.pi * M

# finger travel (xf = position of the jaw face, symmetric about X = 0)
XF_CLOSED, XF_OPEN = 29.5, 48.0       # 59 .. 96 mm between the grip faces (hook tips 80 mm apart when open)
XF_CONTACT = BALL_R                    # flat faces touch the ball at its equator
XF_REF = XF_CLOSED                     # pinion angle 0 / rack phase reference

# housing / Z stack
H_HX = 31.5              # housing half-length (X)
H_END_T = 2.5            # end wall thickness
H_HY = 18.1              # housing half-width (Y): 2.4 mm lane walls
LANE_IN, LANE_OUT = A_RACK - M - 0.4, A_RACK + 1.25 * M + 4.0 + 0.4   # 7.55 .. 15.7
RACK_Y0, RACK_Y1 = A_RACK - M, A_RACK + 1.25 * M + 4.0                # 7.95 .. 15.325
DECK_T = 3.0
RACK_H = 8.0
Z_COVER0 = 8.4
COVER_T = 2.4
GEAR_Z0, GEAR_Z1 = -0.5, 8.0
FL_Z0, FL_D, DECK_HOLE_D = -3.5, 32.0, 33.0
HORN_REC = 2.0           # cross-horn recess depth in the pinion flange
HORN_ARM_R, HORN_ARM_W = 14.5, 6.0
SCREW_ACCESS_D = 5.5

# SG90 (gripper drive). Modelled nominal; shaft at X=0,Y=0, body runs toward +X.
SG = dict(L=22.8, W=12.6, H=22.7, tab_span=32.4, tab_t=2.5, tab_below_top=4.3,
          hole_sp=27.8, shaft_off=6.0, arm_above_case=4.0)
SG_TOP = FL_Z0 - SG["arm_above_case"]            # -7.5  case top
SG_TAB_TOP = SG_TOP - SG["tab_below_top"]        # -11.8
SG_BOT = SG_TOP - SG["H"]                        # -30.2
SG_X0 = -SG["shaft_off"]; SG_X1 = SG_X0 + SG["L"]
SG_XC = (SG_X0 + SG_X1) / 2
H_BOT = SG_BOT - 2.3                             # -32.5 housing bottom

# pitch joint: two MG90S back to back, shafts pointing out at both lugs, driven together (one mirrored).
# Pitch frame: same X; Z measured from the pitch axis.
MG = dict(L=22.8, W=12.2, case_h=22.5, dome_h=26.5, horn_face=31.0, tab_under=15.9, tab_t=2.5,
          tab_span=32.2, hole_sp=27.8, shaft_off=6.0)   # nominal MG90S, mm from the case bottom
CABLE_STUB, CABLE_W = 1.2, 6.0   # cable exit sticks out of the far end (24.0 mm overall); notch so it passes the tab plate
SPINE_T, CASE_GAP = 3.0, 0.3
X_CASE_BOT = SPINE_T / 2 + CASE_GAP                                   # +X servo case bottom
X_TAB0 = X_CASE_BOT + MG["tab_under"]                                 # tab underside (rests on the tab plate)
X_PL1 = X_TAB0; X_PL0 = X_PL1 - 3.0                                   # tab plate
XH = X_CASE_BOT + MG["horn_face"]                                     # horn outer face = horn-slot floor
SLOT_D, SLOT_W, SLOT_UP = 2.0, 7.4, 17.0                              # horn-arm slot in the lug inner face
LUG_T = 5.0
LUG_IN, LUG_OUT = XH - SLOT_D, XH - SLOT_D + LUG_T                     # 30.8 .. 35.8
LUG_R = 12.0
MG_Z1 = MG["shaft_off"]; MG_Z0 = MG_Z1 - MG["L"]                      # case span along Z
MG_ZC = (MG_Z0 + MG_Z1) / 2
BRK_R = 15.5             # bracket stays inside this radius above the axis
BRK_HY = 8.6
BRK_FL = (-27.5, -24.0)  # mounting flange z range (pitch frame)
BRK_FX, BRK_FY = 29.0, 11.0   # flange half-size: stays between the lugs so they can swing past it
AX_CLEAR = 18.0          # housing bottom to pitch axis
Z_AXIS = H_BOT - AX_CLEAR                       # -50.5
SHOULDER_Z = (-10.0, -3.0)  # ledge tying the lugs to the deck, under the finger carriages (top chamfered 45 deg)
KN_Z0 = -2.5                # finger carriage underside (0.5 mm above the ledge)


# ------------------------------------------------------------------ helpers
def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])

def cyl_z(r, z0, z1, x=0, y=0, seg=SEG):
    return Manifold.cylinder(z1 - z0, r, circular_segments=seg).translate([x, y, z0])

def cyl_x(r, x0, x1, y=0, z=0, seg=SEG):
    return Manifold.cylinder(x1 - x0, r, circular_segments=seg).rotate([0, 90, 0]).translate([x0, y, z])

def cyl_y(r, y0, y1, x=0, z=0, seg=SEG):
    return Manifold.cylinder(y1 - y0, r, circular_segments=seg).rotate([-90, 0, 0]).translate([x, y0, z])

def sphere(r, c, seg=SEG):
    return Manifold.sphere(r, circular_segments=seg).translate(list(c))

def union(parts):
    parts = [p for p in parts if p is not None]
    return Manifold.batch_boolean(parts, manifold3d_OpType.Add) if len(parts) > 1 else parts[0]


def yz_profile_x(cs, x0, x1):
    """Extrude a CrossSection drawn in (y, z) along +X from x0 to x1."""
    m = cs.extrude(x1 - x0)                       # (u, v, w) = (y, z, x)
    return m.transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], dtype=float))

def hex_nut_pocket_z(af, depth, x, y, z0):
    r = af / math.sqrt(3)
    cs = CrossSection([[(r * math.cos(math.radians(60 * i)), r * math.sin(math.radians(60 * i))) for i in range(6)]])
    return cs.extrude(depth).translate([x, y, z0])


# ------------------------------------------------------------------ gear geometry
def rack_tooth_poly(xc, s, add, ded, ref, sgn, body=0.0):
    """Trapezoid tooth centred at x=xc. Reference line y=ref. Tip toward ref+sgn*add."""
    t = math.tan(PA)
    yt, yr = ref + sgn * add, ref - sgn * (ded + body)
    ht, hr = s / 2 - add * t, s / 2 + ded * t
    pts = [(xc - hr, yr), (xc + hr, yr), (xc + ht, yt), (xc - ht, yt)]
    return pts if sgn > 0 else pts[::-1]

def pinion_cs():
    """Generate the pinion outline by rolling the rack cutter around a blank."""
    blank = CrossSection.circle(R_TIP, 180)
    s_cut = PITCH / 2 + BL / 2
    cutters = []
    for phi in np.linspace(-1.25, 1.25, 241):
        teeth = []
        for k in range(-5, 6):
            pts = rack_tooth_poly(k * PITCH + PITCH / 2, s_cut, 1.25 * M, 2 * M, -A_RACK, +1)
            teeth.append(CrossSection([pts]))
        c = CrossSection.batch_boolean(teeth, manifold3d_OpType.Add)
        c = c.translate([R_P * phi, 0]).rotate(math.degrees(-phi))
        cutters.append(c)
    cut = CrossSection.batch_boolean(cutters, manifold3d_OpType.Add)
    g = blank - cut
    # keep the generated tooth at -90 deg and pattern it
    w = math.pi / ZT
    wedge = CrossSection([[(0, 0)] + [(30 * math.cos(-math.pi / 2 + a), 30 * math.sin(-math.pi / 2 + a))
                                       for a in np.linspace(-w, w, 9)]])
    tooth = g ^ wedge
    out = CrossSection.batch_boolean([tooth.rotate(360.0 / ZT * i) for i in range(ZT)], manifold3d_OpType.Add)
    return out + CrossSection.circle(R_ROOT + 0.05, 96)

def pinion():
    g = pinion_cs().extrude(GEAR_Z1 - GEAR_Z0).translate([0, 0, GEAR_Z0])
    fl = cyl_z(FL_D / 2, FL_Z0, GEAR_Z0 + 0.01)
    p = g + fl
    # cross-horn recess (from the bottom) + hub recess + screw access from the top
    arms = [box(-HORN_ARM_R, HORN_ARM_R, -HORN_ARM_W / 2, HORN_ARM_W / 2, FL_Z0 - 1, FL_Z0 + HORN_REC),
            box(-HORN_ARM_W / 2, HORN_ARM_W / 2, -HORN_ARM_R, HORN_ARM_R, FL_Z0 - 1, FL_Z0 + HORN_REC),
            cyl_z(4.2, FL_Z0 - 1, FL_Z0 + HORN_REC),
            cyl_z(SCREW_ACCESS_D / 2, FL_Z0 - 1, GEAR_Z1 + 1)]
    return p - union(arms)

def pinion_angle(xf):
    """CCW pinion rotation (deg) for finger position xf (CCW opens)."""
    return math.degrees((xf - XF_REF) / R_P)

def rack_L():
    """Rack for the -X finger, in the +Y lane, modelled at the closed position (xf = XF_CLOSED).
    Teeth face -Y. The -X end goes into the finger foot."""
    x_end_in = (H_HX - H_END_T) - 0.5                  # free end inside the housing (stop at the end wall)
    x_end_out = -(XF_CLOSED + CARR_OFF + SOCKET_D) + 0.2
    x_teeth0 = -8.0
    bar = box(x_end_out, x_end_in, RACK_Y0 + 1.25 * M + M, RACK_Y1, 0, RACK_H)   # backbone behind the roots
    plain = box(x_end_out, x_teeth0, RACK_Y0, RACK_Y1, 0, RACK_H)
    s = PITCH / 2 - BL / 2
    teeth = []
    k0 = math.floor((x_teeth0 - PITCH / 2) / PITCH) - 1
    k1 = math.ceil((x_end_in - PITCH / 2) / PITCH) + 1
    for k in range(k0, k1 + 1):
        xc = k * PITCH + PITCH / 2         # gap at x = 0 when xf = XF_REF (pinion tooth at +90 deg)
        teeth.append(CrossSection([rack_tooth_poly(xc, s, M, 1.25 * M + 0.01, A_RACK, -1)]))
    tcs = CrossSection.batch_boolean(teeth, manifold3d_OpType.Add)
    tcs = tcs ^ CrossSection.square([x_end_in - x_teeth0, 20]).translate([x_teeth0, 0])
    tm = tcs.extrude(RACK_H)
    r = bar + plain + tm
    # chamfer the free end top edge slightly and bolt holes in the foot section
    post_in = -(XF_CLOSED + CARR_OFF)
    for dx in BOLT_DX:
        r -= cyl_z(1.7, -1, RACK_H + 1, post_in - dx, (RACK_Y0 + RACK_Y1) / 2, 32)
    return r

def rack_R():
    return rack_L().rotate([0, 0, 180])


# ------------------------------------------------------------------ fingers
def xz_profile_y(cs, y0, y1):
    """Extrude a CrossSection drawn in (x, z) along Y from y0 to y1."""
    return cs.extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])

def finger_R():
    """+X finger at the closed position. Flat knurled grip face at x = XF_CLOSED facing -X."""
    xf = XF_CLOSED
    c = xf + CARR_OFF                          # knuckle inner face
    xo = c + FOOT_L                            # outer edge at the root
    z_tip = Z_BALL + JAW_HH
    # tapered plate (side profile in X-Z), like the reference: straight grip edge, tapered back, slanted tip
    prof = [(xf, Z_FIN0), (xo, Z_FIN0), (xo, 24.0), (xf + FIN_TIP_W, z_tip - 3.0), (xf + 2.0, z_tip), (xf, z_tip)]
    pcs = CrossSection([prof])
    plate = xz_profile_y(pcs, -FIN_T / 2, FIN_T / 2)
    # pocket from the -Y side leaves a channel: web on +Y (print bed), rim along the grip edge and the back
    pk = pcs.offset(-FIN_ORIM, JoinType.Miter) \
        ^ CrossSection.square([100, z_tip - 6.0 - (KN_Z1 + 2.5)]).translate([xf + FIN_RIM, KN_Z1 + 2.5])
    plate -= xz_profile_y(pk, -FIN_T / 2 - 1, FIN_T / 2 - FIN_WEB)
    def outer_x(z):
        if z <= 24: return xo
        return xo + (xf + FIN_TIP_W - xo) * (z - 24) / (z_tip - 3 - 24)
    for zh, rh in HOLES:
        x0, x1 = xf + FIN_RIM + 0.8, outer_x(zh + rh) - FIN_ORIM - 0.8
        rr = min(rh, (x1 - x0) / 2)
        plate -= cyl_y(rr, -FIN_T, FIN_T, (x0 + x1) / 2, zh, 40)
    # knurled grip face: crossed V-grooves leave 0.8 mm square lands at x = xf
    cut = []
    for zc in np.arange(Z_FIN0 + 3.0, z_tip - 4.0, KNURL_P):
        cut.append(xz_profile_y(CrossSection([[(xf - 1.0, zc - 1.8), (xf + KNURL_D, zc), (xf - 1.0, zc + 1.8)]]),
                                -FIN_T, FIN_T))
    for yc in np.arange(-FIN_T / 2 + 1.2, FIN_T / 2 - 1.0, KNURL_P):
        cs = CrossSection([[(xf - 1.0, yc - 1.8), (xf + KNURL_D, yc), (xf - 1.0, yc + 1.8)]])
        cut.append(cs.extrude(z_tip - 4.0 - Z_FIN0 - 1.5).translate([0, 0, Z_FIN0 + 1.5]))
    plate -= union(cut) ^ box(xf - 2, xf + KNURL_D + 0.01, -FIN_T, FIN_T, Z_FIN0 + 1.5, z_tip - 4.0)
    # triangular hook at the tip: reaches under the ball's far side so it can't slide out past the tips
    hook = [(xf + 1.0, HOOK_ZA), (xf + 1.0, z_tip), (xf - HOOK_D, z_tip), (xf - HOOK_D, z_tip - HOOK_TIP_T)]
    plate += xz_profile_y(CrossSection([hook]), -FIN_T / 2, FIN_T / 2)
    # knuckle / carriage block that takes the rack (rack R runs in the -Y lane)
    knuckle = box(c, xo, KN_Y0, FIN_T / 2, KN_Z0, KN_Z1)
    f = plate + knuckle
    # hollow the part of the knuckle beside the socket (open at the bottom, 2.5 mm web on +Y)
    f -= box(c + 2.0, xo - 2.0, -RACK_Y0 + 2.3, FIN_T / 2 - FIN_WEB, KN_Z0 - 0.1, KN_Z1 - 3.0)
    f -= box(c - 1, c + SOCKET_D, -RACK_Y1 - 0.2, -RACK_Y0 + 0.2, -0.2, RACK_H + 0.2)
    # 2 x M3x16 from below through knuckle + rack, nuts slid in from the -Y face
    yb = -(RACK_Y0 + RACK_Y1) / 2
    for dx in BOLT_DX:
        f -= cyl_z(1.7, -5, KN_Z1 - 0.5, c + dx, yb, 32)
        f -= box(c + dx - 2.95, c + dx + 2.95, KN_Y0 - 1, yb + 3.2, 9.4, 12.0)
    return f

def finger_L():
    return finger_R().rotate([0, 0, 180])

def at_xf(m, xf, side):
    """Move a part modelled at XF_CLOSED to finger position xf. side=+1 for the +X finger."""
    return m.translate([side * (xf - XF_CLOSED), 0, 0])


# ------------------------------------------------------------------ housing
def lug_cs():
    top = CrossSection.square([2 * H_HY, SHOULDER_Z[1] - H_BOT]).translate([-H_HY, H_BOT - Z_AXIS])
    return CrossSection.batch_hull([top, CrossSection.circle(LUG_R, SEG)])   # (y, z - Z_AXIS)

def housing():
    xo, yo = H_HX, H_HY
    xi = H_HX - H_END_T
    outer = box(-xo, xo, -yo, yo, H_BOT, Z_COVER0)
    h = outer - box(-xi, xi, -LANE_OUT, LANE_OUT, H_BOT - 1, -DECK_T)      # servo bay, open at the bottom
    h -= box(-xi, xi, -LANE_OUT, LANE_OUT, 0, Z_COVER0 + 1)                  # rack channel
    # lane exits: +Y lane open at -X end, -Y lane open at +X end
    h -= box(-xo - 1, -xi + 0.01, LANE_IN, LANE_OUT, 0, Z_COVER0 + 1)
    h -= box(xi - 0.01, xo + 1, -LANE_OUT, -LANE_IN, 0, Z_COVER0 + 1)
    # centre divider keeps both racks straight: two 2 mm rails + a boss for the cover screw
    for s in (-1, 1):
        lo, hi = sorted((s * (R_TIP + 1.6), s * xi))
        for y0, y1 in ((-LANE_IN, -LANE_IN + 2.0), (LANE_IN - 2.0, LANE_IN)):
            h += box(lo, hi, y0, y1, -0.01, Z_COVER0)
        h += cyl_z(3.5, -0.01, Z_COVER0, s * COVER_SCREW_X, 0, 32)
        # deck window inside the divider (keeps a strip under the boss)
        h -= box(lo + (2.0 if s > 0 else 0.0), hi - (0.0 if s > 0 else 2.0), -LANE_IN + 2.0, LANE_IN - 2.0, -DECK_T - 1, 0.01) - \
            box(s * COVER_SCREW_X - 4.5, s * COVER_SCREW_X + 4.5, -LANE_IN, LANE_IN, -DECK_T - 2, 1)
    # pinion flange opening
    h -= cyl_z(DECK_HOLE_D / 2, -DECK_T - 1, 1)
    # SG90 tab beams (from deck underside down to tab top) with M2 pilot holes
    tab_half = (SG["tab_span"] - SG["L"]) / 2
    # -X beam sits under the flange opening, so it spans wall to wall; +X beam hangs from the deck only
    h += box(SG_X0 - tab_half - 1.0, SG_X0 - 0.3, -LANE_OUT - 0.01, LANE_OUT + 0.01, SG_TAB_TOP, -DECK_T + 0.01)
    h += box(SG_X1 + 0.3, SG_X1 + tab_half + 1.0, -7.0, 7.0, SG_TAB_TOP, -DECK_T + 0.01)
    h -= cyl_z(DECK_HOLE_D / 2, FL_Z0 - 0.5, 1)          # keep 0.5 mm under the pinion flange / horn
    for hx in (SG_XC - SG["hole_sp"] / 2, SG_XC + SG["hole_sp"] / 2):
        h -= cyl_z(0.9, SG_TAB_TOP - 1, SG_TAB_TOP + 7, hx, 0, 24)
    # cover screw pilots (M3 self-tapping, 2.6 mm) in the divider bosses
    for sx in (-1, 1):
        h -= cyl_z(1.3, Z_COVER0 - 8, Z_COVER0 + 1, sx * COVER_SCREW_X, 0, 24)
    # diamond (45 deg+) truss windows in both servo-bay side walls: print without supports either way up
    zc, hh, hw = -21.0, 8.5, 6.5
    dia = CrossSection([[(0, -hh), (hw, 0), (0, hh), (-hw, 0)]])
    for xc in (-16.0, 0.0, 16.0):
        win = dia.translate([xc, zc]).extrude(2 * H_HY + 2).rotate([90, 0, 0]).translate([0, H_HY + 1, 0])
        h -= win
    # wire exit notch for the SG90 cable (+Y side wall, bottom edge)
    h -= box(10, 20, LANE_OUT - 1, H_HY + 1, H_BOT - 1, H_BOT + 6)
    # pitch lugs = the servo-bay end walls, pushed out to the MG90S horn faces
    xi = H_HX - H_END_T
    for sx in (-1, 1):
        lo, hi = sorted((sx * (xi - 0.01), sx * (H_HX + 0.01)))
        h -= box(lo, hi, -LANE_OUT, LANE_OUT, H_BOT - 1, SHOULDER_Z[0])          # old bay end wall
        lo, hi = sorted((sx * xi, sx * LUG_OUT))
        h += box(lo, hi, -H_HY, H_HY, SHOULDER_Z[0], SHOULDER_Z[1])              # ledge
        for y0, y1 in ((-H_HY, -LANE_OUT), (LANE_OUT, H_HY)):                     # side walls run out to the lug
            h += box(lo, hi, y0, y1, H_BOT, SHOULDER_Z[1])
        lo, hi = sorted((sx * LUG_IN, sx * LUG_OUT))
        h += yz_profile_x(lug_cs(), lo, hi).translate([0, 0, Z_AXIS])
        # horn-arm slot, open at the bottom so the lug slides down onto a horn already on the servo
        lo, hi = sorted((sx * (LUG_IN - 1), sx * XH))
        h -= box(lo, hi, -SLOT_W / 2, SLOT_W / 2, Z_AXIS - LUG_R - 1, Z_AXIS + SLOT_UP)
        lo, hi = sorted((sx * (LUG_IN - 1), sx * (LUG_OUT + 1)))
        h -= cyl_x(2.8, lo, hi, 0, Z_AXIS, 32)                                    # horn screw access
        for dz in (8.0, 11.0, 14.0, -8.0, -10.5):
            h -= cyl_x(1.15, lo, hi, 0, Z_AXIS + dz, 16)                         # M2 screws into the horn arm holes
        # 45 deg chamfer on everything outboard of the channel end wall: the housing prints upside down,
        # so this face would otherwise be a 4 mm flat overhang
        ch = CrossSection([[(H_HX, SHOULDER_Z[1]), (H_HX + 20, SHOULDER_Z[1] - 20), (H_HX + 20, 30), (H_HX, 30)]])
        ch = xz_profile_y(ch, -H_HY - 1, H_HY + 1)
        h -= ch if sx > 0 else ch.mirror([1, 0, 0])
    return h

def cover():
    c = box(-H_HX, H_HX, -H_HY, H_HY, Z_COVER0, Z_COVER0 + COVER_T)
    c -= cyl_z(3.5, Z_COVER0 - 1, Z_COVER0 + COVER_T + 1)
    for sx in (-1, 1):
        x = sx * COVER_SCREW_X
        c -= cyl_z(1.7, Z_COVER0 - 1, Z_COVER0 + COVER_T + 1, x, 0, 24)
        c -= Manifold.cylinder(1.7, 1.7, 3.4, circular_segments=24).translate([x, 0, Z_COVER0 + COVER_T - 1.69])
    return c


# ------------------------------------------------------------------ pitch bracket (pitch frame: z relative to axis)
def bracket_local():
    """Holds two MG90S back to back (pitch frame)."""
    clip = cyl_x(BRK_R, -60, 60, 0, 0) + box(-60, 60, -60, 60, -60, 0)
    z0 = BRK_FL[1]
    parts = [box(-SPINE_T / 2, SPINE_T / 2, -BRK_HY, BRK_HY, z0 - 0.01, MG_Z1 + 2.0)]          # spine
    for sx in (-1, 1):
        lo, hi = sorted((sx * X_PL0, sx * X_PL1))
        pl = box(lo, hi, -BRK_HY, BRK_HY, z0 - 0.01, 20)
        pl -= box(lo - 1, hi + 1, -MG["W"] / 2 - 0.25, MG["W"] / 2 + 0.25, MG_Z0 - 0.25, MG_Z1 + 0.25)
        pl -= box(lo - 1, hi + 1, -CABLE_W / 2, CABLE_W / 2, MG_Z0 - CABLE_STUB - 0.3, MG_Z0)   # cable-exit notch
        for zh in (MG_ZC - MG["hole_sp"] / 2, MG_ZC + MG["hole_sp"] / 2):
            pl -= cyl_x(0.85, lo - 1, hi + 1, 0, zh, 16)                                    # M2 tab screws (pilot 1.7)
        parts.append(pl)
        rlo, rhi = sorted((0.0, sx * X_PL1))
        for y0, y1 in ((-BRK_HY, -MG["W"] / 2 - 0.3), (MG["W"] / 2 + 0.3, BRK_HY)):
            parts.append(box(rlo, rhi, y0, y1, z0 - 0.01, 2.0))                               # rails
        glo, ghi = sorted((sx * X_PL1, sx * (BRK_FX - 1)))
        g_top = MG_Z0 - (MG["tab_span"] - MG["L"]) / 2 - 0.5                                   # stay under the tab tip
        parts.append(Manifold.hull(box(lo, hi, -BRK_HY, BRK_HY, z0 - 0.01, g_top) + box(glo, ghi, -BRK_HY, BRK_HY, z0 - 0.01, z0 + 0.1)))
    parts.append(box(-BRK_FX, BRK_FX, -BRK_FY, BRK_FY, BRK_FL[0], z0))                         # flange
    b = union(parts) ^ clip
    rw = CrossSection([[(0, -7.0), (5.0, 0), (0, 7.0), (-5.0, 0)]])
    for sx in (-1, 1):
        b -= rw.translate([sx * (X_PL0 / 2 + SPINE_T / 4), -11.0]).extrude(2 * BRK_HY + 2).rotate([90, 0, 0]).translate([0, BRK_HY + 1, 0])
        for y in (-7.0, 7.0):
            b -= cyl_z(1.7, BRK_FL[0] - 1, 0, sx * 24.0, y, 24)                               # 4 x M3 mount
        lo, hi = sorted((sx * 2.5, sx * 10.0))
        b -= box(lo, hi, -4.0, 4.0, BRK_FL[0] - 1, z0 + 0.5)                                  # cable slots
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
                bx(X_CASE_BOT + 1.0, X_CASE_BOT + 5.0, -2.0, 2.0, MG_Z0 - CABLE_STUB, MG_Z0 + 0.1),  # cable exit
                cx(5.5, X_CASE_BOT + MG["case_h"] - 0.1, X_CASE_BOT + MG["dome_h"], 0, 0, 32),
                cx(2.4, X_CASE_BOT + MG["dome_h"] - 0.1, XH - 4.5, 0, 0, 24)]
    return union(out)

def mg_horns_local():
    """MG90S double-arm horns, arms vertical at pitch 0 (they ride in the lug slots)."""
    out = []
    for sx in (-1, 1):
        lo, hi = sorted((sx * (XH - 1.8), sx * XH))
        hlo, hhi = sorted((sx * (XH - 4.5), sx * (XH - 1.8)))
        out += [box(lo, hi, -2.8, 2.8, -15.5, 15.5), cyl_x(3.5, hlo, hhi, 0, 0, 24), cyl_x(3.5, lo, hi, 0, 0, 24)]
    return union(out)

def to_gripper(m):
    """Pitch-frame part -> gripper frame (pitch angle 0)."""
    return m.translate([0, 0, Z_AXIS])

def pitch_rot(m, deg):
    """Rotate a gripper-frame part about the pitch axis."""
    return m.translate([0, 0, -Z_AXIS]).rotate([deg, 0, 0]).translate([0, 0, Z_AXIS])


# ------------------------------------------------------------------ dummies
def sg90():
    body = box(SG_X0, SG_X1, -SG["W"] / 2, SG["W"] / 2, SG_BOT, SG_TOP)
    th = (SG["tab_span"] - SG["L"]) / 2
    tabs = box(SG_X0 - th, SG_X1 + th, -SG["W"] / 2, SG["W"] / 2, SG_TAB_TOP - SG["tab_t"], SG_TAB_TOP)
    dome = cyl_z(5.9, SG_TOP - 0.01, SG_TOP + 2.0, 0, 0, 32)
    spline = cyl_z(2.4, SG_TOP + 2.0, FL_Z0 + 0.5, 0, 0, 24)
    return body + tabs + dome + spline

def sg_horn():
    arms = box(-HORN_ARM_R + 0.5, HORN_ARM_R - 0.5, -2.6, 2.6, FL_Z0, FL_Z0 + 1.6) + \
        box(-2.6, 2.6, -HORN_ARM_R + 0.5, HORN_ARM_R - 0.5, FL_Z0, FL_Z0 + 1.6)
    return arms + cyl_z(3.6, FL_Z0 - 2.4, FL_Z0 + 1.6, 0, 0, 24)

def ball(xc=0.0, zc=Z_BALL):
    return sphere(BALL_R, (xc, 0, zc), SEG)


def assembly(xf, pitch_deg=0.0, with_ball=True, ball_z=Z_BALL):
    """Dict name -> (manifold in gripper frame, colour)."""
    pa = pinion_angle(xf)
    parts = {
        "housing": (housing(), "#e8e8e8"),
        "cover": (cover(), "#d8d8d8"),
        "pinion": (pinion().rotate([0, 0, pa]), "#3e8e41"),
        "rack_L": (at_xf(rack_L(), xf, -1), "#2f7a33"),
        "rack_R": (at_xf(rack_R(), xf, +1), "#2f7a33"),
        "finger_L": (at_xf(finger_L(), xf, -1), "#4caf50"),
        "finger_R": (at_xf(finger_R(), xf, +1), "#4caf50"),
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
