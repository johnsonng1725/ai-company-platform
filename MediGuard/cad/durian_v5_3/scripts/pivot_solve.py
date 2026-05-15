import numpy as np, itertools
from dsmall import *
frame, servo, jawA, jawB, ball = build_gripper_module()
YP, ZP = -1.5, 28.0                          # pitch axis in module frame (plate mid-depth, 10 mm above plate top)
yoke = box(-42, 42, -6, 3, 17.99, 24) + box(-42, -38, YP - 6, YP + 6, 17.99, ZP + 6) + box(38, 42, YP - 6, YP + 6, 17.99, ZP + 6)
A20, B20 = jaw_pose(jawA, jawB, 25)
mod_closed = union([frame, yoke, servo, jawA, jawB])
mod_open = union([frame, yoke, servo, A20, B20])
def to_bucket(m, flip_servo, th, up, vp):
    m = m.translate([0, -YP, -ZP])
    M = np.array([[-1, 0, 0, 0], [0, 0, -1, 0], [0, -1, 0, 0]], float) if flip_servo else np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0]], float)
    return rot_x_about(m.transform(M), th, 0, 0).translate([0, up, vp])
# bucket without cheeks: floor + lip + side walls (lip full width)
floor = cs_of(trap_xy(B_RHW, B_FHW, B_D)).extrude(B_T).transform(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]], float))
lip = box(-B_FHW, B_FHW, B_D - B_T, B_D, 0, B_LIP)
bucket = floor + lip
best = []
for flip_servo in (False, True):
    for dz, dy in itertools.product((4, 8, 12, 16), (6, 10, 14, 18, 22)):
        up, vp = B_D + dz, B_LIP + dy
        ok_lo = all(to_bucket(m, flip_servo, th, up, vp).min_gap(bucket, 3) >= 2.0 for th in range(-75, 1, 5) for m in (mod_closed, mod_open))
        if not ok_lo: continue
        top = None
        for th in range(90, 181, 5):
            if all(to_bucket(m, flip_servo, th, up, vp).min_gap(bucket, 3) >= 2.0 for m in (mod_closed, mod_open)) and \
               to_bucket(ball, flip_servo, th, up, vp).min_gap(bucket, 3) >= 2.0:
                top = th
            else: break
        if top is None: continue
        bb = to_bucket(ball, flip_servo, top, up, vp).bounding_box()
        cu, cv = (bb[1] + bb[4]) / 2, (bb[2] + bb[5]) / 2
        inside = B_T + 2 < bb[1] and bb[4] < B_D - B_T - 2
        # ground reach: ball centre below the pivot at -62
        bg = to_bucket(ball, flip_servo, -62, up, vp).bounding_box()
        best.append((inside, -(bb[2] - B_T) if inside else -999, flip_servo, dz, dy, top, round(cu, 1), round(cv, 1), round(bb[2] - B_T, 1), round((bg[2] + bg[5]) / 2 - 0, 1)))
best.sort(key=lambda r: (r[0], r[1]), reverse=True)
for r in best[:8]:
    print("inside %s | servo %s | pivot +%d ahead, +%d above lip | flip %d | ball centre u %.1f v %.1f | drop %.1f mm | ball centre at -62: v %.1f" %
          (r[0], "above jaws" if r[2] else "below jaws", r[3], r[4], r[5], r[6], r[7], r[8], r[9]))
