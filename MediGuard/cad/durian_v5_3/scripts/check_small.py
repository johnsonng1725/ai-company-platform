"""Motion and clearance checks for the 1:3.64 durian robot."""
import numpy as np, trimesh
from build_small import *

def ws(names, parts):
    return union([m for n, m, c in parts if n in names])

STATIC = {"kit", "deck_front", "deck_rear", "tower_L", "tower_R", "hopper", "hopper_servo", "hopper_servo_bracket", "hopper_hinge_R"}
ARM = {"boom_L", "boom_R", "link_L", "link_R", "coupler_L", "coupler_R", "curl_servo", "crossbar", "cam_housing", "esp32cam"}
LOADER = {"bucket", "pitch_servo", "gate_servo", "gate", "gate_hub", "snap_cup", "ejector_fin", "ball"}
report = {}

# 1. arm sweep, gripper level (th2 = 0) and stowed up (th2 = 90): moving vs static, loader vs arm members
worst = {}
for th2 in (0.0, 60.0):
    for th in np.arange(POSES["ground"], POSES["dump"] + 0.01, 1.0):
        P = pose(th, th2=th2, held=True)
        st, arm, ld = ws(STATIC, P), ws(ARM, P), ws(LOADER, P)
        syr = ws({"syringe_L", "syringe_R"}, P)
        for k, (a, b) in {"arm/loader vs robot": (arm + ld, st), "loader vs arm": (ld, ws(ARM - {"curl_servo"}, P)),
                          "syringes vs robot+loader": (syr, st - ws({"kit"}, P) + ld + ws({"coupler_L", "coupler_R", "crossbar"}, P))}.items():
            g = a.min_gap(b, 15)
            if g < worst.get(k, (1e9,))[0]: worst[k] = (round(g, 1), round(float(th), 1), th2)
        gz = ld.bounding_box()[2]
        if gz < worst.get("loader above ground", (1e9,))[0]: worst["loader above ground"] = (round(gz, 1), round(float(th), 1), th2)
report["arm sweep (min gap mm, at arm deg, pitch)"] = worst

# 2. cup pitch sweep at the catch pose (-62..+112): cup vs everything, ball vs everything but the fin, cup slot vs fin
w2 = {}
for th2 in np.arange(PITCH_MIN, PITCH_MAX + 0.01, 2.0):
    P = pose(POSES["catch"], th2=th2, held=True)
    other = ws({"bucket", "gate", "gate_servo", "gate_hub", "pitch_servo", "coupler_L", "coupler_R", "crossbar", "cam_housing", "esp32cam", "curl_servo"}, P)
    for k, (a, b) in {"cup vs bucket/arm/camera": (ws({"snap_cup"}, P), other), "ball vs bucket/arm/camera": (ws({"ball"}, P), other),
                      "cup slot vs fin": (ws({"snap_cup"}, P), ws({"ejector_fin"}, P))}.items():
        g = a.min_gap(b, 10)
        if g < w2.get(k, (1e9,))[0]: w2[k] = (round(g, 2), float(th2))
    if th2 < 74:
        g = ws({"ball"}, P).min_gap(ws({"ejector_fin"}, P), 10)
        if g < w2.get("ball vs fin before the push", (1e9,))[0]: w2["ball vs fin before the push"] = (round(g, 2), float(th2))
report["pitch sweep (min gap mm, at pitch)"] = w2
report["ball pushed out (mm) at pitch 70/80/90/100/104/112"] = [round(eject_s(a), 1) for a in (70, 80, 90, 100, 104, 112)]
_e = np.array(EJECT); _d = np.diff(_e[:, 1]) / np.radians(np.diff(_e[:, 0]))
report["push lever while the petals hold (max ds/dpitch, mm/rad)"] = round(float(_d[_e[1:, 1] < 13.6].max()), 1)
P = pose(POSES["catch"], th2=PITCH_MAX, held=True); d = {n: m for n, m, c in P}
bb = d["ball"].bounding_box(); bk = d["bucket"].bounding_box()
report["released at +112: ball bottom above the bucket floor / ball centre behind the front wall (mm)"] = (round(bb[2] - (bk[2] + B_T), 1), round(bk[4] - B_T - (bb[1] + bb[4]) / 2, 1))

# 3. ground pose: ball on the ground, jaws open 0..30 clear of the ground
P = pose(POSES["ground"], th2=-62, held=True)
bb = ws({"ball"}, P).bounding_box()
report["ground pose: ball bottom Z (mm)"] = round(bb[2], 2)
report["ground pose: lowest cup Z (mm)"] = round(ws({"snap_cup"}, P).bounding_box()[2], 1)
report["ground pose: coupler/bucket to kit gap"] = round(ws(ARM | LOADER, P).min_gap(ws({"kit"}, P), 30), 1)

# 4. dump: curl 0..35 with the gate opening, at the dump arm angle
w4 = {}
for curl in np.arange(0, DUMP_CURL + 0.01, 2.5):
    P = pose(POSES["dump"], th2=0, curl=curl)
    ld = ws({"bucket", "gate", "gate_servo", "gate_hub", "pitch_servo", "snap_cup", "ejector_fin"}, P)
    for k, other in {"vs arm": ws(ARM, P), "vs hopper+robot": ws(STATIC, P)}.items():
        g = ld.min_gap(other, 15)
        if g < w4.get(k, (1e9,))[0]: w4[k] = (round(g, 1), float(curl))
report["dump curl 0..35 (min gap, at curl)"] = w4
P = pose(POSES["dump"], th2=0, curl=DUMP_CURL)
gb = ws({"gate"}, P).bounding_box(); hb = ws({"hopper"}, P).bounding_box()
report["dump: gate tip lowest Z / hopper rim Z / gate Y span / hopper Y span"] = (round(gb[2], 1), round(hb[5], 1), (round(gb[1], 1), round(gb[4], 1)), (round(hb[1], 1), round(hb[4], 1)))

# 5. hopper tilt 0..42 with the arm parked low in front
w5 = (1e9, None)
for tilt in range(0, 43, 3):
    P = pose(POSES["ground"], th2=0, hop=tilt)
    g = ws({"hopper"}, P).min_gap(ws((STATIC - {"hopper"}) | ARM | LOADER | {"syringe_L", "syringe_R"}, P), 15)
    if g < w5[0]: w5 = (round(g, 1), tilt)
report["hopper tilt 0..42 (min gap, at tilt)"] = w5

# 6. syringe length range
Ls = [np.linalg.norm(np.subtract(*syringe_points(t))) for t in np.arange(POSES["ground"], POSES["dump"] + 0.01, 0.5)]
report["syringe eye-to-eye (mm)"] = (round(min(Ls), 1), round(max(Ls), 1))

# 7. camera: angle below level and how much of the ball is visible (5 sight lines, 3D, from the real lens position)
for nm, th, th2 in (("ground", POSES["ground"], -62), ("catch", POSES["catch"], 0), ("ejecting into loader (+100)", POSES["catch"], 100)):
    P = pose(th, th2=th2, held=True); d = {n: m for n, m, c in P}
    cb = d["esp32cam"].bounding_box(); lens = np.array([(cb[0] + cb[3]) / 2, (cb[1] + cb[4]) / 2, (cb[2] + cb[5]) / 2])
    bb = d["ball"].bounding_box(); ball = np.array([(bb[0] + bb[3]) / 2, (bb[1] + bb[4]) / 2, (bb[2] + bb[5]) / 2])
    v = ball - lens; ang = np.degrees(np.arctan2(-v[2], np.hypot(v[0], v[1])))
    blk = to_tm(union([d[n] for n in ("bucket", "gate", "snap_cup", "ejector_fin", "pitch_servo", "crossbar")]))
    vn = v / np.linalg.norm(v); n1 = np.cross(vn, [1, 0, 0]); n1 /= np.linalg.norm(n1); n2 = np.cross(vn, n1)
    seen = 0
    for t in [ball] + [ball + 0.6 * BALL_R * q for q in (n1, -n1, n2, -n2)]:
        w = t - lens; Lw = np.linalg.norm(w); w /= Lw
        hits = blk.ray.intersects_location([lens + w * 2], [w])[0]
        seen += not any(np.linalg.norm(h - lens) < Lw - BALL_R * 0.8 for h in hits)
    report[f"camera -> ball at {nm}"] = f"{ang:.0f} deg below level, {seen}/5 sight lines clear"

for k, v in report.items():
    print(f"{k}: {v}")

# 8. approach view: ball on the ground ahead of the cup (cup at -62 / -30)
for th2 in (-62, -30):
    P = pose(POSES["ground"], th2=th2); d = {n: m for n, m, c in P}
    cb = d["esp32cam"].bounding_box(); lens = np.array([(cb[0] + cb[3]) / 2, (cb[1] + cb[4]) / 2, (cb[2] + cb[5]) / 2])
    grasp = pose(POSES["ground"], th2=-62, held=True); gb = [m for n, m, c in grasp if n == "ball"][0].bounding_box()
    g0 = np.array([(gb[0] + gb[3]) / 2, (gb[1] + gb[4]) / 2, 20.0])
    blk = to_tm(union([d[n] for n in ("bucket", "gate", "snap_cup", "ejector_fin", "pitch_servo", "crossbar")]))
    vis = []
    for ahead in (0, 30, 60, 100, 150):
        ball = g0 + [0, ahead, 0]
        w = ball - lens; Lw = np.linalg.norm(w); w /= Lw
        hits = blk.ray.intersects_location([lens + w * 2], [w])[0]
        vis.append((ahead, "seen" if not any(np.linalg.norm(h - lens) < Lw - BALL_R * 0.8 for h in hits) else "hidden"))
    print(f"approach view, gripper pitch {th2}: ball centre ahead of the grasp point (mm) ->", vis)
