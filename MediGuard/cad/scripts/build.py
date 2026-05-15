"""Build gripper, second layer, wheels relocation and container ramp for Assembly 1-2.

Working frame "F": the input STL rotated 180 deg about Y and scaled to mm, so that
Z is up, the deck sits at Z ~ -3..0, the arm points to -Y (front).
"""
import numpy as np, trimesh, json, sys, os
from manifold3d import Manifold, CrossSection, Mesh

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)
SEG = 64

def to_mf(tm):
    return Manifold(Mesh(vert_properties=np.asarray(tm.vertices, np.float32),
                         tri_verts=np.asarray(tm.faces, np.uint32)))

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
    # cylinder along +Y from y0 to y1
    return Manifold.cylinder(y1 - y0, r, circular_segments=seg).rotate([-90, 0, 0]).translate([x, y0, z])

def cyl_z(r, z0, z1, x, y, seg=SEG):
    return Manifold.cylinder(z1 - z0, r, circular_segments=seg).translate([x, y, z0])

# ---------------------------------------------------------------- load input
src = trimesh.load("input/assembly.stl")
src.apply_scale(1000.0)
ROT = trimesh.transformations.rotation_matrix(np.pi, [0, 1, 0])   # file frame -> F
src.apply_transform(ROT)
bodies = src.split(only_watertight=False)

def bb(p): return p.bounds
big = sorted([b for b in bodies if len(b.faces) > 1000 and b.area > 30000], key=lambda p: -p.area)
container_tm, chassis_tm, arm_tm = big[0], big[1], big[2]
assert container_tm.extents[2] > 80 and arm_tm.bounds[0][1] < -190

others = [b for b in bodies if b is not container_tm and b is not chassis_tm and b is not arm_tm]
# ESP32-style board (the blue PCB floating in front, X~0, Y~-113)
board = [b for b in others if abs(b.centroid[0]) < 20 and -125 < b.centroid[1] < -100 and b.bounds[0][2] > 25]
drive = [b for b in others if all(b is not x for x in board)]   # motors, wheels, tyres, screws

# --- fix the displaced front-left drive group (one wheel set was ~45 mm out of place)
# In F: the odd group is at X>60, Y<-40 and sits lower than the other three.
odd = [b for b in drive if b.centroid[0] > 55 and b.centroid[1] < -40]
ref = [b for b in drive if b.centroid[0] < -55 and b.centroid[1] < -40]
def tyre(group):
    return max(group, key=lambda p: p.extents[1] * p.extents[2])
t_odd, t_ref = tyre(odd), tyre(ref)
target_min = np.array([-t_ref.bounds[1][0], t_ref.bounds[0][1], t_ref.bounds[0][2]])
fix = target_min - t_odd.bounds[0]
print("odd wheel group:", len(odd), "parts, correction (mm):", np.round(fix, 2))
for b in odd:
    b.apply_translation(fix)

# ---------------------------------------------------------------- key datums (F frame)
PIVOT = np.array([-18.5, 95.0])           # (Y, Z) arm pivot, leg hole centre
TIP0 = np.array([-181.3, 9.1])            # (Y, Z) arm tip hole centre (28 mm hole)
ARM_L = float(np.linalg.norm(TIP0 - PIVOT))
ARM_A0 = float(np.degrees(np.arctan2(TIP0[1] - PIVOT[1], -(TIP0[0] - PIVOT[0]))))  # angle above horizontal (fwd)
print("arm length %.2f  rest angle %.2f deg" % (ARM_L, ARM_A0))

# deck underside: lowest large downward-facing plane of chassis
n = chassis_tm.face_normals; a = chassis_tm.area_faces; zc = chassis_tm.triangles_center[:, 2]
down = n[:, 2] < -0.99
zs = np.round(zc[down], 2)
areas = {}
for z, ar in zip(zs, a[down]): areas[z] = areas.get(z, 0) + ar
DECK_BOT = max(z for z, ar in areas.items() if ar > 15000)
print("deck underside Z =", DECK_BOT)

LAYER_H = 50.0                       # second layer height
PLATE_T = 3.0
L_BOT = DECK_BOT - LAYER_H           # underside of new bottom plate
WHEEL_DROP = -LAYER_H
GROUND = min(b.bounds[0][2] for b in drive) + WHEEL_DROP
print("ground Z after second layer =", GROUND)

# ---------------------------------------------------------------- chassis split
chassis = to_mf(chassis_tm)
BIG = 1000
upper = chassis ^ box(-BIG, BIG, -BIG, BIG, DECK_BOT, BIG)
brackets = chassis ^ box(-BIG, BIG, -BIG, BIG, -BIG, DECK_BOT - 0.05)
# drop zero-thickness skins left by the cut (the deck's underside face), keep only real holder walls
brackets = Manifold.batch_boolean([p for p in brackets.decompose() if p.volume() > 1.0], __import__("manifold3d").OpType.Add)

# spacer (standoff) layout (X, Y): chosen to miss the old under-deck motor brackets
# (Y bands -125..-110, -100..-45, -25..30, 40..55) and the arm legs (X 70..80, Y -35..-2),
# so the holes can also simply be drilled into the existing deck.
PILLARS = [(sx * 68.0, y) for sx in (-1, 1) for y in (-132.0, -40.0, 64.0)]
SP_R = 4.5        # spacer outer radius
HOLE_CLR = 1.7    # M3 clearance radius

holes = None
for x, y in PILLARS:
    h = cyl_z(HOLE_CLR, -BIG, BIG, x, y, 24)
    holes = h if holes is None else holes + h
deck_mod = upper - holes
# centre camera: notch in the deck front so the pan-tilt can stand on the second layer and look
# down past the deck edge. CAM_* = pan axis (X, Y) and kit base height.
CAM_X, CAM_Y, CAM_BASE_Z = 0.0, -100.0, -27.0
CAM_NOTCH_HW = 31.0
deck_mod = deck_mod - box(-CAM_NOTCH_HW, CAM_NOTCH_HW, -BIG, -70.0, DECK_BOT - 1, 12.0)

# ---------------------------------------------------------------- second layer
def rounded_rect(x0, x1, y0, y1, r):
    sq = CrossSection.square([x1 - x0 - 2 * r, y1 - y0 - 2 * r]).translate([x0 + r, y0 + r])
    return sq.offset(r, join_type=__import__("manifold3d").JoinType.Round, circular_segments=48)

dk = chassis_tm.section(plane_origin=[0, 0, DECK_BOT + 0.5], plane_normal=[0, 0, 1])
dmin, dmax = dk.bounds[0], dk.bounds[1]
print("deck outline", np.round(dmin, 1), np.round(dmax, 1))
outline = rounded_rect(dmin[0], dmax[0], dmin[1], dmax[1], 8.0)
plate = outline.extrude(PLATE_T).translate([0, 0, L_BOT])
# wiring / lightening slots (kept away from bracket roots at |X|>56 and spacer pads)
slots = None
for cx, cy, w, l in [(0, -40, 70, 30), (0, 35, 70, 40)]:
    s_ = box(cx - w / 2, cx + w / 2, cy - l / 2, cy + l / 2, L_BOT - 1, L_BOT + PLATE_T + 1)
    slots = s_ if slots is None else slots + s_
# camera riser: separate printed part, 2 x M3 to the plate
RISER_HOLES = [(CAM_X - 17.0, CAM_Y + 6.0), (CAM_X + 17.0, CAM_Y + 6.0)]
riser_holes = cyl_z(HOLE_CLR, -BIG, BIG, *RISER_HOLES[0], 24) + cyl_z(HOLE_CLR, -BIG, BIG, *RISER_HOLES[1], 24)
plate = plate - slots - holes - riser_holes - cyl_z(6.0, -BIG, BIG, CAM_X, CAM_Y - 8.0, 32)   # cable hole
R_BOT, R_TOP = L_BOT + PLATE_T, CAM_BASE_Z
cam_riser = (box(CAM_X - 23, CAM_X + 23, CAM_Y - 4, CAM_Y + 12, R_BOT, R_BOT + 4)            # foot flange
             + box(CAM_X - 10, CAM_X + 10, CAM_Y - 10, CAM_Y + 10, R_BOT, R_TOP)             # column
             + box(CAM_X - 20, CAM_X + 20, CAM_Y - 20, CAM_Y + 20, R_TOP - 4, R_TOP)         # kit pad
             + box(CAM_X - 3, CAM_X + 3, CAM_Y - 20, CAM_Y + 12, R_BOT, R_TOP - 3.99) )      # web
cam_riser = cam_riser - riser_holes - cyl_z(3.2, R_BOT + 4, R_BOT + 30, *RISER_HOLES[0], 24) - cyl_z(3.2, R_BOT + 4, R_BOT + 30, *RISER_HOLES[1], 24)
for sx in (-1, 1):
    for sy in (-1, 1):
        cx_, cy_ = CAM_X + sx * 13.5, CAM_Y + sy * 13.5
        cam_riser = cam_riser - Manifold.hull(cyl_z(1.2, R_TOP - 10, R_TOP + 1, cx_ - 1.5 * sx, cy_, 16) + cyl_z(1.2, R_TOP - 10, R_TOP + 1, cx_ + 1.5 * sx, cy_, 16))
for sx in (-1, 1):   # cable-tie slots
    cam_riser = cam_riser - box(CAM_X + sx * 17 - 1.6, CAM_X + sx * 17 + 1.6, CAM_Y - 5, CAM_Y + 5, R_TOP - 5, R_TOP + 1)
layer2 = plate + (brackets + brackets.translate([0, 0, 0.4])).translate([0, 0, WHEEL_DROP])
SPACER_H = LAYER_H - PLATE_T
spacer = cyl_z(SP_R, 0, SPACER_H, 0, 0, 48) - cyl_z(HOLE_CLR, -1, SPACER_H + 1, 0, 0, 24)
spacers = None
for x, y in PILLARS:
    sp = spacer.translate([x, y, L_BOT + PLATE_T])
    spacers = sp if spacers is None else spacers + sp
for b in drive:
    b.apply_translation([0, 0, WHEEL_DROP])

# ---------------------------------------------------------------- container ramp
container = to_mf(container_tm)
# Ramp v3: pushed out and down to the edge of the gripper's swept path (8 mm clear) so it catches the ball
# from a lower arm angle (rampopt.py). The container's front wall is cut down between the side ribs so the
# ramp runs straight into the container.
RAMP_DEG = 10.0
RAMP_FRONT = -118.5      # front edge Y
zf = 60.5                # front edge top Z (max height that keeps 8 mm from the gripper + ball sweep)
RAMP_T, LIP = 4.0, 10.0  # slab thickness, side-lip height above the surface
WALL_OUT, WALL_IN, TOP = -70.0, -67.5, 80.0
t = np.tan(np.radians(RAMP_DEG))
def zs_(y): return zf - (y - RAMP_FRONT) * t
z_rear = zs_(WALL_IN)
RW = 58.0   # ramp half width (arm plates are at |X| 65..70)
def yz_extrude(pts, x0, x1):
    cs = cs_of(pts)
    # extrude along +Z then map (u,v,w) -> (X=w, Y=u, Z=v)
    m = cs.extrude(x1 - x0)
    M = np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], float)
    return m.transform(M)
slab = yz_extrude([(RAMP_FRONT, zf), (WALL_IN, z_rear), (WALL_IN, z_rear - RAMP_T), (RAMP_FRONT, zf - RAMP_T)], -RW, RW)
# side ribs: lip above the surface + 45-degree gusset below it, fused into the front wall
z_gus = zf - RAMP_T - (WALL_OUT - RAMP_FRONT)
assert z_gus > 1.0
side = [(RAMP_FRONT, zf + LIP), (WALL_IN, z_rear + LIP), (WALL_IN, z_gus), (WALL_OUT, z_gus), (RAMP_FRONT, zf - RAMP_T)]
cheeks = yz_extrude(side, -RW - 2, -RW + 1) + yz_extrude(side, RW - 1, RW + 2)
ramp = slab + cheeks
# front-wall cut between the ribs, down to the ramp surface
# (stops 0.5 mm below the ramp surface and 0.5 mm inside the ribs so no faces coincide -> no slivers)
wall_cut = yz_extrude([(WALL_OUT - 1, zs_(WALL_OUT - 1) - 0.5), (WALL_IN + 0.5, zs_(WALL_IN + 0.5) - 0.5), (WALL_IN + 0.5, TOP + 5), (WALL_OUT - 1, TOP + 5)],
                      -RW + 1.5, RW - 1.5)
container_mod = (container - wall_cut) + ramp
print("ramp: front Y %.1f Z %.1f, %.0f deg, enters the container at Z %.1f" % (RAMP_FRONT, zf, RAMP_DEG, z_rear))
# screw holes for the pillars that sit under the container floor
for x, y in PILLARS:
    if y > WALL_OUT:
        container_mod = container_mod - cyl_z(HOLE_CLR, DECK_BOT - 1, DECK_BOT + 15, x, y, 24)

# ---------------------------------------------------------------- gripper
# Gripper local frame g: x = world X (jaw opening direction), y = depth (+ = away from robot, world -Y),
# z = up. Origin: midpoint between the two gear axes, y=0 on the front face of the servo plate.
M_GEAR, Z_T = 2.0, 14
R_P = M_GEAR * Z_T / 2            # 14
CD = 2 * R_P                      # centre distance 28
PA_X, PB_X = -R_P, R_P
G_Y0, G_T = 2.9, 7.0              # gear/jaw plane y range [2.9, 9.9]
BALL_R = 20.0
H_BALL = 42.0                     # ball centre below gear axes
BALL_Z = -H_BALL

def involute_gear(m, z, pa_deg=20.0, backlash=0.2, rot_deg=0.0, n_inv=10):
    pa = np.radians(pa_deg)
    r = m * z / 2; rb = r * np.cos(pa); ra = r + m; rf = r - 1.25 * m
    inv = lambda a: np.tan(a) - a
    half = np.pi / (2 * z) - backlash / (2 * r)
    pts = []
    radii = np.linspace(max(rb, rf), ra, n_inv)
    for k in range(z):
        c = 2 * np.pi * k / z + np.radians(rot_deg)
        flank = []
        for rr in radii:
            al = np.arccos(min(1.0, rb / rr))
            flank.append((rr, half + inv(pa) - inv(al)))
        # right flank (negative side) root->tip, then left flank tip->root
        seq = []
        if rf < rb: seq.append((rf, flank[0][1]))
        seq += flank
        right = [(rr, c - th) for rr, th in seq]
        left = [(rr, c + th) for rr, th in reversed(seq)]
        tooth = right + left
        pts += [(rr * np.cos(t_), rr * np.sin(t_)) for rr, t_ in tooth]
        # root arc to next tooth
        t_end = c + seq[0][1]; t_next = 2 * np.pi * (k + 1) / z + np.radians(rot_deg) - seq[0][1]
        for t_ in np.linspace(t_end, t_next, 4)[1:-1]:
            pts.append((rf * np.cos(t_), rf * np.sin(t_)))
    return cs_of(pts)

def stroke(points):
    """points: list of (x, z, r); union of hulls of consecutive circles (2D)."""
    acc = None
    for (x0, z0, r0), (x1, z1, r1) in zip(points[:-1], points[1:]):
        h = (CrossSection.circle(r0, 32).translate([x0, z0]) + CrossSection.circle(r1, 32).translate([x1, z1])).hull()
        acc = h if acc is None else acc + h
    return acc

def annular_sector(cx, cz, r_in, r_out, a0, a1, n=40):
    a = np.radians(np.linspace(a0, a1, n))
    outer = [(cx + r_out * np.cos(t_), cz + r_out * np.sin(t_)) for t_ in a]
    inner = [(cx + r_in * np.cos(t_), cz + r_in * np.sin(t_)) for t_ in a[::-1]]
    return cs_of(outer + inner)

def xz_extrude(cs, y0, y1):
    """2D (u=x, v=z) extruded along local y from y0 to y1."""
    m = cs.extrude(y1 - y0)
    M = np.array([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0]], float)   # (u,v,w)->(x=u, y=w+y0, z=v)
    return m.transform(M)

ball_disc = CrossSection.circle(BALL_R + 0.3, 96).translate([0, BALL_Z])
# left jaw (around pivot A at x=-14); contact pad from 150 deg to 215 deg around the ball centre
spine = stroke([(PA_X, 0.0, 6.0), (-27.0, -10.0, 4.5), (-27.5, -28.0, 4.0), (-25.0, -42.0, 3.5), (-21.5, -51.0, 3.0)])
pad = annular_sector(0.0, BALL_Z, BALL_R + 0.3, BALL_R + 6.0, 148.0, 215.0)
jaw2d_L = (spine + pad) - ball_disc
hub_clear = CrossSection.circle(R_P + M_GEAR + 0.5, 64).translate([PB_X, 0])     # never touch gear B
jaw2d_L = jaw2d_L - hub_clear
gearA = involute_gear(M_GEAR, Z_T, rot_deg=0.0).translate([PA_X, 0])
gearB = involute_gear(M_GEAR, Z_T, rot_deg=180.0 / Z_T).translate([PB_X, 0])
# gear B tooth phase: A has a tooth at 0 deg (towards B), B has a gap at 180 deg -> rotate by half pitch
jawA2d = gearA + jaw2d_L
jawB2d = gearB + jaw2d_L.mirror([1, 0])
jawA = xz_extrude(jawA2d, G_Y0, G_Y0 + G_T)
jawB = xz_extrude(jawB2d, G_Y0, G_Y0 + G_T)
# servo horn interface on gear A (back face): hub recess + cross-horn recess + pilot holes + centre screw
horn = (cyl_y(3.9, G_Y0 - 1, G_Y0 + 2.6, PA_X, 0)
        + box(PA_X - 10.5, PA_X + 10.5, G_Y0 - 1, G_Y0 + 1.8, -2.9, 2.9)
        + box(PA_X - 2.9, PA_X + 2.9, G_Y0 - 1, G_Y0 + 1.8, -10.5, 10.5))
for dx, dz in [(8, 0), (-8, 0), (0, 8), (0, -8)]:
    horn = horn + cyl_y(0.75, G_Y0 - 1, G_Y0 + G_T - 1.5, PA_X + dx, dz, 16)
horn = horn + cyl_y(1.25, G_Y0 - 1, G_Y0 + G_T + 1, PA_X, 0, 24)
jawA = jawA - horn
jawB = jawB - cyl_y(1.65, G_Y0 - 1, G_Y0 + G_T + 1, PB_X, 0, 24)  # M3 idler bolt

# SG90 servo (nominal): body 22.8 x 12.6 x 22.7, tabs 32.4 long 2.5 thick, top of tab 18 mm above base
SV_L, SV_W, SV_H = 22.8, 12.6, 22.7
SV_SHAFT_OFF = 6.0
SV_X0 = PA_X - SV_SHAFT_OFF                 # body end at shaft side
SV_X1 = SV_X0 + SV_L
SV_CX = (SV_X0 + SV_X1) / 2
PLATE_Y0, PLATE_Y1 = -3.0, 0.0
SV_TOP_Y = PLATE_Y0                         # servo top face against plate back
SV_BOT_Y = SV_TOP_Y - SV_H
TAB_TOP_Y = SV_BOT_Y + 18.0
TAB_HOLE_DX = 13.9
servo = (box(SV_X0, SV_X1, SV_BOT_Y, SV_TOP_Y, -SV_W / 2, SV_W / 2)
         + box(SV_CX - 16.2, SV_CX + 16.2, TAB_TOP_Y - 2.5, TAB_TOP_Y, -SV_W / 2, SV_W / 2)
         + cyl_y(5.9, SV_TOP_Y, SV_TOP_Y + 4.0, PA_X, 0) + cyl_y(2.4, SV_TOP_Y, SV_TOP_Y + 6.5, PA_X, 0)
         + cyl_y(2.8, SV_TOP_Y, SV_TOP_Y + 4.0, PA_X + 8, 0))

FR_X0, FR_X1, FR_Z0, FR_Z1 = -34.0, 24.0, -12.0, 18.0
frame = box(FR_X0, FR_X1, PLATE_Y0, PLATE_Y1, FR_Z0, FR_Z1)
frame = frame - (box(PA_X, PA_X + 8, PLATE_Y0 - 1, PLATE_Y1 + 1, -6.3, 6.3)
                 + cyl_y(6.3, PLATE_Y0 - 1, PLATE_Y1 + 1, PA_X, 0) + cyl_y(6.3, PLATE_Y0 - 1, PLATE_Y1 + 1, PA_X + 8, 0))
frame = frame + cyl_y(4.5, PLATE_Y1 - 0.01, G_Y0 - 0.2, PB_X, 0)        # idler spacer boss
frame = frame - cyl_y(1.65, PLATE_Y0 - 1, G_Y0 + 1, PB_X, 0, 24)        # M3 idler bolt hole
for sx in (-1, 1):
    hx = SV_CX + sx * TAB_HOLE_DX
    post = box(hx - 2.6, hx + 2.6, TAB_TOP_Y, PLATE_Y0 + 0.01, -SV_W / 2, SV_W / 2)
    post = post - cyl_y(0.9, TAB_TOP_Y - 1, PLATE_Y0 - 1.5, hx, 0, 16)
    frame = frame + post
# servo cradle: two side walls hugging the body (z = +/-W/2) to resist torque
cradle = (box(SV_X0 - 0.3, SV_X1 + 0.3, SV_BOT_Y + 4, PLATE_Y0 + 0.01, SV_W / 2 + 0.25, SV_W / 2 + 2.25)
          + box(SV_X0 - 0.3, SV_X1 + 0.3, SV_BOT_Y + 4, PLATE_Y0 + 0.01, -SV_W / 2 - 2.25, -SV_W / 2 - 0.25))
# (no tab slot: the SG90 tabs are no wider than the body, so they clear the cradle walls)
frame = frame + cradle

# Servo on the FRONT side of the plate (away from the robot), jaws + gears facing the robot,
# so a camera in the middle of the chassis looks straight at the jaws and the ball.
SERVO_FRONT = True
JAW_YC = G_Y0 + G_T / 2
if SERVO_FRONT:
    frame, servo, jawA, jawB = (m.mirror([0, 1, 0]) for m in (frame, servo, jawA, jawB))
    PLATE_Y0, PLATE_Y1 = 0.0, 3.0
    JAW_YC = -JAW_YC

# ---- hinge, hanger.  Hinge-relative world coords: Yr (+ = backwards, toward robot), Zr.
GEAR_ZR = -78.5                  # gear axes below the hinge axis
HB_YR = (-43.0, -37.0)           # hanger bar band (in front of the arm's cross-bar sweep)
FOOT_Z = (18.0, 23.5)            # local z band of the foot bar above gears
TUBE_R = 9.0
TUBE_HALF = 64.6                 # arm plates' inner faces at |X| = 65

BORE_R = 9.35                   # hanger bore on the 18 mm hinge tube (free running)
BOSS_R = 14.0
def build_gripper_static(y0w):
    """y0w: hinge-relative Yr of the gripper local origin. local y = y0w - Yr.
    Returns the swinging hanger (frame part) and the fixed hinge tube centre (hy, hz)."""
    ly = lambda yr: y0w - yr
    hz = -GEAR_ZR              # hinge axis local z
    hy = ly(0.0)              # hinge axis local y
    bar_y0, bar_y1 = ly(HB_YR[1]), ly(HB_YR[0])
    W = 12.0
    bar = box(-W, W, bar_y0, bar_y1, FOOT_Z[0], hz + 8.0)
    foot = box(-W, W, PLATE_Y0, bar_y1, FOOT_Z[0], FOOT_Z[1])
    top = box(-W, W, hy, bar_y1, hz - 8.0, hz + 8.0)
    boss = cyl_x(BOSS_R, -W, W, hy, hz)
    gus = box(-W, W, PLATE_Y0, PLATE_Y0 + 3, FR_Z1 - 0.01, FOOT_Z[1])
    hanger = bar + foot + top + boss + gus
    hanger = hanger - cyl_x(BORE_R, -W - 1, W + 1, hy, hz)
    return hanger, (hy, hz)

def hinge_tube(hy, hz):
    t_ = cyl_x(TUBE_R, -TUBE_HALF, TUBE_HALF, hy, hz)
    t_ = t_ - cyl_x(1.25, -TUBE_HALF - 1, TUBE_HALF + 1, hy, hz, 24)            # M3 self-tap pilot through
    t_ = t_ - cyl_x(5.15, -TUBE_HALF - 1, -TUBE_HALF + 10, hy, hz) - cyl_x(5.15, TUBE_HALF - 10, TUBE_HALF + 1, hy, hz)
    return t_

def hinge_sleeve(hy, hz, side):
    x0, x1 = 12.4, TUBE_HALF - 0.1
    sl = cyl_x(12.0, x0, x1, hy, hz) - cyl_x(BORE_R, x0 - 1, x1 + 1, hy, hz)
    return sl if side > 0 else sl.mirror([1, 0, 0])

def hinge_cap(hy, hz, side):
    # flange outside arm plate, journal in 28 mm hole, spigot into tube socket. side=+1 / -1
    x_in = TUBE_HALF
    j = cyl_x(13.75, x_in, 70.3, hy, hz)                  # journal 27.5 in 28.0 hole
    f = cyl_x(17.0, 70.3, 72.8, hy, hz)
    s = cyl_x(5.0, x_in - 9.5, x_in + 0.01, hy, hz)
    c = j + f + s
    c = c - cyl_x(1.7, x_in - 11, 73, hy, hz, 24) - cyl_x(3.1, 71.2, 73, hy, hz, 24)
    if side < 0:
        c = c.mirror([1, 0, 0])
    return c

def com(parts):
    tot = 0; mom = np.zeros(3)
    for m, dens in parts:
        tm = to_tm(m); v = tm.volume * dens
        tot += v; mom += tm.center_mass * v
    return mom / tot, tot

PLA = 1.24e-3 * 0.55       # g/mm3, ~40% infill + walls
SERVO_DENS = 9.0 / servo.volume()
ball_local = Manifold.sphere(BALL_R, 64).translate([0, JAW_YC, BALL_Z])
BALL_G = 0.0

# balance: find y0w so that the empty gripper's CoM lies under the hinge (local y == hy)
def balance_err(y0w):
    hanger, (hy, hz) = build_gripper_static(y0w)
    parts = [(frame + hanger, PLA), (jawA, PLA), (jawB, PLA), (servo, SERVO_DENS)]
    c, mass = com(parts)
    return c[1] - hy, mass, c

lo, hi = -40.0, 80.0
for _ in range(30):
    mid = (lo + hi) / 2
    e, mass, c = balance_err(mid)
    if e > 0: lo = mid
    else: hi = mid
Y0W = (lo + hi) / 2
e, mass, cg = balance_err(Y0W)
hanger, (HY, HZ) = build_gripper_static(Y0W)
print("gripper balanced: origin Yr=%.2f  hinge local y=%.2f  CoM err=%.3f  est. mass %.1f g  jaw centre Yr=%.2f"
      % (Y0W, HY, e, mass, Y0W - JAW_YC))
gripper_frame = frame + hanger
capR, capL = hinge_cap(HY, HZ, 1), hinge_cap(HY, HZ, -1)
tube = hinge_tube(HY, HZ)
sleeveR, sleeveL = hinge_sleeve(HY, HZ, 1), hinge_sleeve(HY, HZ, -1)

def jaw_pose(alpha_deg):
    """alpha>0 opens the jaws (rotates about each gear axis)."""
    a = alpha_deg
    # local y axis is the rotation axis.  Rotate about y: manifold rotate([0, ang, 0]) maps x->z?
    A = jawA.translate([-PA_X, 0, 0]).rotate([0, a, 0]).translate([PA_X, 0, 0])
    B = jawB.translate([-PB_X, 0, 0]).rotate([0, -a, 0]).translate([PB_X, 0, 0])
    return A, B

# determine the rotate sign that opens (moves jaw A bottom to -x)
A_test, _ = jaw_pose(20)
if A_test.bounding_box()[0] > jawA.bounding_box()[0]:
    _jp = jaw_pose
    jaw_pose = lambda a: _jp(-a)

# local -> F (hinge relative): x_F = -x_l ; Y_F = hingeY + (y0w - y_l)  ; Z_F = hingeZ + (z_l - hz)
def local_to_F(m, hinge_yz):
    hy_, hz_ = hinge_yz
    M = np.array([[-1, 0, 0, 0], [0, -1, 0, hy_ + HY], [0, 0, 1, hz_ - HZ]], float)
    return m.transform(M)

# ---------------------------------------------------------------- arm poses
def arm_pose(theta_deg):
    """Return (arm manifold in F, hinge (Y,Z)) for arm angle above horizontal."""
    d = theta_deg - ARM_A0
    # rotating "up" = tip goes from -Y towards +Z: rotation about +X by -d? check numerically
    am = to_mf(arm_tm).translate([0, -PIVOT[0], -PIVOT[1]])
    am = am.rotate([d * SIGN, 0, 0]).translate([0, PIVOT[0], PIVOT[1]])
    ang = np.radians(theta_deg)
    tip = (PIVOT[0] - ARM_L * np.cos(ang), PIVOT[1] + ARM_L * np.sin(ang))
    return am, tip
SIGN = -1   # rotating about +X by -d raises the tip (verified in check2.py)

BALL_ZR = GEAR_ZR + BALL_Z
THETA_GRAB = float(np.degrees(np.arcsin(((GROUND + BALL_R) - BALL_ZR - PIVOT[1]) / ARM_L)))
print("ball centre below hinge %.1f mm; grab arm angle %.2f deg" % (-BALL_ZR, THETA_GRAB))

def gripper_at(theta, alpha=0.0, with_ball=True):
    _, tip = arm_pose(theta)
    A, B = jaw_pose(alpha)
    parts = {"frame": gripper_frame, "jawA": A, "jawB": B, "servo": servo, "capR": capR, "capL": capL,
             "tube": tube, "sleeveR": sleeveR, "sleeveL": sleeveL}
    if with_ball: parts["ball"] = ball_local
    return {k: local_to_F(v, tip) for k, v in parts.items()}

# ---------------------------------------------------------------- export
static = {"deck": deck_mod, "layer2": layer2, "container": container_mod, "spacers": spacers, "cam_riser": cam_riser}
drive_mf = [to_mf(b) if b.is_watertight else None for b in drive]

def save(m, name, M=None):
    tm = to_tm(m) if isinstance(m, Manifold) else m.copy()
    if M is not None: tm.apply_transform(M)
    tm.export(os.path.join(OUT, name))
    return tm

import pickle
state = dict(ARM_A0=ARM_A0, ARM_L=ARM_L, PIVOT=PIVOT.tolist(), GROUND=GROUND, THETA_GRAB=THETA_GRAB,
             DECK_BOT=DECK_BOT, L_BOT=L_BOT, Y0W=Y0W, HY=HY, HZ=HZ, mass=mass, ZF=zf, RAMP_FRONT=RAMP_FRONT,
             fix=fix.tolist())
json.dump(state, open(os.path.join(OUT, "state.json"), "w"), indent=1)

# keep python objects for analysis scripts
G = dict(static=static, drive=drive, board=board, arm_pose=arm_pose, gripper_at=gripper_at, to_tm=to_tm,
         to_mf=to_mf, box=box, jaw_pose=jaw_pose, local_to_F=local_to_F, gripper_frame=gripper_frame,
         jawA=jawA, jawB=jawB, servo=servo, capR=capR, capL=capL, tube=tube, sleeveR=sleeveR, spacer=spacer, ROT=ROT, ball_local=ball_local, ramp=ramp,
         state=state)
