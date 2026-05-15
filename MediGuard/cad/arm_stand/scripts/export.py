"""Print-ready STLs (already in print orientation) + assembly STL + previews. Run: SEG=96 python export.py .."""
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
    "01_stand_628ZZ": stand().rotate([90, 0, 0]),          # front face on the bed: bearing pocket prints round
    "02_holder_N20": holder_local().rotate([90, 0, 0]),    # front face (open motor pocket) on the bed, shaft up
}
for name, m in PRINT.items():
    m = on_bed(m)
    tm(m).export(os.path.join(P, name + ".stl"))
    bb = m.bounding_box()
    print(f"{name:18s} {bb[3]-bb[0]:5.1f} x {bb[4]-bb[1]:5.1f} x {bb[5]-bb[2]:5.1f} mm  {m.volume()/1000:5.2f} cm3")

trimesh.util.concatenate([tm(m) for m, c in assembly(0).values()]).export(os.path.join(OUT, "assembly.stl"))

LIGHT = np.array([0.35, -0.6, 0.75]); LIGHT /= np.linalg.norm(LIGHT)
def render(scenes, out, titles, r=None):
    fig = plt.figure(figsize=(5.5 * len(scenes), 5.5))
    for i, (parts, (el, az)) in enumerate(scenes):
        ax = fig.add_subplot(1, len(scenes), i + 1, projection="3d")
        tris, fcs, allv = [], [], []
        for m, col in parts.values():
            t = tm(m); sh = 0.38 + 0.62 * np.clip(t.face_normals @ LIGHT, 0, 1)
            tris.append(t.triangles); allv.append(t.vertices)
            fcs.append(np.clip(np.array(matplotlib.colors.to_rgb(col))[None] * sh[:, None], 0, 1))
        ax.add_collection3d(Poly3DCollection(np.vstack(tris), facecolors=np.vstack(fcs), edgecolors="none"))
        v = np.vstack(allv); lo, hi = v.min(0), v.max(0); c = (lo + hi) / 2; rr = r or (hi - lo).max() / 2 * 0.85
        ax.set_xlim(c[0] - rr, c[0] + rr); ax.set_ylim(c[1] - rr, c[1] + rr); ax.set_zlim(c[2] - rr, c[2] + rr)
        ax.set_box_aspect((1, 1, 1)); ax.view_init(el, az); ax.set_axis_off(); ax.set_title(titles[i], fontsize=12)
    plt.subplots_adjust(0, 0, 1, 0.93, 0, 0)
    fig.savefig(out, dpi=110); plt.close(fig); print("render", os.path.basename(out))

A = assembly(0)
render([(A, (18, -60)), (A, (18, -125))], os.path.join(V, "1_iso_front_back.png"),
       ["Front: holder with N20 on the bearing", "Back: bearing, M3 screw + washer"])
render([(A, (0, -90)), (A, (0, 0))], os.path.join(V, "2_front_and_side.png"),
       ["Front (along the bearing axis)", "Side"])
render([(assembly(-60), (0, -90)), (assembly(0), (0, -90)), (assembly(60), (0, -90))],
       os.path.join(V, "3_swing_-60_0_+60.png"), ["-60°", "0°", "+60°"], r=40)
E = dict(A)
E["holder"] = (A["holder"][0].translate([0, -30, 0]), A["holder"][1])
E["n20"] = (A["n20"][0].translate([0, -55, 0]), A["n20"][1])
E["bearing"] = (A["bearing"][0].translate([0, 25, 0]), A["bearing"][1])
E["screw"] = (A["screw"][0].translate([0, 45, 0]), A["screw"][1])
render([(E, (15, -40))], os.path.join(V, "4_exploded.png"), ["Exploded: N20 → holder → stand ← 628ZZ ← washer + M3"], r=55)
render([({k: (on_bed(m).translate([(-35 if i == 0 else 35), 0, 0]), "#d23b2a" if i else "#2b2b2b")
          for i, (k, m) in enumerate(PRINT.items())}, (25, -60))],
       os.path.join(V, "5_print_orientation.png"), ["Print orientation (no supports)"])
