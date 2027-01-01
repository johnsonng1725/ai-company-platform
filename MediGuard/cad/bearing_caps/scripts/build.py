"""Two-piece pin ("caps") that skewers an 8 x 24 x 8 mm bearing (628ZZ) and the L hinge, in place of a rod or bolt.

  cap B (yellow): head on the inside of the L hinge + one solid 8 mm pin through the L hinge hole and the whole
                  bearing, sticking out PIN_OUT past the bearing's free face
  cap A (orange): a hollow cap, like a hat, pressed over the end of that pin. No screw: it stays on by friction.
                  Its brim is 25 mm across and covers the whole bearing face, standing STANDOFF off it; only the
                  11.5 mm ring in the middle touches the bearing (inner ring).

Pressing the cap home holds, in a row:  cap B head | board | L hinge leg | L hinge boss | bearing inner ring | cap rim.
STACK_T (L hinge + board) is 9 mm.
The cap rim and the L hinge's boss are 11.5 mm across, so they touch the inner ring only. The pin end stops
CUP_GAP short of the inside of the cap, so the cap seats on the inner ring, not on the pin end.
The L hinge, both caps and the inner ring turn together; the bearing's outer ring sits in your stand.

Frame (mm) = the L hinge's frame (cad/l_hinge): bearing axis along Y at (x = 0, z = AX_Z). The L hinge's
standing leg is y 0..T_LEG, its boss y -BOSS_H..0, the bearing beyond it (y < -BOSS_H).
"""
import importlib.util, math, os
import numpy as np
from manifold3d import Manifold, CrossSection, OpType

SEG = int(os.environ.get("SEG", "96"))
HERE = os.path.dirname(os.path.abspath(__file__))

_spec = importlib.util.spec_from_file_location("l_hinge_build", os.path.join(HERE, "..", "..", "l_hinge", "scripts", "build.py"))
LH = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(LH)
AX_Z, T_LEG, BOSS_H = LH.HOLE_C, LH.T, LH.BOSS_H

# ------------------------------------------------------------------ bearing (628ZZ, 8 mm wide)
BRG_OD, BRG_ID, BRG_W = 24.0, 8.0, 8.0
BRG_IN_RACE = 12.0                  # inner ring outer diameter: heads stay inside it

# ------------------------------------------------------------------ caps
PIN_D = 7.95                        # in the 8 mm bore and the L hinge hole (sand to a slip fit)
HEAD_B_D, HEAD_B_T = 14.0, 2.7      # yellow head, inside the L: on the leg's inner face (2.7 mm thick, asked for)
PIN_OUT = 3.0                       # where the orange cap is drawn: 3 mm past the bearing's free face
PIN_CUT = 7.7                       # yellow pin made this much shorter at its tip (15 mm overall: head 2.7 + pin 12.3, asked for)
CUP_OD = 11.5                       # orange cap: rim on the inner ring only
CUP_ID = 8.05                       # 0.1 over the pin: printed holes shrink about 0.15, so this ends up a light press fit
CUP_GAP = 0.4                       # pin end to the inside of the cap, so the rim seats on the inner ring
CUP_END = 1.5                       # closed end
COVER_D = 25.0                      # brim: covers the whole 24 mm bearing face
STANDOFF = 0.8                      # brim to bearing face: the brim turns, the outer ring doesn't
BRIM_T = 1.2                        # brim edge thickness; behind it the cap slopes in at 45° (prints without supports)
CHAMFER = 0.5                       # lead-in on the pin end and the cap mouth

# positions along y
Y_BRG0 = -BOSS_H                    # bearing face against the L hinge boss
Y_BRG1 = Y_BRG0 - BRG_W             # free face
STACK_T = 9.0                       # L hinge + board: from under the yellow head to the bearing face
BOARD_T = STACK_T - T_LEG - BOSS_H  # room left for the board (between the head and the L hinge leg)
Y_HEAD_B = (Y_BRG0 + STACK_T, Y_BRG0 + STACK_T + HEAD_B_T)
Y_PIN_END = Y_BRG1 - PIN_OUT                        # pin end the orange cap is sized for
Y_TIP_B = Y_PIN_END + PIN_CUT                       # actual end of the yellow pin
Y_CUP_RIM = Y_BRG1                                  # cup rim on the inner ring
Y_CUP_FLOOR = Y_PIN_END - CUP_GAP                   # inside end of the cup
Y_CUP_END = Y_CUP_FLOOR - CUP_END                   # outer end of the cup


def cyl_y(r, y0, y1, x=0.0, z=AX_Z, seg=SEG):
    lo, hi = sorted((y0, y1))
    return Manifold.cylinder(hi - lo, r, -1.0, seg).rotate([-90, 0, 0]).translate([x, lo, z])

def cone_y(r0, r1, y0, y1, seg=SEG):
    """Frustum from radius r0 at y0 to r1 at y1."""
    if y1 < y0:
        y0, y1, r0, r1 = y1, y0, r1, r0
    return Manifold.cylinder(y1 - y0, r0, r1, seg).rotate([-90, 0, 0]).translate([0, y0, AX_Z])

def cap_B(overall=None):
    """Yellow: head inside the L, one solid pin through the L hinge and the bearing.
    overall: optional total length (head + pin) in mm, for a shorter version; default = the PIN_CUT setting."""
    tip = Y_TIP_B if overall is None else Y_HEAD_B[1] - overall
    c = cyl_y(HEAD_B_D / 2, *Y_HEAD_B) + cyl_y(PIN_D / 2, Y_HEAD_B[0] + 0.01, tip + CHAMFER)
    c += cone_y(PIN_D / 2, PIN_D / 2 - CHAMFER, tip + CHAMFER, tip)
    return c

def cap_A(cup_end=CUP_END, sloped=True):
    """Orange: hollow hat over the pin end. A 11.5 mm ring presses on the inner ring; the 25 mm brim covers the
    bearing STANDOFF off its face; the back slopes in at 45° to the closed end."""
    rb, rc, rk = CUP_ID / 2, CUP_OD / 2, COVER_D / 2
    a_face = -Y_CUP_RIM                       # axial coordinate a = -y (outward from the bearing)
    a_brim0, a_brim1 = a_face + STANDOFF, a_face + STANDOFF + BRIM_T
    a_floor = -Y_CUP_FLOOR
    a_end = a_floor + cup_end
    r_end = max(rc, rk - (a_end - a_brim1)) if sloped else rk   # 45° slope from the brim edge to the closed end
    prof = [(rb + CHAMFER, a_face), (rc, a_face), (rc, a_brim0), (rk, a_brim0), (rk, a_brim1), (r_end, a_end),
            (0.0, a_end), (0.0, a_floor), (rb, a_floor), (rb, a_face + CHAMFER)]
    cs = CrossSection([prof])
    if cs.area() < 0:
        cs = CrossSection([prof[::-1]])
    m = Manifold.revolve(cs, SEG)             # profile (r, a) -> solid round the z axis, a along z
    return m.rotate([90, 0, 0]).translate([0, 0, AX_Z])    # z (a) -> -y


# ------------------------------------------------------------------ dummies
def bearing():
    return cyl_y(BRG_OD / 2, Y_BRG0, Y_BRG1) - cyl_y(BRG_ID / 2, Y_BRG0 + 1, Y_BRG1 - 1)

def assembly():
    return {"l_hinge": (LH.l_hinge(), "#2f6db5"), "cap_B": (cap_B(), "#e0a030"), "cap_A": (cap_A(), "#d86a4a"),
            "bearing": (bearing(), "#c0c4c8")}


# ------------------------------------------------------------------ MG996R horn on the hat (asked for 2026-12-19)
# A 2.5 mm layer is added to the hat's closed end, with a slot the shape of the servo's double-arm horn.
# The horn sits in the slot, so the servo turns the hat, the pin and the L hinge.
HORN_L, HORN_W_HUB = 38.0, 12.2     # measured by the user: tip to tip, width at the hub
HORN_W_TIP = 7.0                    # arm-end width: estimated from the photo, not measured
HORN_CLR = 0.3                      # clearance all round
HORN_LAYER_T = 2.5                  # added thickness = pocket depth (asked for)
HORN_LAYER_D = COVER_D              # same 25 mm as the brim; the 38 mm horn's ends stick out past it
HORN_HAT_H = 8.5                    # overall hat height (asked for); the extra goes into the closed end
HORN_CUP_END = HORN_HAT_H - HORN_LAYER_T - (Y_CUP_RIM - Y_CUP_FLOOR)   # closed end: 2.6 mm instead of 1.5

def horn_outline():
    c = HORN_CLR / 2
    hub = CrossSection.circle(HORN_W_HUB / 2 + c, SEG)
    tip = CrossSection.circle(HORN_W_TIP / 2 + c, SEG // 2)
    off = HORN_L / 2 - HORN_W_TIP / 2
    return CrossSection.batch_hull([hub, tip.translate([off, 0]), tip.translate([-off, 0])])

def cap_A_horn():
    layer = Manifold.cylinder(HORN_LAYER_T + 0.01, HORN_LAYER_D / 2, -1.0, SEG).translate([0, 0, -0.01])
    layer -= Manifold.extrude(horn_outline(), HORN_LAYER_T + 0.1).translate([0, 0, -0.05])
    layer = layer.rotate([90, 0, 0]).translate([0, Y_CUP_FLOOR - HORN_CUP_END, AX_Z])   # local z -> -y, outward from the hat's end
    return cap_A(HORN_CUP_END, sloped=False) + layer   # solid 25 mm back: the horn layer holds the brim up, no slope needed
