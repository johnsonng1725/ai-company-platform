"""Printable 1:3.64 durian robot v5.3 parts (mm). Run: python build_small.py <out_dir>"""
import sys, os, json
import numpy as np
from dsmall import *

# ================================================================== solved layout
# Gripper: jaw servo above the jaws, pitch axis 12 mm ahead of / 6 mm above the lip (pivot_solve.py)
YP, ZP = -1.5, 28.0                       # pitch axis in the gripper module frame
PIVOT_B = (B_D + 12.0, B_LIP + 6.0)       # (u, v) in bucket frame
CURL_B = (14.0, 24.0)                     # curl axis in bucket frame (on the side walls)
STRAIGHT_U = 35.0                         # rear straight section of the bucket (gate drive lives beside it)
D_DROP = 94.0                             # lower arm pin -> curl axis (vertical, coupler stays vertical)
UP_PIN = 0.12 * S * 1000                  # 33: upper link pin above the lower pin
GATE_L = 120.0
GATE_W = 2 * (B_RHW - B_T) - 1.0          # 86.5
GATE_HINGE = (0.0, 5.5)
GATE_HUB_X = (-50.5, -46.95)             # gate hub (horn interface) just outside the right wall
HOP_HINGE = (-110.0, 140.0)               # (Y, Z) hopper hinge = MG996R shaft axis
SYR_X = 98.0                              # syringe centre planes |X|

def bucket_hw(u):
    return B_RHW if u <= STRAIGHT_U else B_RHW + (B_FHW - B_RHW) * (u - STRAIGHT_U) / (B_D - STRAIGHT_U)

def bucket_plan(inset=0.0):
    return [(-(B_RHW - inset), 0.0 + inset), (B_RHW - inset, 0.0 + inset), (B_RHW - inset, STRAIGHT_U),
            (B_FHW - inset, B_D - inset), (-(B_FHW - inset), B_D - inset), (-(B_RHW - inset), STRAIGHT_U)]

def plan_extrude(pts, z0, z1):
    """2D (X, u) polygon extruded along v (bucket frame: u -> Y, v -> Z)."""
    return cs_of(pts).extrude(z1 - z0).translate([0, 0, z0])

# ================================================================== SG90 / MG90S / MG996R models (reference)
def sg90_along_x(shaft_x, y, z, toward, long_back=True):
    """SG90 with its output shaft along X (pointing `toward` = +1/-1), shaft axis at (y, z).
    Returns (body manifold, top-face x). Long side runs to -Y (long_back) or +Y."""
    top = shaft_x - toward * 4.0                       # shaft sticks 4 mm out of the top face
    bot = top - toward * 22.7
    x0, x1 = sorted([top, bot])
    ly0, ly1 = (y - 16.8, y + 6.0) if long_back else (y - 6.0, y + 16.8)
    body = box(x0, x1, ly0, ly1, z - 6.3, z + 6.3)
    tab_x = top - toward * 4.7
    tx0, tx1 = sorted([tab_x, tab_x - toward * 2.5])
    tabs = box(tx0, tx1, (ly0 + ly1) / 2 - 16.2, (ly0 + ly1) / 2 + 16.2, z - 6.3, z + 6.3)
    shaft = cyl_x(2.4, min(top, shaft_x), max(top, shaft_x), y, z, 24)
    return body + tabs + shaft, top, (ly0 + ly1) / 2

def sg90_tab_holes(top, cy, z, toward, along="y"):
    hx = top - toward * 4.7
    return [(hx, cy - 13.9, z), (hx, cy + 13.9, z)]

# ================================================================== GRIPPER: snap cup + fixed ejector fin (snapcup.py)
import snapcup as SC
FIN2D, FIN_FOOT = SC.build_fin_2d(PIVOT_B)
EJECT = SC.follower(FIN2D)                 # [(pitch deg, ball travel out of the cup mm)]
snap_cup = SC.build_cup(FIN2D)
ejector_fin = SC.build_fin_3d(FIN2D, FIN_FOOT, PIVOT_B)     # bucket frame, bolted to the front wall
PITCH_MIN, PITCH_MAX, PITCH_EJECT = SC.TH_MIN, SC.TH_E, SC.TH_S

def eject_s(th2):
    t, s = zip(*EJECT)
    return float(np.interp(th2, t, s))

def ball_in_cup(th2):
    """Ball (pitch frame), pushed out by the fin as the cup pitches past ~76 deg."""
    c = SC.C0 + [eject_s(th2), 0.0]
    return Manifold.sphere(BALL_R, 64).translate([0, float(c[0]), float(c[1])])

def gripper_to_bucket(m, th2):
    """Pitch frame -> bucket frame at pitch th2 (deg; 0 = cup opening forward, + = up/back)."""
    return SC.to_bucket(m, th2, PIVOT_B)

# ================================================================== BUCKET (bucket frame: X, u -> Y, v -> Z)
def build_bucket():
    floor = plan_extrude(bucket_plan(), 0, B_T)
    walls_out = plan_extrude(bucket_plan(), 0, B_WALL)
    walls_in = plan_extrude(bucket_plan(B_T), B_T, B_WALL + 1)
    shell = walls_out - walls_in
    # open the rear (gate) and cut the front wall down to the lip
    shell = shell - box(-(B_RHW - B_T), B_RHW - B_T, -1, B_T + 0.01, B_T, B_WALL + 1)
    shell = shell - box(-B_FHW - 1, B_FHW + 1, B_D - B_T - 0.01, B_D + 1, B_LIP, B_WALL + 1)
    b = shell + floor
    # gate hinge bosses on the wall rear ends (left: M3 hinge bolt, right: 5 mm gate pin bearing)
    for sx in (-1, 1):
        x0, x1 = sorted([sx * (B_RHW - B_T), sx * B_RHW])
        b = b + cyl_x(4.5, x0, x1, GATE_HINGE[0], GATE_HINGE[1])
    b = b - cyl_x(2.7, -B_RHW - 1, -B_RHW + B_T + 1, GATE_HINGE[0], GATE_HINGE[1], 24)
    b = b - cyl_x(M3, B_RHW - B_T - 1, B_RHW + 1, GATE_HINGE[0], GATE_HINGE[1], 24)
    b = b - cyl_x(4.7, -GATE_W / 2 - 0.5, GATE_W / 2 + 0.5, GATE_HINGE[0], GATE_HINGE[1])          # floor notch for the gate's hinge barrel
    # curl ears: left carries the SG90 horn, right the M3 pivot bolt
    cu, cv = CURL_B
    ear_L = box(B_RHW - 1, 76.3, cu - 7, cu + 7, cv - 7, cv + 7) + cyl_x(7, B_RHW - 1, 76.3, cu, cv)
    ear_L = ear_L - (cyl_x(3.9, 73.7, 77, cu, cv) + box(73.5, 77, cu - 10.5, cu + 10.5, cv - 2.9, cv + 2.9)
                     + box(73.5, 77, cu - 2.9, cu + 2.9, cv - 10.5, cv + 10.5))
    for dy, dz in [(8, 0), (-8, 0), (0, 8), (0, -8)]:
        ear_L = ear_L - cyl_x(0.75, 69, 77, cu + dy, cv + dz, 16)
    ear_L = ear_L - cyl_x(1.25, B_RHW, 77, cu, cv, 16)
    ear_R = box(-79.5, -(B_RHW - 1), cu - 7, cu + 7, cv - 7, cv + 7) + cyl_x(7, -79.5, -(B_RHW - 1), cu, cv)
    ear_R = ear_R - cyl_x(M3, -80, -B_RHW + 0.5, cu, cv, 24)
    b = b + ear_L + ear_R
    # gate servo (SG90) on the right wall's outside, coaxial with the gate hinge, long side forward:
    # body u -6..16.8, v -0.8..11.8, x -50.5..-73.2; saddle underneath + two tab posts (screws along X)
    hu, hv = GATE_HINGE
    top = GATE_HUB_X[0]
    tab_x0 = top - 4.7 - 2.5
    s_top = hv - 7.0 - 0.6                                     # saddle top: below the hub's swing (r 7) with 0.6 mm
    b = b + box(-73.5, -B_RHW + 0.01, hu - 11.5, hu + 22.0, s_top - 2.6, s_top)                       # saddle
    b = b + box(-50.2, -B_RHW + 1.5, hu + 8.0, hu + 22.0, s_top - 2.6, 1.5)                          # web into the floor, ahead of the hub
    for du in (-13.9, 13.9):
        pu = hu + 5.4 + du
        post = box(tab_x0 - 3.0, tab_x0 + 0.01, pu - 2.6, pu + 2.6, s_top - 2.61, hv + 6.3)
        b = b + post - cyl_x(0.9, tab_x0 - 4, tab_x0 + 1, pu, hv, 16)
    # gripper cheeks: forward of the lip, carrying the pitch shaft at PIVOT_B
    pu, pv = PIVOT_B
    for sx in (-1, 1):
        x0, x1 = sorted([sx * 46.0, sx * 50.0])
        cheek = bar_yz((B_D - B_T, B_LIP - 8.0), (pu, pv), 7.0, x0, x1) + box(x0, x1, B_D - B_T, B_D, B_LIP - 15, B_LIP)
        b = b + cheek
    b = b - cyl_x(M3, 45, 51, pu, pv, 24)                                     # idle side bolt
    b = b - cyl_x(6.2, -51, -45, pu, pv)                                      # drive side: SG90 shaft + horn hub pass
    # right cheek: solid plate around the pivot + SG90 cradle (body x -50..-72.7, long side up)
    b = b + box(-50, -46, pu - 9, pu + 9, pv - 8, pv + 18)
    b = b - cyl_x(6.2, -51, -45, pu, pv)
    for du in (-1, 1):
        u0, u1 = sorted([pu + du * 6.55, pu + du * 8.55])
        b = b + box(-71, -49.99, u0, u1, pv - 6.3, pv + 17.1)
    for hvv in (pv + 5.4 - 13.9, pv + 5.4 + 13.9):
        b = b + box(-60.5, -57.2, pu - 8.55, pu + 8.55, hvv - 2.6, hvv + 2.6) - cyl_x(0.9, -61, -56, pu, hvv, 16)
        b = b + box(-60.5, -49.99, pu + 6.55, pu + 8.55, hvv - 2.6, hvv + 2.6)
    return b

bucket = build_bucket() - SC.fin_bolt_holes(PIVOT_B, FIN_FOOT, B_D - B_T - 1.0, B_D + 1.0)   # 2 x M3 for the ejector fin
# pitch servo: shaft +X through the right cheek, long side up
pitch_servo = sg90_along_x(-46.0, 0, 0, +1, long_back=False)[0].rotate([90, 0, 0]).translate([0, PIVOT_B[0], PIVOT_B[1]])
gate_servo = sg90_along_x(GATE_HUB_X[0] + 4.0, GATE_HINGE[0], GATE_HINGE[1], +1, long_back=False)[0]

# ---- gate (chute) with integral pivot pins; closed = standing up from the hinge
def build_gate():
    """Backstop / chute, closed = standing up from the hinge, ball side = +u."""
    hu, hv = GATE_HINGE
    g = box(-GATE_W / 2, GATE_W / 2, hu - 1.6, hu + 1.6, hv, hv + GATE_L)                 # 3.2 mm plate
    for sx in (-1, 1):
        x0, x1 = sorted([sx * (GATE_W / 2 - 3.0), sx * GATE_W / 2])
        g = g + box(x0, x1, hu + 1.5, hu + 9, hv + 8, hv + GATE_L)                         # side rails
    g = g + cyl_x(4.2, -GATE_W / 2, GATE_W / 2, hu, hv)                                    # hinge barrel
    g = g + cyl_x(2.45, GATE_HUB_X[0] + 0.5, -GATE_W / 2 + 0.01, hu, hv, 32)               # right pin through wall + hub
    g = g - box(GATE_HUB_X[0], GATE_HUB_X[1] + 0.3, hu - 3, hu + 3, hv + 1.6, hv + 3)     # D-flat for the hub
    g = g - cyl_x(1.25, GATE_W / 2 - 8, GATE_W / 2 + 0.01, hu, hv, 16)                     # left: M3 hinge bolt (self-tap)
    g = g + cyl_x(3.0, -GATE_W / 2, GATE_W / 2, hu + 1.0, hv + GATE_L - 2.0)              # rounded roll-off lip
    return g

def build_gate_hub():
    """Fits the gate's D-flat pin outside the right wall; SG90 cross-horn recess on its outer face."""
    hu, hv = GATE_HINGE
    x0, x1 = GATE_HUB_X
    h = cyl_x(7.0, x0, x1, hu, hv)
    h = h - (cyl_x(2.55, x0 - 1, x1 + 1, hu, hv, 32) - box(x0 - 1, x1 + 1, hu - 3, hu + 3, hv + 1.75, hv + 3))
    h = h - (cyl_x(3.9, x0 - 0.5, x0 + 1.6, hu, hv) + box(x0 - 0.5, x0 + 1.6, hu - 10.5, hu + 10.5, hv - 2.9, hv + 2.9)
             + box(x0 - 0.5, x0 + 1.6, hu - 2.9, hu + 2.9, hv - 10.5, hv + 10.5))
    return h

gate = build_gate()

gate_hub = build_gate_hub()

def gate_parts_at(open_deg):
    """Gate + hub in bucket frame, gate opened open_deg (+ = top swings back)."""
    hu, hv = GATE_HINGE
    return rot_x_about(gate, open_deg, hu, hv), rot_x_about(gate_hub, open_deg, hu, hv)

# ================================================================== COUPLER (coupler frame: origin at the lower pin)
def build_coupler(side):
    s = side
    x0, x1 = sorted([s * 80.0, s * 88.0])
    p = bar_yz((0, -D_DROP), (0, UP_PIN + 12.0), 10.0, x0, x1)
    p = p + bar_yz((-20, -D_DROP), (10, -D_DROP), 12.0, x0, x1)               # widened foot around the curl axis
    for z in (0.0, UP_PIN):
        p = p - cyl_x(M4, x0 - 1, x1 + 1, 0, z, 24)
    # crossbar seat: two M3 pilot holes in the top face
    for y in (-5.0, 5.0):
        p = p - cyl_z(M3_TAP, UP_PIN + 10, UP_PIN + 23, s * 84.0, y, 16)
    if s > 0:   # left: SG90 curl servo window (body passes through, tabs bear on the outer face)
        p = p - box(x0 - 1, x1 + 1, -16.8 - 0.4, 6.0 + 0.4, -D_DROP - 6.3 - 0.4, -D_DROP + 6.3 + 0.4)
        for y in (-5.4 - 13.9, -5.4 + 13.9):
            p = p - cyl_x(0.9, x0 - 1, x1 + 1, y, -D_DROP, 16)
    else:       # right: M3 pivot bolt for the bucket ear
        p = p - cyl_x(M3, x0 - 1, x1 + 1, 0, -D_DROP, 24)
    return p

coupler_L, coupler_R = build_coupler(+1), build_coupler(-1)
curl_servo = sg90_along_x(76.3 + 1.0, 0, -D_DROP, -1, long_back=True)[0]     # shaft points -X into the bucket ear

# ---- camera crossbar + ESP32-CAM housing (coupler frame)
CB_Z0 = UP_PIN + 22.0
CAM_X = -20.0                             # camera sits left of centre: clear view past the jaw servo
def build_crossbar():
    c = box(-92, 92, -8, 8, CB_Z0, CB_Z0 + 6)
    for sx in (-1, 1):
        for y in (-5.0, 5.0):
            c = c - cyl_z(M3, CB_Z0 - 1, CB_Z0 + 7, sx * 84.0, y, 16)
    # centre tilt lug (forward face) with pivot hole + arc slot
    lug = box(-14, -10, 2, 20, CB_Z0 - 10, CB_Z0 + 6) + box(10, 14, 2, 20, CB_Z0 - 10, CB_Z0 + 6)
    c = c + lug.translate([CAM_X, 0, 0]) - cyl_x(M3, CAM_X - 15, CAM_X + 15, 14, CB_Z0 - 2, 16)
    return c

CAM_TILT = 55.0
def build_cam_housing():
    """ESP32-CAM cradle (board 27 x 40.5 x 4.5, lens on the front face). Local: board face = -Y? built facing +Y."""
    h = box(-17, 17, -6, 0, -25, 25)                                  # back plate
    h = h + box(-17, -15, 0, 6, -25, 25) + box(15, 17, 0, 6, -25, 25)   # side rails
    h = h + box(-17, 17, 0, 6, -25, -22)                              # bottom ledge
    h = h + box(-17, -13.5, 6, 8, -25, 25) + box(13.5, 17, 6, 8, -25, 25)   # retaining lips
    h = h - box(-6, 6, -7, 1, -18, -8)                                # back vent / cable pass
    h = h + box(-9.5, -5.5, -14, -5.99, 18, 28) + box(5.5, 9.5, -14, -5.99, 18, 28)   # hinge ears
    h = h - cyl_x(M3, -10, 10, -10, 24, 16)
    return h

crossbar, cam_housing = build_crossbar(), build_cam_housing()
esp32cam = box(-13.5, 13.5, 0.2, 4.7, -20.25, 20.25) + cyl_y(4.5, 4.7, 9.7, 0, 9.0)   # board + lens (reference)

def cam_in_coupler():
    """Housing + board placed on the crossbar lugs, tilted CAM_TILT deg down."""
    pv = (14.0, CB_Z0 - 2.0)
    out = []
    for m in (cam_housing, esp32cam):
        m2 = m.translate([0, 10, -24])                     # housing hinge (-10, 24) -> origin
        m2 = rot_x_about(m2, -(90 - CAM_TILT) + 0.0, 0, 0)  # board normal from +Y tilt down
        out.append(m2.translate([CAM_X, pv[0], pv[1]]))
    return out

# ================================================================== BOOMS, LINKS, TOWERS (world, arm at 0 deg)
SYR = None   # filled by solve_syringe()
def solve_syringe():
    th = np.radians(np.arange(-15, 44.01, 0.5))
    best = None
    for a in np.arange(30, 121, 2.0):
        for c in np.arange(-12, 13, 2.0):
            tip = PIV[None] + a * np.c_[np.cos(th), np.sin(th)] + c * np.c_[np.sin(th), -np.cos(th)]
            for yb in np.arange(-150, 40, 2.0):
                for zb in np.arange(158, 205, 2.0):
                    L = np.hypot(tip[:, 0] - yb, tip[:, 1] - zb)
                    if L.min() < 97 or L.max() > 147 or np.any(np.diff(L) <= 0): continue
                    lev = min(abs((tip[i] - PIV)[0] * (tip[i] - [yb, zb])[1] - (tip[i] - PIV)[1] * (tip[i] - [yb, zb])[0]) / L[i] for i in (0, 30, len(th) - 1))
                    if best is None or lev > best[0]:
                        best = (lev, a, c, yb, zb, L.min(), L.max())
    return dict(lever=best[0], a=best[1], c=best[2], base=(best[3], best[4]), Lmin=best[5], Lmax=best[6])

def build_boom(side):
    s = side
    x0, x1 = sorted([s * 80.0, s * 88.0])
    p0, p1 = tuple(PIV), (PIV[0] + L_BOOM, PIV[1])
    b = bar_yz(p0, p1, 10.0, x0, x1) - cyl_x(M4, x0 - 1, x1 + 1, *p0, 24) - cyl_x(M4, x0 - 1, x1 + 1, *p1, 24)
    # syringe lug on the outer face
    a, c = SYR["a"], SYR["c"]
    lp = (PIV[0] + a, PIV[1] - c)
    lx0, lx1 = sorted([s * 88.0 - s * 0.01, s * 91.0])
    b = b + bar_yz((PIV[0] + a, PIV[1]), lp, 6.5, lx0, lx1) - cyl_x(M3, lx0 - 1, lx1 + 1, *lp, 16)
    return b

def build_link(side):
    s = side
    x0, x1 = sorted([s * 81.0, s * 87.0])
    p0, p1 = tuple(PIV_UP), (PIV_UP[0] + L_BOOM, PIV_UP[1])
    return bar_yz(p0, p1, 5.5, x0, x1) - cyl_x(M4, x0 - 1, x1 + 1, *p0, 24) - cyl_x(M4, x0 - 1, x1 + 1, *p1, 24)

def build_tower(side):
    s = side
    x0, x1 = sorted([s * 70.0, s * 78.0])
    y0, y1 = PIV[0] - 18, PIV[0] + 18
    t = box(x0, x1, y0, y1, DECK_TOP, PIV_UP[1] + 10)
    t = t + bar_yz((PIV[0], PIV[1]), (PIV_UP[0], PIV_UP[1]), 18.0, x0, x1)
    fx0, fx1 = sorted([s * 58.0, s * 78.0])
    t = t + box(fx0, fx1, y0 - 10, y1 + 10, DECK_TOP, DECK_TOP + 5)                       # foot flange
    t = t + yz_extrude([(y1, DECK_TOP + 5), (y1 + 10, DECK_TOP + 5), (y1, DECK_TOP + 60)], x0, x1)   # front gusset
    t = t + yz_extrude([(y0, DECK_TOP + 5), (y0 - 10, DECK_TOP + 5), (y0, DECK_TOP + 60)], x0, x1)   # rear gusset
    # pivot bolts: M4 through the tower; boom/link ride on the outside (x 80..88), 2 mm spacer washer
    for z in (PIV[1], PIV_UP[1]):
        t = t - cyl_x(M4, x0 - 1, x1 + 1, PIV[0], z, 24)
    for y in (y0 - 5, y1 + 5):
        for x in (s * 63.0,):
            t = t - cyl_z(M3, DECK_TOP - 1, DECK_TOP + 6, x, y, 16)
    return t

# ================================================================== SYRINGE (10 mL) clamps + reference model
SY_OD, SY_FL = 16.4, 30.0
def build_barrel_clamp():
    """Ring around the barrel near the nozzle end with two M3 trunnion bosses on the X axis. Local: axis = +Z."""
    c = cyl_z(SY_OD / 2 + 3.0, 0, 12, 0, 0) - cyl_z(SY_OD / 2 + 0.2, -1, 13, 0, 0)
    c = c - box(-1.2, 1.2, 0, 20, -1, 13)                                    # split for a zip tie / squeeze
    c = c + box(-13.5, -SY_OD / 2 - 1.0, -5, 5, 0, 12) + box(SY_OD / 2 + 1.0, 13.5, -5, 5, 0, 12)
    c = c - cyl_x(M3, -15, 15, 0, 6, 16)
    c = c - box(-3, 3, SY_OD / 2 + 1, SY_OD / 2 + 4, 3, 9)                    # zip-tie slot
    return c

def build_thumb_clip():
    """Cap over the 10 mL plunger thumb (Ø ~22 x 2 mm) with an M3 cross pin hole. Local: axis = +Z."""
    c = cyl_z(14.5, 0, 9, 0, 0) - cyl_z(11.4, 2.5, 5.0, 0, 0) - box(-11.4, 11.4, 0, 20, 2.5, 5.0) - box(-4.5, 4.5, -20, 0, -1, 5.0)
    c = c + box(-6, 6, -4, 4, 9, 19) - cyl_x(M3, -7, 7, 0, 14, 16)
    return c

def syringe_ref(L):
    """Barrel + plunger between the two pivots, along +Z, total eye-to-eye L (pivot at z=0 and z=L)."""
    return cyl_z(SY_OD / 2, -14, 66, 0, 0) + box(-SY_FL / 2, SY_FL / 2, -2, 2, 66, 68) + cyl_z(3.5, 66, L - 8, 0, 0) + cyl_z(11, L - 8, L - 6, 0, 0)

def place_between(m, p0, p1, x):
    """Place a +Z-axis part so z=0 sits at p0 and its axis points to p1 (YZ plane at X = x)."""
    d = np.array(p1) - np.array(p0)
    ang = np.degrees(np.arctan2(d[1], d[0]))      # angle from +Y
    return m.rotate([-(90 - ang), 0, 0]).translate([x, p0[0], p0[1]])

# ================================================================== HOPPER (hinge frame: origin on the hinge axis, Y fwd, Z up)
HOP_W, HOP_L, HOP_H, HOP_T = 0.46 * S * 1000, 0.84 * S * 1000, 0.36 * S * 1000, 2.6
HOP_Z0 = 0.05 * S * 1000 - HOP_T / 2           # floor bottom above the hinge axis (12.4)
HOP_Y0 = 0.0                                    # rear end on the hinge line (keeps the tilt sweep off the MG996R)
def build_hopper():
    w2 = HOP_W / 2
    outer = box(-w2, w2, HOP_Y0, HOP_Y0 + HOP_L, HOP_Z0, HOP_Z0 + HOP_H)
    inner = box(-w2 + HOP_T, w2 - HOP_T, HOP_Y0 + HOP_T, HOP_Y0 + HOP_L - HOP_T, HOP_Z0 + HOP_T, HOP_Z0 + HOP_H + 1)
    h = outer - inner
    # 4 mm chamfer on the rear-bottom edge: its swept path clears the MG996R and its cradle when tilting
    h = h - yz_extrude([(HOP_Y0 - 1, HOP_Z0 - 1), (HOP_Y0 + 5, HOP_Z0 - 1), (HOP_Y0 - 1, HOP_Z0 + 5)], -w2 - 1, w2 + 1)
    h = h + yz_extrude([(HOP_Y0 + HOP_T - 0.05, HOP_Z0 + HOP_T - 0.05), (HOP_Y0 + HOP_T + 6, HOP_Z0 + HOP_T - 0.05),
                        (HOP_Y0 + HOP_T - 0.05, HOP_Z0 + HOP_T + 6)], -w2 + HOP_T - 0.05, w2 - HOP_T + 0.05)     # inside corner wedge
    for sx in (-1, 1):                          # top rim rails
        x0, x1 = sorted([sx * (w2 - 4.5), sx * w2])
        h = h + box(x0, x1, HOP_Y0, HOP_Y0 + HOP_L, HOP_Z0 + HOP_H - 1, HOP_Z0 + HOP_H + 3)
    # rear hinge lugs at x = +/-(44..50): left takes the MG996R horn, right an M3 bolt
    for sx in (-1, 1):
        x0, x1 = sorted([sx * 44.0, sx * 50.0])
        h = h + bar_yz((0, 0), (8, HOP_Z0 + 1), 7.0, x0, x1)
    h = h - cyl_x(M3, -51, -43, 0, 0, 24)
    h = h - (cyl_x(5.5, 43, 46.5, 0, 0) + cyl_x(1.6, 43, 51, 0, 0, 16))   # MG996R round horn recess + screw
    for a in range(0, 360, 90):
        h = h - cyl_x(0.9, 43, 51, 7.5 * np.cos(np.radians(a)), 7.5 * np.sin(np.radians(a)), 12)
    return h

hopper = build_hopper()
def mg996r_ref():
    """MG996R lying on its side, shaft along +X at the hinge axis (hinge frame), body under the rear floor."""
    body = box(0, 37, -10.2, 30.5, -9.85, 9.85)
    tabs = box(27.5, 30, -17.1, 37.4, -9.85, 9.85)
    shaft = cyl_x(3, 37, 42, 0, 0, 24)
    return body + tabs + shaft

def build_hopper_servo_bracket():
    """Cradle that holds the MG996R by its tabs (hinge frame; bolted to the deck)."""
    z_deck = DECK_TOP - HOP_HINGE[1]                         # deck top in hinge frame (-10)
    br = box(25.5, 32, -24, 44.5, z_deck, 9.85)              # tab wall
    br = br - box(25, 32.5, -10.6, 30.9, -10.3, 10.3)        # body window
    for y in (-14.3, 34.6):
        for z in (-5.0, 5.0):
            br = br - cyl_x(M3_TAP, 24, 33, y, z, 16)
    br = br + box(-2, 37, -24, 44.5, z_deck, z_deck + 3)     # base plate
    for y in (-18, 38):
        br = br - cyl_z(M3, z_deck - 1, z_deck + 4, 10, y, 16)
    return br

def build_hopper_hinge_R():
    z_deck = DECK_TOP - HOP_HINGE[1]
    br = bar_yz((0, z_deck), (0, 0), 8.0, -57, -51) + box(-64, -51.0, -12, 12, z_deck, z_deck + 4)
    br = br - cyl_x(M3, -58, -50, 0, 0, 16)
    for y in (-7, 7):
        br = br - cyl_z(M3, z_deck - 1, z_deck + 5, -60.5, y, 16)
    return br

hop_servo_bracket, hop_hinge_R = build_hopper_servo_bracket(), build_hopper_hinge_R()

# ================================================================== DECK (world), split in two halves with a lap joint
def build_deck():
    d = box(-DECK_HW, DECK_HW, -DECK_HL, DECK_HL, KIT_H, DECK_TOP)
    # side tabs for the syringe base posts
    yb, zb = SYR["base"]
    for sx in (-1, 1):
        x0, x1 = sorted([sx * (DECK_HW - 1), sx * (SYR_X + 12)])
        d = d + box(x0, x1, yb - 16, yb + 16, KIT_H, DECK_TOP)
        for ex in (SYR_X - 13.5, SYR_X + 10.5):                       # clevis ears either side of the syringe
            e0, e1 = sorted([sx * ex, sx * (ex + 3)])
            d = d + bar_yz((yb, DECK_TOP), (yb, zb), 6.0, e0, e1) + box(e0, e1, yb - 6, yb + 6, KIT_H, DECK_TOP + 0.5)
        d = d - cyl_x(M3, sx * SYR_X - 16, sx * SYR_X + 16, yb, zb, 16)
    # hopper front rest posts (hopper floor bottom at hinge Z + HOP_Z0)
    for sx in (-1, 1):
        d = d + cyl_z(5, DECK_TOP - 0.01, HOP_HINGE[1] + HOP_Z0 - 0.4, sx * 40, 90, 32)
    # mounting slots to the kit top plate (align with its holes; M3)
    for x in (-60, -30, 30, 60):
        for y0, y1 in ((-120, -40), (40, 120)):
            d = d - (Manifold.hull(cyl_z(M3, KIT_H - 1, DECK_TOP + 1, x, y0, 16) + cyl_z(M3, KIT_H - 1, DECK_TOP + 1, x, y1, 16)))
    d = d - cyl_z(10, KIT_H - 1, DECK_TOP + 1, 0, 0)                     # cable pass to the kit body
    # tower bolt holes + hopper bracket holes
    for sx in (-1, 1):
        for y in (PIV[0] - 23, PIV[0] + 23):
            d = d - cyl_z(M3, KIT_H - 1, DECK_TOP + 1, sx * 63, y, 16)
    hy, hz = HOP_HINGE
    for y in (-18, 38):
        d = d - cyl_z(M3, KIT_H - 1, DECK_TOP + 1, 10, hy + y, 16)
    for y in (-7, 7):
        d = d - cyl_z(M3, KIT_H - 1, DECK_TOP + 1, -60.5, hy + y, 16)
    return d

SPLIT_Y = 45.0
def split_deck(d):
    mid = (KIT_H + DECK_TOP) / 2
    big = 400
    j0, j1 = SPLIT_Y - 20, SPLIT_Y + 20                 # lap joint band (clear of the syringe posts)
    front = (d ^ box(-big, big, j1, big, KIT_H - 1, big)) + (d ^ box(-big, big, j0, j1 + 0.01, KIT_H - 1, mid))
    rear = (d ^ box(-big, big, -big, j0, KIT_H - 1, big)) + (d ^ box(-big, big, j0 - 0.01, j1, mid, big))
    for x in (-70, -30, 30, 70):
        hole = cyl_z(M3, KIT_H - 1, DECK_TOP + 1, x, SPLIT_Y, 16)
        front, rear = front - hole, rear - hole
    return front, rear

# ================================================================== electronics tray (inside the kit body)
def build_tray():
    t = box(-60, 60, -80, 80, 0, 2.5)
    for x in np.arange(-50, 51, 10):
        for y in np.arange(-70, 71, 10):
            t = t - cyl_z(M3_TAP + 0.25, -1, 4, x, y, 12)
    t = t + box(-60, 60, -80, -77, 0, 8) + box(-60, 60, 77, 80, 0, 8)
    return t

# ================================================================== assembly
def bucket_world(theta, curl):
    """Transform for bucket-frame parts at arm angle theta and curl (deg, + tips back)."""
    tip = arm_tip(theta)
    axle = (tip[0], tip[1] - D_DROP)
    def f(m):
        m = m.translate([0, -CURL_B[0], -CURL_B[1]])
        m = m.rotate([curl, 0, 0])                      # +curl lifts the front (+u) up
        return m.translate([0, axle[0], axle[1]])
    return f

def coupler_world(theta):
    tip = arm_tip(theta)
    return lambda m: m.translate([0, tip[0], tip[1]])

def arm_world(theta):
    return lambda m: rot_x_about(m, theta, PIV[0], PIV[1])

def link_world(theta):
    return lambda m: rot_x_about(m, theta, PIV_UP[0], PIV_UP[1])

def hopper_world(tilt):
    hy, hz = HOP_HINGE
    return lambda m: rot_x_about(m, tilt, 0, 0).translate([0, hy, hz])

def syringe_points(theta):
    t = np.radians(theta)
    a, c = SYR["a"], SYR["c"]
    tip = PIV + a * np.array([np.cos(t), np.sin(t)]) + c * np.array([np.sin(t), -np.cos(t)])
    return np.array(SYR["base"]), tip

def pose(theta, th2=0.0, alpha=0.0, curl=0.0, gate_open=None, hop=0.0, held=False, loaded=False):
    """Every moving + fixed part in world coordinates: list of (name, manifold, colour)."""
    if gate_open is None: gate_open = min(110.0, curl * 110.0 / 35.0)
    out = []
    bw, cw, aw, lw, hw = bucket_world(theta, curl), coupler_world(theta), arm_world(theta), link_world(theta), hopper_world(hop)
    out += [("kit", KIT, "#3a3d42"), ("deck_front", DECK_F, "#7d8792"), ("deck_rear", DECK_R, "#7d8792")]
    for s, nm in ((1, "L"), (-1, "R")):
        out += [("tower_" + nm, TOWERS[s], "#8a929a"), ("boom_" + nm, aw(BOOMS[s]), "#e8b923"), ("link_" + nm, lw(LINKS[s]), "#e8b923"),
                ("coupler_" + nm, cw(COUPLERS[s]), "#e8b923")]
        b0, b1 = syringe_points(theta)
        L = np.linalg.norm(b1 - b0)
        out.append(("syringe_" + nm, place_between(syringe_ref(L), b0, b1, s * SYR_X), "#dfe6ee"))
    out += [("curl_servo", cw(curl_servo), "#2a4fbf"), ("crossbar", cw(crossbar), "#e8b923")]
    ch, cb = cam_in_coupler()
    out += [("cam_housing", cw(ch), "#4e8c57"), ("esp32cam", cw(cb), "#1e6b3b")]
    out += [("bucket", bw(bucket), "#8a929a"), ("pitch_servo", bw(pitch_servo), "#2a4fbf"), ("gate_servo", bw(gate_servo), "#2a4fbf")]
    g, gh = gate_parts_at(gate_open)
    out += [("gate", bw(g), "#f0f2f5"), ("gate_hub", bw(gh), "#525a63")]
    out += [("snap_cup", bw(gripper_to_bucket(snap_cup, th2)), "#7a497a"), ("ejector_fin", bw(ejector_fin), "#c0563a")]
    if held: out.append(("ball", bw(gripper_to_bucket(ball_in_cup(th2), th2)), "#6f7e32"))
    if loaded and curl < 4:
        for dx in (-22.0, 22.0):
            out.append(("ball_in_bucket", bw(Manifold.sphere(BALL_R, 48).translate([dx, 24, B_T + BALL_R])), "#6f7e32"))
    out += [("hopper", hw(hopper), "#9aa3ad"), ("hopper_servo", hopper_world(0)(mg996r_ref()), "#2a4fbf"),
            ("hopper_servo_bracket", hopper_world(0)(hop_servo_bracket), "#525a63"),
            ("hopper_hinge_R", hopper_world(0)(hop_hinge_R), "#525a63")]
    return out

# ================================================================== build everything once (module level)
SYR = solve_syringe()
KIT = kit_reference()
DECK = build_deck()
DECK_F, DECK_R = split_deck(DECK)
TOWERS = {s: build_tower(s) for s in (1, -1)}
BOOMS = {s: build_boom(s) for s in (1, -1)}
LINKS = {s: build_link(s) for s in (1, -1)}
COUPLERS = {1: coupler_L, -1: coupler_R}
TRAY = build_tray()
BARREL_CLAMP, THUMB_CLIP = build_barrel_clamp(), build_thumb_clip()

# ground / catch / dump poses
def solve_poses():
    # ground: ball centre 20 mm up with the gripper at -62 deg
    bv = gripper_to_bucket(ball_in_cup(-62), -62).bounding_box()
    ball_v = (bv[2] + bv[5]) / 2                                # in bucket frame, curl 0
    ground_axle_z = 20.0 - ball_v + CURL_B[1]
    th_ground = np.degrees(np.arcsin((ground_axle_z + D_DROP - PIV[1]) / L_BOOM))
    bc = gripper_to_bucket(ball_in_cup(0), 0).bounding_box()
    catch_axle_z = 1200 * S - (bc[2] + bc[5]) / 2 + CURL_B[1]          # ball centre at the scaled 1.2 m
    th_catch = np.degrees(np.arcsin((catch_axle_z + D_DROP - PIV[1]) / L_BOOM))
    return dict(ground=float(th_ground), catch=float(th_catch), dump=44.0)

DUMP_CURL = 35.0

POSES = solve_poses()

if __name__ == "__main__":
    print("syringe:", {k: (np.round(v, 1).tolist() if isinstance(v, tuple) else round(float(v), 1)) for k, v in SYR.items()})
    print("poses:", {k: round(v, 1) for k, v in POSES.items()})
