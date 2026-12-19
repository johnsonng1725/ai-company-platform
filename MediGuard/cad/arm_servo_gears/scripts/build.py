"""2:1 gear pair so an MG996R servo lifts the lower arm (asked for 2026-12-19).

  pinion (20 T): on the servo. Its outer flange has a pocket for the MG996R double-arm horn.
  gear   (40 T): bolted to the lower arm strip (22 x 3 mm). It turns round the fixed black bearing-cap hat
                 (Ø25), which sits in its bore. The arm, not the hat, turns.

Centre distance 50 mm (asked for): m * (20 + 40) / 2 = 50  ->  module 5/3 = 1.667. Both gears are printed,
so the odd module doesn't matter. Torque at the arm = 2 x servo torque; arm travel = half the servo's (180° -> 90°).

Frame (mm): pivot axis = z axis at x = y = 0; servo axis at (CD, 0). z = 0 is the gear's back face (the arm side);
+z points outward, toward the servo.
"""
import math, os
import numpy as np
from manifold3d import Manifold, CrossSection

SEG = int(os.environ.get("SEG", "96"))

# ------------------------------------------------------------------ gear geometry
CD = 50.0                      # servo centre to pivot centre (asked for)
Z_PIN, Z_GEAR = 20, 40         # 2:1
MOD = 2 * CD / (Z_PIN + Z_GEAR)
PA = math.radians(20)          # pressure angle
BACKLASH = 0.25                # total, along the pitch circle (printed gears need some)
FACE = 8.0                     # tooth width (both gears)

# ------------------------------------------------------------------ arm gear
HAT_D = 25.0                   # black bearing-cap hat the gear turns round
BORE_D = HAT_D + 0.8           # running clearance round the hat
ARM_W, ARM_T = 22.0, 3.0       # lower arm strip (user's measurements)
ARM_CLR = 0.4                  # channel = 22.4 wide
CHAN_D = 2.0                   # channel depth: the arm sits 2 mm into the gear, so the gear's back face stays 1 mm
                               # clear of the arm's inner face (the side toward the post)
BOLT_D = 3.4                   # M3 clearance
BOLT_R = (19.0, 26.0)          # bolt centres along the arm, from the pivot (between the bore and the tooth roots)
CB_D, CB_DEPTH = 6.2, 2.0      # counterbore for the M3 heads on the gear's outer face

# ------------------------------------------------------------------ servo pinion + horn flange
SPACER = 0.8                   # gap between the gear's outer face and the horn flange
FLANGE_D = 40.0                # horn flange: carries the 38 mm horn
FLOOR_T = 1.5                  # flange floor between the teeth and the horn pocket
HORN_L, HORN_W_HUB = 38.0, 12.2   # measured by the user
HORN_W_TIP = 7.0               # estimated from the photo
HORN_T = 2.5                   # pocket depth (as used for the bearing-cap hat)
HORN_CLR = 0.3
SCREW_HOLE_D = 6.0             # through the pinion: the horn's centre screw and a screwdriver go in from the gear side


def involute_gear(z, m=MOD, backlash=BACKLASH, n_flank=12):
    """2D involute spur gear, a tooth centred on +x."""
    rp = m * z / 2; rb = rp * math.cos(PA); ra = rp + m; rf = rp - 1.25 * m
    inv = lambda a: math.tan(a) - a
    half = math.pi / (2 * z) - backlash / 2 / 2 / rp      # half tooth angle at the pitch circle
    def theta(r):
        r = max(r, rb)
        return half + inv(PA) - inv(math.acos(rb / r))
    rs = [rf] + [max(rb, rf) + (ra - max(rb, rf)) * i / n_flank for i in range(n_flank + 1)]
    pts = []
    pitch = 2 * math.pi / z
    for k in range(z):
        c = k * pitch
        for r in rs:                                       # left flank, root -> tip
            a = c - theta(r); pts.append((r * math.cos(a), r * math.sin(a)))
        for i in range(1, 4):                              # tip arc
            a = c - theta(ra) + 2 * theta(ra) * i / 4; pts.append((ra * math.cos(a), ra * math.sin(a)))
        for r in reversed(rs):                             # right flank, tip -> root
            a = c + theta(r); pts.append((r * math.cos(a), r * math.sin(a)))
        a0, a1 = c + theta(rf), c + pitch - theta(rf)      # root arc to the next tooth
        for i in range(1, 6):
            a = a0 + (a1 - a0) * i / 6; pts.append((rf * math.cos(a), rf * math.sin(a)))
    return CrossSection([pts]), dict(rp=rp, ra=ra, rf=rf, rb=rb)


def horn_outline():
    c = HORN_CLR / 2
    hub = CrossSection.circle(HORN_W_HUB / 2 + c, SEG)
    tip = CrossSection.circle(HORN_W_TIP / 2 + c, SEG // 2)
    off = HORN_L / 2 - HORN_W_TIP / 2
    return CrossSection.batch_hull([hub, tip.translate([off, 0]), tip.translate([-off, 0])])


def arm_gear():
    cs, g = involute_gear(Z_GEAR)
    m = Manifold.extrude(cs, FACE)
    m -= Manifold.cylinder(FACE + 2, BORE_D / 2, -1.0, SEG).translate([0, 0, -1])
    w = ARM_W + ARM_CLR                                    # channel across the back face, along +x (the arm)
    m -= Manifold.cube([2 * g["ra"] + 2, w, CHAN_D + 1]).translate([-g["ra"] - 1, -w / 2, -1])
    for r in BOLT_R:
        m -= Manifold.cylinder(FACE + 2, BOLT_D / 2, -1.0, 32).translate([r, 0, -1])
        m -= Manifold.cylinder(CB_DEPTH + 1, CB_D / 2, -1.0, 32).translate([r, 0, FACE - CB_DEPTH])
    return m


def pinion():
    """Teeth z 0..FACE, then a spacer, then the horn flange (floor + horn pocket opening toward the servo)."""
    cs, g = involute_gear(Z_PIN)
    m = Manifold.extrude(cs, FACE)
    m += Manifold.cylinder(SPACER + 0.02, g["rf"] - 1.0, -1.0, SEG).translate([0, 0, FACE - 0.01])
    z0 = FACE + SPACER
    fl = Manifold.cylinder(FLOOR_T + HORN_T, FLANGE_D / 2, -1.0, SEG).translate([0, 0, z0])
    fl -= Manifold.extrude(horn_outline(), HORN_T + 1).translate([0, 0, z0 + FLOOR_T])
    m += fl
    m -= Manifold.cylinder(100, SCREW_HOLE_D / 2, -1.0, 48).translate([0, 0, -1])
    # align: a pinion gap faces the gear (the gear has a tooth on +x, pointing at the pinion)
    return m.rotate([0, 0, 180 / Z_PIN])


SERVO_AT = -90.0               # servo direction from the pivot, measured from the arm at horizontal: straight below.
                               # Keep the servo outside the arm's sweep: the arm strip sits behind the gear, where the
                               # pinion's teeth are, so it must never swing within ~40° of the servo.

def placed(pin_deg=0.0):
    """Arm horizontal (+x) when pin_deg = 0. Pinion turned by pin_deg; arm gear by the matching -pin_deg / 2."""
    gear = arm_gear().rotate([0, 0, -pin_deg / 2])
    pin = pinion().rotate([0, 0, pin_deg]).rotate([0, 0, 180]).translate([CD, 0, 0]).rotate([0, 0, SERVO_AT])
    return gear, pin
