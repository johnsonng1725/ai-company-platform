"""Checks for the rigid gripper. Run: SEG=48 python check.py"""
import itertools
from build import *
def vol(m): return m.volume() if not m.is_empty() else 0.0
def ov(a, b): return vol(a ^ b)
FR, JL, GL, FL_, PI, BK = frame(), jaw_L(), gib_L(), finger_L(), pinion(), bracket_local()
print("-- parts --")
for n, m in dict(frame=FR, jaw=JL, gib=GL, finger=FL_, pinion=PI, bracket=BK).items():
    bb = m.bounding_box()
    print(f"{n:8s} {m.status()} pieces={len(m.decompose())} {m.volume()/1000:5.2f} cm3  {bb[3]-bb[0]:.1f} x {bb[4]-bb[1]:.1f} x {bb[5]-bb[2]:.1f}")
print("\n-- interference (mm3); threads into plastic are expected and skipped --")
skip = [{"pinion","sg_horn"},{"sg90","sg_horn"},{"frame","stops"},{"jaw_L","bolts_L"},{"jaw_R","bolts_R"}]
for name, xf in (("over-close", 28.2), ("closed", XF_CLOSED), ("contact", XF_CONTACT), ("open", XF_OPEN)):
    A = assembly(xf, with_ball=(name == "contact"))
    ks = [k for k in A if k not in ("bracket", "mg90s_x2")]
    bad = [(round(ov(A[a][0], A[b][0]), 2), a, b) for a, b in itertools.combinations(ks, 2) if {a, b} not in skip]
    print(f"{name:10s}", [b for b in bad if b[0] > 0.05] or "clear")
fb = finger_bolts_L()
print("finger bolts + nuts vs jaw:", round(ov(fb, JL), 3), " vs finger:", round(ov(fb, FL_), 3))
print("\n-- mesh --")
for xf in np.linspace(28.5, 39.5, 6):
    p = PI.rotate([0, 0, pinion_angle(xf)]); a, b = at_xf(JL, xf, -1), at_xf(JL.rotate([0, 0, 180]), xf, 1)
    print(f"xf={xf:.1f} overlap {ov(p,a):.3f}/{ov(p,b):.3f}  gap {p.min_gap(a,2):.3f}/{p.min_gap(b,2):.3f}")
print("\n-- slide play --")
def play(m, v):
    for s in np.arange(0.01, 1, 0.01):
        if ov(m.translate([c*s for c in v]), FR) > 0.02: return round(s-0.01, 2)
    return ">1"
loose = JL
print("jaw alone, gib screws backed off: up", play(loose,(0,0,1)), "down", play(loose,(0,0,-1)), "+y", play(loose,(0,1,0)), "-y", play(loose,(0,-1,0)))
tight = JL + GL
print("gib seated:                       up", play(tight,(0,0,1)), "down", play(tight,(0,0,-1)), "+y", play(tight,(0,1,0)), "-y", play(tight,(0,-1,0)))
print("\n-- stops --")
st = stop_screws()
for xf in (39.0, 39.6, 39.8): print(f"open stop xf={xf}: {ov(at_xf(JL+FL_, xf, -1), st):.3f}")
for xf in (28.2, 27.8): print(f"close stop xf={xf}: {ov(at_xf(JL, xf, -1), at_xf(JL.rotate([0,0,180]), xf, 1)):.3f}")
print("\n-- assembly paths --")
gl = gib_L(False)
print("gib backed off vs jaw / rail:", round(ov(gl, JL), 3), round(ov(gl, FR), 3))
print("jaw+gib slides on from the end:", max(ov((JL + gl).translate([-d, 0, 0]), FR) for d in range(0, 60, 4)).__round__(3))
print("jaw+gib+finger slides on from the end:", round(max(ov((JL + gl + FL_).translate([-d, 0, 0]), FR) for d in range(0, 60, 4)), 3))
print("finger drops in from above with the jaw fitted:", round(max(ov(FL_.translate([-0.05, 0, d]), JL + FR) for d in range(0, 24, 3)), 3))
print("finger screwdriver path clear:", round(ov(cyl_x(3.1, -90, -38, FB_Y, FB_Z), FR + JL + BK), 3))
sv = sg90()
print("servo goes in from below:", round(max(ov(sv.translate([0, 0, -d]), FR) for d in range(0, 40, 3)), 3), " cheek gap", round(FR.min_gap(sv ^ box(-4, 15, -9, 9, -30, -13), 2), 2))
h = to_gripper(mg_horns_local())
print("stop screw head + screwdriver from below:", round(ov(cyl_z(3.1, -90, -PT, ST_X, 0), FR), 3))
print("gib screwdriver path:", round(ov(cyl_z(3.0, 0, 60, seg=24).rotate([-90, 0, 0]).translate([-XF_CLOSED + GIB_SX[1], GB_Y1 + 0.1, TUBE_Z]), FR + JL), 3))
print("horns slide up the slots:", round(max(ov(h.translate([0, 0, -d]), FR) for d in range(0, 40, 3)), 3))
print("\n-- ball --")
A = assembly(XF_OPEN, with_ball=False); f2 = A["finger_L"][0] + A["finger_R"][0]
print("into open jaws:", [round(ov(f2, ball(0, Z_BALL + d)), 2) for d in (40, 20, 0)])
A = assembly(XF_CONTACT + 0.2); print("ball to mechanism:", round(A["ball"][0].min_gap(union([A[k][0] for k in ("frame","jaw_L","jaw_R","pinion")]), 10), 2))
print("\n-- pitch sweep --")
br = to_gripper(BK) + to_gripper(mg90s_pair_local())
for nm, x in (("closed", XF_CLOSED), ("open", XF_OPEN)):
    mv = assembly(x, with_ball=nm == "closed"); m = union([mv[k][0] for k in mv if k not in ("bracket", "mg90s_x2")])
    ok = [d for d in range(-150, 151, 5) if ov(pitch_rot(m, d), br) < 0.5]
    print(nm, min(ok), "..", max(ok), "contiguous", len(ok) == (max(ok) - min(ok)) // 5 + 1)
