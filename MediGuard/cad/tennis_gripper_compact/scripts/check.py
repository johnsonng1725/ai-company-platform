"""Checks: validity, mass, interference, mesh, ball, pitch sweep, jaw/servo fit. Run: SEG=48 python check.py"""
import itertools, time
from build import *

t0 = time.time()
def vol(m): return m.volume() if not m.is_empty() else 0.0
def overlap(a, b): return vol(a ^ b)

parts = {"plate": plate(), "lug_R": lug_R(), "pinion": pinion(), "jaw_L": jaw_L(), "finger_L": finger_L(),
         "bracket": bracket_local()}
for n, m in parts.items():
    bb = m.bounding_box()
    print(f"{n:9s} status={m.status()} genus={m.genus():3d} vol={m.volume()/1000:5.2f} cm3 "
          f"size={bb[3]-bb[0]:.1f} x {bb[4]-bb[1]:.1f} x {bb[5]-bb[2]:.1f}")
print(f"travel {XF_OPEN-XF_CLOSED:.1f} mm/finger = {pinion_angle(XF_OPEN):.1f} deg servo; contact at xf={XF_CONTACT:.2f} "
      f"({pinion_angle(XF_CONTACT):.1f} deg); gap closed/open {2*XF_CLOSED:.0f}/{2*XF_OPEN:.0f} mm")
print(f"ball centre z={Z_BALL}, tips z={Z_TIP}, pitch axis z={Z_AXIS}, arm {Z_BALL-Z_AXIS:.1f} mm")

print("\n-- interference (mm3) --")
for name, xf in (("closed", XF_CLOSED), ("contact", XF_CONTACT), ("open", XF_OPEN)):
    A = assembly(xf, with_ball=(name == "contact"))
    keys = [k for k in A if k not in ("bracket", "mg90s_x2")]
    bad = []
    for a, b in itertools.combinations(keys, 2):
        if {a, b} in ({"pinion", "sg_horn"}, {"sg90", "sg_horn"}):
            continue
        v = overlap(A[a][0], A[b][0])
        if v > 0.05:
            bad.append((v, a, b))
    print(f"{name:8s}: " + (", ".join(f"{a}/{b}={v:.2f}" for v, a, b in sorted(bad, reverse=True)) or "clear"))

print("\n-- pinion / rack along travel (overlap must be ~0, gap small) --")
for xf in np.linspace(XF_CLOSED - 1.5, XF_OPEN + 0.5, 9):
    pa = pinion_angle(xf); p = pinion().rotate([0, 0, pa])
    jl, jr = at_xf(jaw_L(), xf, -1), at_xf(jaw_R(), xf, +1)
    print(f"xf={xf:5.1f} ang={pa:6.1f}  L={overlap(p, jl):.3f} R={overlap(p, jr):.3f}  gapL={p.min_gap(jl, 2):.3f} gapR={p.min_gap(jr, 2):.3f}")

print("\n-- over-close stop: rack end vs other jaw --")
for xf in (XF_CLOSED, XF_CLOSED - 1.5, XF_CLOSED - 2.5):
    print(f"xf={xf}: rack_L/jaw_R overlap {overlap(at_xf(jaw_L(), xf, -1), at_xf(jaw_R(), xf, +1)):.2f}")

print("\n-- ball --")
A = assembly(XF_OPEN, with_ball=False)
fing = A["finger_L"][0] + A["finger_R"][0]
for dz in (40, 20, 0):
    print(f"lowering into open jaws, centre z={Z_BALL+dz:.1f}: overlap {overlap(fing, ball(0, Z_BALL+dz)):.2f}")
print("clearance per side when open:", round(XF_OPEN - BALL_R, 2), "mm (nominal), ", round(XF_OPEN - 34.3, 2), "(68.6 ball)")
A = assembly(XF_CONTACT + 0.2, with_ball=True)
mech = union([A[k][0] for k in A if k not in ("ball", "bracket", "mg90s_x2", "mg_horns")])
print("ball to mechanism gap @contact:", round(A["ball"][0].min_gap(mech, 10), 2))

print(f"\n-- jaw on rails ({GUIDE}) --")
J = jaw_L(); P = plate()
T = tubes_L() if GUIDE == "ptfe" else None
G = J + T if T is not None else J
print("jaw/plate overlap", round(overlap(G, P), 3), " min gap", round(G.min_gap(P, 2), 3))
for d, v in (("up", [0, 0, 1]), ("down", [0, 0, -1]), ("+y", [0, 1, 0])):
    for s_ in np.arange(0.02, 1.0, 0.02):
        if overlap(G.translate([c * s_ for c in v]), P) > 0.005:
            print(f"  play {d}: {s_-0.02:.2f} mm"); break
jb = J.bounding_box()
L_guide = SK_IN + CA_OUT
h_arm = Z_BALL - (RACK_Z0 + CAR_Z1) / 2
for mu, what in ((0.15, "PTFE on PLA"), (0.25, "PETG on PLA"), (0.35, "PLA on PLA")):
    eff = 1 / (1 + 2 * mu * h_arm / L_guide)
    print(f"  {what:12s} mu~{mu}: guide {L_guide:.0f} mm vs jam limit {2*mu*h_arm:.0f} mm -> "
          f"{'ok' if L_guide > 2*mu*h_arm else 'JAMS'}, ~{eff*100:.0f}% of rack force reaches the ball")
A = assembly(XF_CLOSED - 2.0, with_ball=False)
print("skirts at the over-close stop (xf-2): jaw_L/jaw_R overlap", round(overlap(A["jaw_L"][0] ^ box(-60, 60, -30, 30, -5, 8.2), A["jaw_R"][0]), 3),
      " skirt-end gap", round(2 * (XF_CLOSED - 2.0 - SK_IN), 1), "mm")

print("\n-- pitch sweep --")
br = to_gripper(bracket_local()) + to_gripper(mg90s_pair_local())
mov = assembly(XF_CLOSED, with_ball=True)
moving = union([mov[k][0] for k in mov if k not in ("bracket", "mg90s_x2")])
ok = [(d, overlap(pitch_rot(moving, d), br)) for d in range(-150, 151, 5)]
free = [d for d, v in ok if v < 0.5]
print("collision-free:", min(free), "..", max(free), " (contiguous check:", all(v < 0.5 for d, v in ok if min(free) <= d <= max(free)), ")")
print(f"done {time.time()-t0:.1f}s")

print("\n-- SG90 on its posts --")
P, S = plate(), sg90()
print("sg90/plate overlap", round(overlap(P, S), 3), " gap", round(P.min_gap(S, 3), 2),
      f"(tabs sit on the posts); case top z={SG_TOP:.1f}, horn arms z={FL_Z0:.1f}, plate underside z={-PT}")

print("\n-- pitch bracket vs MG90S, horn span --")
bk, sv = bracket_local(), mg90s_pair_local()
print("seated overlap:", round(overlap(bk, sv), 2))
for sx in (-1, 1):
    one = sv ^ (box(0, 60, -60, 60, -60, 60) if sx > 0 else box(-60, 0, -60, 60, -60, 60))
    hits = [d for d in range(1, 21) if overlap(bk, one.translate([sx * d, 0, 0])) > 0.01]
    print(f"servo {'+X' if sx > 0 else '-X'} slides in:", "clear" if not hits else f"hits at {hits} mm")
hb = mg_horns_local().bounding_box()
print(f"horn face to horn face {hb[3]-hb[0]:.2f} mm; slot floor to slot floor {2*XH:.2f} mm; "
      f"case bottoms {2*X_CASE_BOT:.1f} mm apart (spine {SPINE_T})")
lr = lug_R(); print("horns vs lugs:", round(overlap(to_gripper(mg_horns_local()), lug_L() + lr), 3))
