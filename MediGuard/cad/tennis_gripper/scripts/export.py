"""Export print-ready STLs (mm, print orientation, on the bed at Z=0) + assembly STLs + previews.
Run: python export.py ../"""
import sys, os
import numpy as np, trimesh, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from build import *

OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "..")
P = os.path.join(OUT, "parts"); V = os.path.join(OUT, "previews")
os.makedirs(P, exist_ok=True); os.makedirs(V, exist_ok=True)

def tm(m):
    mm = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties[:, :3], float), np.asarray(mm.tri_verts), process=False)

def on_bed(m):
    x0, y0, z0, x1, y1, z1 = m.bounding_box()
    return m.translate([-(x0 + x1) / 2, -(y0 + y1) / 2, -z0])

PRINT = {
    "01_housing": housing().rotate([180, 0, 0]),                       # rack channel face down, lugs up
    "02_cover": cover(),
    "03_pinion_m1.5_z12": pinion().rotate([180, 0, 0]),                # gear top face down
    "04_rack_x2": rack_L(),
    "05_finger_x2": finger_R().rotate([-90, 0, 0]),                   # lies on its flat +Y side
    "06_pitch_bracket_2xMG90S": bracket_local(),
}
for name, m in PRINT.items():
    m = on_bed(m)
    tm(m).export(os.path.join(P, name + ".stl"))
    bb = m.bounding_box()
    print(f"{name:40s} {bb[3]-bb[0]:6.1f} x {bb[4]-bb[1]:6.1f} x {bb[5]-bb[2]:6.1f} mm  {m.volume()/1000:5.1f} cm3")

def merged(parts, skip=()):
    return trimesh.util.concatenate([tm(m) for k, (m, c) in parts.items() if k not in skip])

merged(assembly(XF_CONTACT)).export(os.path.join(OUT, "assembly_gripping_ball.stl"))
merged(assembly(XF_OPEN, with_ball=False)).export(os.path.join(OUT, "assembly_open.stl"))

# ------------------------------------------------------------------ renders
LIGHT = np.array([0.35, -0.6, 0.75]); LIGHT /= np.linalg.norm(LIGHT)

def render(scenes, out, titles, lims=None, figsize=6.0):
    fig = plt.figure(figsize=(figsize * len(scenes), figsize))
    for i, (parts, (el, az)) in enumerate(scenes):
        ax = fig.add_subplot(1, len(scenes), i + 1, projection="3d")
        allv, tris, fcs = [], [], []
        for k, (m, col) in parts.items():
            t = tm(m)
            n = t.face_normals
            sh = 0.38 + 0.62 * np.clip(n @ LIGHT, 0, 1)
            base = np.array(matplotlib.colors.to_rgb(col))
            tris.append(t.triangles); fcs.append(np.clip(base[None, :] * sh[:, None], 0, 1))
            allv.append(t.vertices)
        # one collection so matplotlib depth-sorts all triangles together
        ax.add_collection3d(Poly3DCollection(np.vstack(tris), facecolors=np.vstack(fcs), edgecolors="none", linewidths=0))
        v = np.vstack(allv); lo, hi = v.min(0), v.max(0); c = (lo + hi) / 2; r = (hi - lo).max() / 2 * 0.82
        if lims: c, r = np.array(lims[0]), lims[1]
        ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
        ax.set_box_aspect((1, 1, 1)); ax.view_init(el, az); ax.set_axis_off()
        ax.set_title(titles[i], fontsize=12)
    plt.subplots_adjust(0, 0, 1, 0.94, 0, 0)
    fig.savefig(out, dpi=110); plt.close(fig)
    print("render", os.path.basename(out))

A_c = assembly(XF_CONTACT)
A_o = assembly(XF_OPEN, with_ball=False)
render([(A_c, (22, -55)), (A_o, (22, -55))], os.path.join(V, "1_iso_gripping_vs_open.png"),
       ["Gripping a 67 mm tennis ball", f"Open ({2*XF_OPEN:.0f} mm between grip faces)"])
render([(A_c, (0, -90)), (A_c, (0, 0))], os.path.join(V, "2_front_and_side.png"),
       ["Front (looking along Y)", "Side (looking along X, pitch axis)"])
render([(assembly(XF_CONTACT, pitch_deg=-60), (0, 0)), (assembly(XF_CONTACT, pitch_deg=0), (0, 0)),
        (assembly(XF_CONTACT, pitch_deg=90), (0, 0))], os.path.join(V, "3_pitch_-60_0_+90.png"),
       ["pitch -60°", "pitch 0°", "pitch +90°"], lims=((0, 0, 0), 120))
# mechanism (cover + fingers hidden) from above
mech = {k: v for k, v in assembly(XF_CLOSED + 6, with_ball=False).items() if k in ("housing", "pinion", "rack_L", "rack_R", "sg_horn")}
render([(mech, (60, -60)), (mech, (90, -90))], os.path.join(V, "4_rack_and_pinion_cover_off.png"),
       ["Rack & pinion, cover removed", "Top view"])
# exploded
E = assembly(XF_CLOSED + 6, with_ball=False)
off = {"cover": (0, 0, 40), "pinion": (0, 0, 22), "finger_L": (-35, 0, 25), "finger_R": (35, 0, 25),
       "rack_L": (0, 30, 12), "rack_R": (0, -30, 12), "sg90": (0, 0, -35), "sg_horn": (0, 0, 8),
       "bracket": (0, 0, -50), "mg90s_x2": (0, 0, -50), "mg_horns": (0, 0, -25)}
EX = {k: (m.translate(list(off.get(k, (0, 0, 0)))), c) for k, (m, c) in E.items()}
render([(EX, (18, -50))], os.path.join(V, "5_exploded.png"), ["Exploded"], figsize=9)
# plate layout of print parts
row, x = {}, -120
cols = ["#e8e8e8", "#d8d8d8", "#3e8e41", "#2f7a33", "#4caf50", "#555b63", "#999999"]
for (name, m), col in zip(PRINT.items(), cols):
    m = on_bed(m); bb = m.bounding_box()
    row[name] = (m.translate([x - bb[0], 0, 0]), col); x += bb[3] - bb[0] + 12
render([(row, (35, -70))], os.path.join(V, "6_print_orientation.png"), ["Print orientation (as exported)"], figsize=10)
