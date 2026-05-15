import sys, time
sys.argv = ["build.py", "out_cam"]
exec(open("build.py").read())
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

# Cytron KIT-PT-SG90 + small camera board: conservative keep-out while panning +/-90
ENV_R, ENV_H, LENS_H = 28.0, 72.0, 55.0
CANDS = {
    "Middle camera (pan axis X 0, Y -100)": (0.0, -100.0, -27.0),
}

statics_all = dict(static)
for i, b in enumerate(drive):
    if b.is_watertight and b.volume > 50: statics_all[f"drive{i}"] = to_mf(b)

# ---------------------------------------------------------------- camera view renders
def scene(theta, alpha=0.0):
    am, tip = arm_pose(theta)
    g = gripper_at(theta, alpha)
    items = [(to_tm(static["deck"]), (0.47, 0.6, 0.8)), (to_tm(static["layer2"]), (0.37, 0.52, 0.77)),
             (to_tm(static["container"]), (0.82, 0.82, 0.82)), (to_tm(am), (0.8, 0.47, 0.33))]
    items += [(b, (0.2, 0.2, 0.2)) for b in drive if len(b.faces) > 300]
    for k, v in g.items():
        col = {"ball": (0.95, 0.72, 0.1), "servo": (0.16, 0.31, 0.75)}.get(k, (0.93, 0.93, 0.93))
        items.append((to_tm(v), col))
    gx, gy = np.meshgrid(np.arange(-600, 600, 20.0), np.arange(-900, 300, 20.0))
    for i in range(0, 1):
        pass
    tiles = []
    for (x0, y0) in zip(gx.ravel(), gy.ravel()):
        tiles.append(([x0, y0], [x0 + 20, y0], [x0 + 20, y0 + 20], [x0, y0 + 20]))
    tiles = np.array(tiles, float)
    V = np.concatenate([np.concatenate([t, np.full((4, 1), GROUND)], 1) for t in tiles])
    F = np.concatenate([[[4*k, 4*k+1, 4*k+2], [4*k, 4*k+2, 4*k+3]] for k in range(len(tiles))])
    ground = trimesh.Trimesh(V, F, process=False)
    items.append((ground, (0.55, 0.68, 0.5)))
    return items, tip

def camera_image(items, eye, target, ax, fov_h=66.0, W=4.0, H=3.0):
    from matplotlib.collections import PolyCollection
    fwd = target - eye; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 0, 1]); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    th = np.tan(np.radians(fov_h / 2)); tv = th * H / W
    polys, cols, depth = [], [], []
    for m, c in items:
        tri = m.triangles - eye
        z = tri @ fwd; x = tri @ right; y = tri @ up
        ok = (z > 5).all(1)
        if not ok.any(): continue
        px = x[ok] / z[ok]; py = y[ok] / z[ok]
        vis = ((np.abs(px) < th * 1.5).any(1)) & ((np.abs(py) < tv * 1.5).any(1))
        if not vis.any(): continue
        n = m.face_normals[ok][vis]
        cen = m.triangles_center[ok][vis] - eye
        dvec = cen / np.linalg.norm(cen, axis=1)[:, None]
        shade = 0.4 + 0.6 * np.abs((n * dvec).sum(1))
        polys.append(np.stack([px[vis], py[vis]], -1))
        cols.append(np.clip(np.array(c)[None] * shade[:, None], 0, 1))
        depth.append(z[ok][vis].mean(1))
    P = np.concatenate(polys); C = np.concatenate(cols); D = np.concatenate(depth)
    order = np.argsort(-D)
    ax.set_facecolor((0.85, 0.9, 0.97))
    ax.add_collection(PolyCollection(P[order], facecolors=C[order], edgecolors="none", antialiaseds=False))
    ax.set_xlim(-th, th); ax.set_ylim(-tv, tv); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])

def aim(pan_xy, lens_z, target):
    p = np.array([pan_xy[0], pan_xy[1], lens_z]); t = np.array(target, float)
    dirh = (t - p); dirh[2] = 0; dirh /= np.linalg.norm(dirh)
    return p + 10 * dirh, t   # lens sits ~10 mm in front of the pan axis

grab_items, tip_g = scene(THETA_GRAB, 0.0)
ball_c = np.array(gripper_at(THETA_GRAB)["ball"].bounding_box()).reshape(2, 3).mean(0)
drive_items, tip_d = scene(60.0, 0.0)
fig, axs = plt.subplots(len(CANDS), 2, figsize=(10, 3.9 * len(CANDS)), squeeze=False)
for r, (name, (cx, cy, cz)) in enumerate(CANDS.items()):
    t0 = time.time()
    eye, tgt = aim((cx, cy), cz + LENS_H, ball_c)
    vec = tgt - eye; pan = np.degrees(np.arctan2(-vec[0], -vec[1])); tilt = np.degrees(np.arctan2(vec[2], np.hypot(vec[0], vec[1])))
    camera_image(grab_items, eye, tgt, axs[r, 0]); axs[r, 0].set_title(f"{name}\ngrab pose: pan {pan:.0f}°, tilt {tilt:.0f}°", fontsize=9)
    eye2, tgt2 = aim((cx, cy), cz + LENS_H, [cx * 0.3, -700, GROUND])
    vec = tgt2 - eye2; tilt2 = np.degrees(np.arctan2(vec[2], np.hypot(vec[0], vec[1])))
    camera_image(drive_items, eye2, tgt2, axs[r, 1]); axs[r, 1].set_title(f"driving, arm raised 60°: looking ahead, tilt {tilt2:.0f}°", fontsize=9)
    print(name, "rendered in %.0fs" % (time.time() - t0))
plt.tight_layout(); plt.savefig("/Users/zhongxin/platform/MediGuard/cad/previews/8_camera_view_from_middle.png", dpi=90)
