"""Durian robot v5.3 at 1:3.64 (S = 0.275), printable, on the XiaoR Geek big tank chassis.

World frame W (mm): X lateral (+X = robot's left), Y forward, Z up, origin on the ground under the
kit's centre. The kit (300 x 230 x 124 mm, from the retail listings) is a reference only.
Real parts are kept at real size: SG90 / MG90S / MG996R servos, 10 mL syringes, ESP32-CAM.
"""
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection, Mesh, OpType

S = 0.275
SEG = 48

# ------------------------------------------------------------------ helpers
def to_mf(tm):
    return Manifold(Mesh(vert_properties=np.asarray(tm.vertices, np.float32), tri_verts=np.asarray(tm.faces, np.uint32)))

def to_tm(m):
    mm = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties[:, :3], float), np.asarray(mm.tri_verts), process=False)

def cs_of(pts):
    cs = CrossSection([pts])
    return cs if cs.area() > 1e-6 else CrossSection([list(pts)[::-1]])

def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])

def cyl_x(r, x0, x1, y, z, seg=SEG):
    return Manifold.cylinder(x1 - x0, r, circular_segments=seg).rotate([0, 90, 0]).translate([x0, y, z])

def cyl_y(r, y0, y1, x, z, seg=SEG):
    return Manifold.cylinder(y1 - y0, r, circular_segments=seg).rotate([-90, 0, 0]).translate([x, y0, z])

def cyl_z(r, z0, z1, x, y, seg=SEG):
    return Manifold.cylinder(z1 - z0, r, circular_segments=seg).translate([x, y, z0])

def union(parts):
    parts = [p for p in parts if p is not None]
    return Manifold.batch_boolean(parts, OpType.Add) if len(parts) > 1 else parts[0]

def yz_extrude(pts, x0, x1):
    """2D polygon in (u = Y, v = Z) extruded along X from x0 to x1."""
    m = cs_of(pts).extrude(x1 - x0)
    return m.transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], float))

def rot_x_about(m, deg, y, z):
    """Rotate about an axis parallel to X through (y, z); +deg lifts +Y towards +Z."""
    return m.translate([0, -y, -z]).rotate([deg, 0, 0]).translate([0, y, z])

def bar_yz(p0, p1, half_w, x0, x1):
    """Rounded bar between two (Y, Z) points, width 2*half_w, spanning X x0..x1."""
    c0 = CrossSection.circle(half_w, 32).translate(list(p0))
    c1 = CrossSection.circle(half_w, 32).translate(list(p1))
    m = (c0 + c1).hull().extrude(x1 - x0)
    return m.transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], float))

M3, M4 = 1.7, 2.2          # clearance radii
M3_TAP = 1.25              # self-tap / heat-set pilot radius

# ------------------------------------------------------------------ kit + deck datums
KIT_L, KIT_W, KIT_H = 300.0, 230.0, 124.0
DECK_T = 6.0
DECK_TOP = KIT_H + DECK_T                     # 130
DECK_HW, DECK_HL = 0.68 * S * 1000 / 2, 1.04 * S * 1000 / 2     # 93.5, 143

def kit_reference():
    """Simple envelope of the XiaoR Geek big tank chassis (for checks and pictures only)."""
    def track(x0, x1):
        st = (CrossSection.circle(40, 48).translate([-110, 40]) + CrossSection.circle(40, 48).translate([110, 40])).hull()
        return st.extrude(x1 - x0).transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], float))
    return union([track(70, 115), track(-115, -70), box(-70, 70, -120, 120, 35, 118), box(-85, 85, -135, 135, 118, KIT_H)])

# ------------------------------------------------------------------ arm datums
ARM_X = 0.305 * S * 1000                       # 83.9: boom centre planes
BOOM_T, LINK_T, PLATE_T = 8.0, 6.0, 8.0
PIV = np.array([-102.0, DECK_TOP + (0.74 - 0.335) * S * 1000])   # (Y, Z) lower pivot, 241.4
PIV_UP = PIV + [0, 0.12 * S * 1000]            # upper link pivot, +33
L_BOOM = 1.08 * S * 1000                       # 297

def arm_tip(theta):
    t = np.radians(theta)
    return PIV + L_BOOM * np.array([np.cos(t), np.sin(t)])

# ------------------------------------------------------------------ bucket (frame B: origin on the curl axis,
# u = forward (Y), v = up (Z), floor bottom at v = 0, rear edge at u = 0)
B_D = 0.30 * S * 1000            # 82.5 depth
B_FHW = 0.54 * S * 1000 / 2      # 74.25 front half-width
B_RHW = 0.34 * S * 1000 / 2      # 46.75 rear half-width
B_WALL = 0.22 * S * 1000         # 60.5 side walls
B_LIP = 0.12 * S * 1000          # 33 front lip
B_T = 3.0                        # wall / floor thickness
GATE_L = 0.40 * S * 1000         # 110 backstop / chute
GATE_HINGE = (0.0, 5.5)          # (u, v) gate hinge in frame B

def trap_xy(rw, fw, d):
    return [(-rw, 0.0), (rw, 0.0), (fw, d), (-fw, d)]

def hw_at(u):
    return B_RHW + (B_FHW - B_RHW) * u / B_D

# ------------------------------------------------------------------ gripper module (frame G, from the printable robot):
# x = jaw opening direction, y = gear-axis direction, z = "up" (ball hangs at z = -42 below the gear axes)
M_GEAR, Z_T = 2.0, 14
R_P = M_GEAR * Z_T / 2
PA_X, PB_X = -R_P, R_P
G_Y0, G_T = 2.9, 7.0
BALL_R, H_BALL = 20.0, 42.0

def involute_gear(m, z, pa_deg=20.0, backlash=0.2, rot_deg=0.0, n_inv=10):
    pa = np.radians(pa_deg)
    r = m * z / 2; rb = r * np.cos(pa); ra = r + m; rf = r - 1.25 * m
    inv = lambda a: np.tan(a) - a
    half = np.pi / (2 * z) - backlash / (2 * r)
    pts = []
    radii = np.linspace(max(rb, rf), ra, n_inv)
    for k in range(z):
        c = 2 * np.pi * k / z + np.radians(rot_deg)
        seq = []
        if rf < rb: seq.append((rf, half + inv(pa) - inv(np.arccos(min(1.0, rb / radii[0])))))
        seq += [(rr, half + inv(pa) - inv(np.arccos(min(1.0, rb / rr)))) for rr in radii]
        tooth = [(rr, c - th) for rr, th in seq] + [(rr, c + th) for rr, th in reversed(seq)]
        pts += [(rr * np.cos(t_), rr * np.sin(t_)) for rr, t_ in tooth]
        t_end = c + seq[0][1]; t_next = 2 * np.pi * (k + 1) / z + np.radians(rot_deg) - seq[0][1]
        for t_ in np.linspace(t_end, t_next, 4)[1:-1]:
            pts.append((rf * np.cos(t_), rf * np.sin(t_)))
    return cs_of(pts)

def stroke(points):
    acc = None
    for (x0, z0, r0), (x1, z1, r1) in zip(points[:-1], points[1:]):
        h = (CrossSection.circle(r0, 32).translate([x0, z0]) + CrossSection.circle(r1, 32).translate([x1, z1])).hull()
        acc = h if acc is None else acc + h
    return acc

def annular_sector(cx, cz, r_in, r_out, a0, a1, n=40):
    a = np.radians(np.linspace(a0, a1, n))
    return cs_of([(cx + r_out * np.cos(t_), cz + r_out * np.sin(t_)) for t_ in a] +
                 [(cx + r_in * np.cos(t_), cz + r_in * np.sin(t_)) for t_ in a[::-1]])

def xz_extrude(cs, y0, y1):
    return cs.extrude(y1 - y0).transform(np.array([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0]], float))

def build_gripper_module():
    ball_disc = CrossSection.circle(BALL_R + 0.3, 96).translate([0, -H_BALL])
    spine = stroke([(PA_X, 0.0, 6.0), (-27.0, -10.0, 4.5), (-27.5, -28.0, 4.0), (-25.0, -42.0, 3.5), (-21.5, -51.0, 3.0)])
    pad = annular_sector(0.0, -H_BALL, BALL_R + 0.3, BALL_R + 6.0, 148.0, 215.0)
    jaw2d = (spine + pad) - ball_disc - CrossSection.circle(R_P + M_GEAR + 0.5, 64).translate([PB_X, 0])
    jawA = xz_extrude(involute_gear(M_GEAR, Z_T).translate([PA_X, 0]) + jaw2d, G_Y0, G_Y0 + G_T)
    jawB = xz_extrude(involute_gear(M_GEAR, Z_T, rot_deg=180.0 / Z_T).translate([PB_X, 0]) + jaw2d.mirror([1, 0]), G_Y0, G_Y0 + G_T)
    horn = (cyl_y(3.9, G_Y0 - 1, G_Y0 + 2.6, PA_X, 0) + box(PA_X - 10.5, PA_X + 10.5, G_Y0 - 1, G_Y0 + 1.8, -2.9, 2.9)
            + box(PA_X - 2.9, PA_X + 2.9, G_Y0 - 1, G_Y0 + 1.8, -10.5, 10.5))
    for dx, dz in [(8, 0), (-8, 0), (0, 8), (0, -8)]:
        horn = horn + cyl_y(0.75, G_Y0 - 1, G_Y0 + G_T - 1.5, PA_X + dx, dz, 16)
    jawA = jawA - (horn + cyl_y(1.25, G_Y0 - 1, G_Y0 + G_T + 1, PA_X, 0, 24))
    jawB = jawB - cyl_y(1.65, G_Y0 - 1, G_Y0 + G_T + 1, PB_X, 0, 24)
    # SG90 jaw servo behind the plate
    SV_L, SV_W, SV_H = 22.8, 12.6, 22.7
    sx0 = PA_X - 6.0; sx1 = sx0 + SV_L; scx = (sx0 + sx1) / 2
    py0, py1 = -3.0, 0.0
    sbot = py0 - SV_H; tab_top = sbot + 18.0
    servo = (box(sx0, sx1, sbot, py0, -SV_W / 2, SV_W / 2) + box(scx - 16.2, scx + 16.2, tab_top - 2.5, tab_top, -SV_W / 2, SV_W / 2)
             + cyl_y(5.9, py0, py0 + 4.0, PA_X, 0) + cyl_y(2.4, py0, py0 + 6.5, PA_X, 0) + cyl_y(2.8, py0, py0 + 4.0, PA_X + 8, 0))
    frame = box(-34.0, 24.0, py0, py1, -12.0, 18.0)
    frame = frame - (box(PA_X, PA_X + 8, py0 - 1, py1 + 1, -6.3, 6.3) + cyl_y(6.3, py0 - 1, py1 + 1, PA_X, 0) + cyl_y(6.3, py0 - 1, py1 + 1, PA_X + 8, 0))
    frame = frame + cyl_y(4.5, py1 - 0.01, G_Y0 - 0.2, PB_X, 0) - cyl_y(1.65, py0 - 1, G_Y0 + 1, PB_X, 0, 24)
    for sx in (-1, 1):
        hx = scx + sx * 13.9
        frame = frame + (box(hx - 2.6, hx + 2.6, tab_top, py0 + 0.01, -SV_W / 2, SV_W / 2) - cyl_y(0.9, tab_top - 1, py0 - 1.5, hx, 0, 16))
    frame = frame + box(sx0 - 0.3, sx1 + 0.3, sbot + 4, py0 + 0.01, SV_W / 2 + 0.25, SV_W / 2 + 2.25) \
                  + box(sx0 - 0.3, sx1 + 0.3, sbot + 4, py0 + 0.01, -SV_W / 2 - 2.25, -SV_W / 2 - 0.25)
    ball = Manifold.sphere(BALL_R, 64).translate([0, G_Y0 + G_T / 2, -H_BALL])
    return frame, servo, jawA, jawB, ball

def jaw_pose(jawA, jawB, alpha):
    """alpha > 0 opens the jaws."""
    A = jawA.translate([-PA_X, 0, 0]).rotate([0, -alpha, 0]).translate([PA_X, 0, 0])
    B = jawB.translate([-PB_X, 0, 0]).rotate([0, alpha, 0]).translate([PB_X, 0, 0])
    if A.bounding_box()[0] > jawA.bounding_box()[0] + 1e-6 and alpha > 0:   # wrong sense -> flip
        A = jawA.translate([-PA_X, 0, 0]).rotate([0, alpha, 0]).translate([PA_X, 0, 0])
        B = jawB.translate([-PB_X, 0, 0]).rotate([0, -alpha, 0]).translate([PB_X, 0, 0])
    return A, B
