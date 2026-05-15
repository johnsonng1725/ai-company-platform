"""Coupler: N20 gear motor shaft (3 mm D-shaft) -> a pan-head screw, so the screw spins with the motor.

  bottom: D-shaped bore pushed onto the N20 shaft, locked by an M3 grub screw onto the shaft's flat
  top:    a round hole a little smaller than the screw's pan head. Heat the screw and press the head in from the
          top: the plastic melts round the head and into its cross recess, and holds it against turning and
          pulling. A small well under the hole takes the melted plastic the head pushes ahead of it.

Local frame (mm): motor shaft along +Z at x = y = 0, z = 0 at the top face of the holder's cap (the gearbox
side). The shaft's flat faces +X. Everything widens going up, so it prints bottom-down with no supports.
"""
import importlib.util, os
from manifold3d import Manifold, CrossSection

SEG = int(os.environ.get("SEG", "96"))
HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ bought parts
SH_D, SH_FLAT = 3.0, 2.5            # N20 output shaft: 3 mm, flat 2.5 mm across
SH_L = 10.0                          # shaft above the cap
BOSS_H = 0.6                         # gearbox boss pokes this far above the cap
M16_HEAD_H, M16_X = 1.2, 4.5         # the 2 x M1.6 cap screws: head height, offset from the shaft
SCREW_D = 3.5                        # the screw that spins (thread not measured: dummy only, the part ignores it)
HEAD_D, HEAD_K = 6.5, 2.5            # its pan head: 6.5 across, 2.5 tall (measured)
NUT_AF, NUT_H = 7.0, 3.2             # M4 nut

# ------------------------------------------------------------------ coupler
OD = 13.0
Z0 = 1.8                             # bottom face above the cap: clears the M1.6 heads and the boss
D_CL = 0.12                          # D-bore over the shaft (diameter and flat)
BORE_TOP = SH_L + 0.6                # bore runs 0.6 past the shaft tip
GRUB_D, GRUB_Z = 2.5, Z0 + 4.0       # M3 grub screw: self-tapping pilot onto the flat, height of its axis
HEAT_UNDER = 0.6                     # head hole this much smaller than the head (diameter): it melts its way in
HEAD_SINK = 0.2                      # head ends this far below the top face
WELL_D, WELL_H = 4.2, 1.6            # well under the head hole for the displaced plastic
LEAD = 0.6                           # chamfer at the mouth: centres the hot head

Z_WELL0 = BORE_TOP + 1.0             # solid between the motor shaft and the well
Z_HEAD0 = Z_WELL0 + WELL_H           # bottom of the head hole
Z1 = Z_HEAD0 + HEAD_K + HEAD_SINK


def cyl_z(r, z0, z1, x=0.0, y=0.0, seg=SEG):
    return Manifold.cylinder(z1 - z0, r, circular_segments=seg).translate([x, y, z0])

def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])

def d_prism(d, flat, z0, z1, seg=SEG):
    """D shape: circle of diameter d, cut flat at x = flat - d/2 (flat faces +X)."""
    cs = CrossSection.circle(d / 2, seg) ^ CrossSection.square([d + 2, d + 2]).translate([-d / 2 - 1, -d / 2 - 1]) \
        - CrossSection.square([d, d + 2]).translate([flat - d / 2, -d / 2 - 1])
    return cs.extrude(z1 - z0).translate([0, 0, z0])

def hex_prism(af, z0, z1):
    return Manifold.cylinder(z1 - z0, af / 3 ** 0.5, circular_segments=6).translate([0, 0, z0])

def coupler():
    c = cyl_z(OD / 2, Z0, Z1)
    c -= Manifold.cylinder(0.6, SH_D / 2 + D_CL / 2 + 0.6, SH_D / 2 + D_CL / 2, circular_segments=SEG).translate([0, 0, Z0 - 0.01])  # lead-in
    c -= d_prism(SH_D + D_CL, SH_FLAT + D_CL, Z0 - 1, BORE_TOP)
    c -= Manifold.cylinder(OD, GRUB_D / 2, circular_segments=24).rotate([0, 90, 0]).translate([0, 0, GRUB_Z])   # +X, onto the flat
    hd = HEAD_D - HEAT_UNDER
    c -= cyl_z(WELL_D / 2, Z_WELL0, Z_HEAD0 + 0.01, seg=32)
    c -= cyl_z(hd / 2, Z_HEAD0, Z1 + 1)
    c -= Manifold.cylinder(LEAD + 0.01, hd / 2, hd / 2 + LEAD, circular_segments=SEG).translate([0, 0, Z1 - LEAD])
    return c


# ------------------------------------------------------------------ dummies
def n20_shaft():
    return cyl_z(2.0, 0, BOSS_H) + d_prism(SH_D, SH_FLAT, 0, SH_L)

def cap_screw_heads():
    return cyl_z(1.5, 0, M16_HEAD_H, M16_X) + cyl_z(1.5, 0, M16_HEAD_H, -M16_X)

def screw(length=40.0):
    """Pan-head screw pressed in head first, shank up (head as a plain disc)."""
    z = Z1 - HEAD_SINK
    return cyl_z(HEAD_D / 2, z - HEAD_K, z, seg=32) + cyl_z(SCREW_D / 2 - 0.05, z - 0.01, z + length, seg=32)

def assembly():
    return {"coupler": (coupler(), "#3a9a5a"), "shaft": (n20_shaft(), "#b08a3a"), "heads": (cap_screw_heads(), "#555a60"),
            "screw": (screw(), "#c0c4c8")}
