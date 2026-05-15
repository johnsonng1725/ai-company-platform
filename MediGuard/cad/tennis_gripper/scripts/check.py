"""Sanity + interference checks. Run: SEG=48 python check.py"""
import itertools, math, time
from build import *

t0 = time.time()

def vol(m):
    return m.volume() if not m.is_empty() else 0.0

def overlap(a, b):
    return vol(a ^ b)

parts = {n: f() for n, f in [("housing", housing), ("cover", cover), ("pinion", pinion), ("rack_L", rack_L),
                             ("finger_R", finger_R), ("bracket", bracket_local)]}
for n, m in parts.items():
    bb = m.bounding_box()
    print(f"{n:10s} status={m.status()} genus={m.genus():3d} vol={m.volume()/1000:6.1f} cm3  "
          f"bbox={[round(v,1) for v in bb]}")
print(f"  (build {time.time()-t0:.1f}s)")

PLA = 1.24e-3  # g/mm3, assume ~45 % effective fill for mass estimate
fill = 0.45
mass = (vol(parts["housing"]) + vol(parts["cover"]) + vol(parts["pinion"]) + 2 * vol(parts["rack_L"]) +
        2 * vol(parts["finger_R"])) * PLA * fill + 9 + 6   # + SG90 + screws
print(f"moving gripper mass ~{mass:.0f} g (+ ball 58 g)")
arm = Z_BALL - Z_AXIS
print(f"pitch axis -> ball centre {arm:.1f} mm; static torque w/ ball ~{(mass+58)/1000*arm/10:.2f} kg*cm")
print(f"travel per finger {XF_OPEN-XF_CLOSED:.1f} mm = pinion {pinion_angle(XF_OPEN):.1f} deg; "
      f"contact at xf={XF_CONTACT:.1f} ({pinion_angle(XF_CONTACT):.1f} deg)")
print(f"jaw gap open {2*XF_OPEN:.1f} vs ball {2*BALL_R:.1f}; finger tip above ground when ball on floor: "
      f"{BALL_R - JAW_HH:.1f} mm")

print("\n-- interference in the gripper (mm^3) --")
for name, xf in (("closed", XF_CLOSED), ("contact", XF_CONTACT), ("open", XF_OPEN)):
    A = assembly(xf, with_ball=(name == "contact"))
    keys = [k for k in A if k not in ("bracket", "mg90s_x2")]
    worst = []
    for a, b in itertools.combinations(keys, 2):
        if {a, b} in ({"pinion", "sg_horn"},):
            continue
        v = overlap(A[a][0], A[b][0])
        if v > 0.5:
            worst.append((v, a, b))
    print(f"{name:8s}: " + (", ".join(f"{a}/{b}={v:.1f}" for v, a, b in sorted(worst, reverse=True)) or "clear"))

# pinion / rack mesh along the travel
print("\n-- pinion-rack overlap along travel --")
for xf in np.linspace(XF_CLOSED, XF_OPEN, 8):
    pa = pinion_angle(xf)
    p = pinion().rotate([0, 0, pa])
    rl, rr = at_xf(rack_L(), xf, -1), at_xf(rack_R(), xf, +1)
    print(f"xf={xf:5.1f}  ang={pa:6.1f}  L={overlap(p, rl):.2f}  R={overlap(p, rr):.2f}")

# ball must pass the open jaws (lowering straight down from above the tips)
print("\n-- ball lowering into open jaws --")
A = assembly(XF_OPEN, with_ball=False)
fingers = A["finger_L"][0] + A["finger_R"][0]
for dz in (80, 60, 40, 20, 0):
    print(f"ball centre z={Z_BALL+dz:5.1f}: overlap {overlap(fingers, ball(0, Z_BALL + dz)):.1f}")

# clearance gap at contact (ball vs fingers) and min gap at closed (squeeze reserve)
A = assembly(XF_CONTACT + 0.4, with_ball=True)
fing = A["finger_L"][0] + A["finger_R"][0]
print("gap ball-hooks/fingers @contact+0.4:", round(A["ball"][0].min_gap(fing, 10), 2))
A2 = assembly(XF_CONTACT, with_ball=False)
fing2 = A2["finger_L"][0] + A2["finger_R"][0]
for dz in (2, 4, 6):
    print(f"ball pulled {dz} mm toward the tips while gripped -> hook overlap {overlap(fing2, ball(0, Z_BALL + dz)):.0f} mm3 (blocked if > 0)")
print("hook-tip clearance to ball when open (per side):", round(XF_OPEN - HOOK_D - BALL_R, 1), "mm")
print("gap ball-fingers @contact+0.4:", round(A["ball"][0].min_gap(A["finger_R"][0], 5), 2))

print("\n-- pitch sweep (gripper vs bracket + 2x MG90S) --")
br = to_gripper(bracket_local()) + to_gripper(mg90s_pair_local())
mov0 = assembly(XF_CLOSED, with_ball=True)
moving = union([mov0[k][0] for k in mov0 if k not in ("bracket", "mg90s_x2")])
ok = []
for deg in range(-150, 151, 5):
    v = overlap(pitch_rot(moving, deg), br)
    ok.append((deg, v))
free = [d for d, v in ok if v < 0.5]
print("collision-free pitch angles:", min(free), "..", max(free))
print("first hits:", [(d, round(v)) for d, v in ok if v >= 0.5][:3], [(d, round(v)) for d, v in ok if v >= 0.5][-3:])
gap0 = pitch_rot(moving, 0).min_gap(br, 10)
print("min gap at pitch 0:", round(gap0, 2))
# horn (moves with gripper) vs MG case at 0 should be touching the hub only
print(f"horn faces x=+-{XH:.2f}, lugs {LUG_IN:.1f}..{LUG_OUT:.1f}, tab plates {X_PL0:.2f}..{X_PL1:.2f}, axis z={Z_AXIS}")
print(f"done {time.time()-t0:.1f}s")

print("\n-- bracket vs MG90S (seated, and sliding in along X incl. cable exit) --")
bk, sv = bracket_local(), mg90s_pair_local()
print("seated overlap:", round(overlap(bk, sv), 2))
for sx in (-1, 1):
    one = sv ^ (box(0, 60, -60, 60, -60, 60) if sx > 0 else box(-60, 0, -60, 60, -60, 60))
    hits = [d for d in range(1, 21) if overlap(bk, one.translate([sx * d, 0, 0])) > 0.01]
    print(f"servo {'+X' if sx > 0 else '-X'} insertion path:", "clear" if not hits else f"hits at {hits} mm")
print(f"tab-plate opening {MG['L']+0.5:.1f} mm, {MG['L']+0.25+CABLE_STUB+0.3:.2f} mm at the cable notch ({CABLE_W:.0f} mm wide)")
