from build_small import *
res = []
for dx in (-30, -20, -10, 0, 10, 20, 30):
    for dz in (0, 20, 40):
        ok = []
        for nm, th, th2 in (("ground", POSES["ground"], -62), ("catch", POSES["catch"], 0), ("drop", POSES["catch"], 170)):
            P = pose(th, th2=th2, held=True); d = {n: m for n, m, c in P}
            tip = arm_tip(th)
            lens = np.array([dx, tip[0] + 18.0, tip[1] + CB_Z0 + dz])
            bb = d["ball"].bounding_box(); ball = np.array([(bb[0] + bb[3]) / 2, (bb[1] + bb[4]) / 2, (bb[2] + bb[5]) / 2])
            blk = union([d[n] for n in ("bucket", "gate", "gripper_frame", "jaw_servo", "pitch_servo", "jawA", "jawB", "crossbar")])
            tm = to_tm(blk); v = ball - lens; L = np.linalg.norm(v); v = v / L
            # 5 rays to the ball's visible disc (centre + 4 points at 0.6 R)
            n1 = np.cross(v, [1, 0, 0]); n1 /= np.linalg.norm(n1); n2 = np.cross(v, n1)
            targets = [ball] + [ball + 0.6 * BALL_R * t for t in (n1, -n1, n2, -n2)]
            seen = 0
            for t in targets:
                w = t - lens; Lw = np.linalg.norm(w); w /= Lw
                hits = tm.ray.intersects_location([lens + w * 2], [w])[0]
                if not any(np.linalg.norm(h - lens) < Lw - BALL_R * 0.8 for h in hits): seen += 1
            ok.append(seen)
        res.append((sum(ok), dx, dz, ok))
res.sort(reverse=True)
for r in res[:8]: print("camera x %+d, raised %d mm: rays to the ball unblocked (ground, catch, drop) = %s / 5 each" % (r[1], r[2], r[3]))
