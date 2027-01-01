"""Print-ready STLs (print orientation) + assembly STL + previews. Run: SEG=96 python export.py .."""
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
    "01_cap_A_hat": cap_A().rotate([90, 0, 0]),                  # closed end on the bed, opening upward
    "02_cap_B_pin_through-L-and-bearing": cap_B().rotate([-90, 0, 0]),   # head on the bed, pin up (prints round)
    "02b_cap_B_pin_10mm_overall": cap_B(overall=10.0).rotate([-90, 0, 0]),  # short version: head 2.7 + pin 7.3 (asked for)
    "02c_cap_B_pin_20mm_overall": cap_B(overall=20.0).rotate([-90, 0, 0]),  # long version: head 2.7 + pin 17.3 (asked for)
    "02d_cap_B_pin_19mm_overall": cap_B(overall=19.0).rotate([-90, 0, 0]),  # head 2.7 + pin 16.3 (asked for)
    "03_cap_A_hat_MG996R_horn": cap_A_horn().rotate([90, 0, 0]),         # horn-slot face on the bed, opening up (slot roof = 12.5 mm bridge)
}
for name, m in PRINT.items():
    m = on_bed(m); PRINT[name] = m
    tm(m).export(os.path.join(P, name + ".stl"))
    bb = m.bounding_box()
    print(f"{name:28s} {bb[3]-bb[0]:5.1f} x {bb[4]-bb[1]:5.1f} x {bb[5]-bb[2]:5.1f} mm  {m.volume()/1000:5.2f} cm3")
trimesh.util.concatenate([tm(m) for m, c in assembly().values()]).export(os.path.join(OUT, "assembly_with_l_hinge.stl"))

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
        v = np.vstack(allv); lo, hi = v.min(0), v.max(0); c = (lo + hi) / 2; rr = r or (hi - lo).max() / 2 * 0.8
        ax.set_xlim(c[0] - rr, c[0] + rr); ax.set_ylim(c[1] - rr, c[1] + rr); ax.set_zlim(c[2] - rr, c[2] + rr)
        ax.set_box_aspect((1, 1, 1)); ax.view_init(el, az); ax.set_axis_off(); ax.set_title(titles[i], fontsize=12)
    plt.subplots_adjust(0, 0, 1, 0.92, 0, 0)
    fig.savefig(out, dpi=110); plt.close(fig); print("render", os.path.basename(out))

A0 = assembly()
render([(A0, (20, -50)), (A0, (20, 130))], os.path.join(V, "1_iso_on_l_hinge.png"),
       ["Bearing side: orange cap over the pin end", "Inside the L: yellow head"])
cut = Manifold.cube([60, 80, 80]).translate([-60, -40, -20])
render([({k: (m ^ cut, c) for k, (m, c) in A0.items()}, (0, 0))], os.path.join(V, "2_section.png"),
       ["Section: yellow pin through, orange cap over its end"], r=22)
dy = {"cap_B": 26, "bearing": -14, "cap_A": -30}
E = {k: (m.translate([0, dy.get(k, 0), 0]), c) for k, (m, c) in A0.items()}
render([(E, (12, -35))], os.path.join(V, "3_exploded.png"), ["Exploded: yellow pin, L hinge, bearing, orange cap"], r=40)
render([({k: (m.translate([(i - 0.5) * 25, 0, 0]), "#e0a030") for i, (k, m) in enumerate(PRINT.items())}, (30, -60))],
       os.path.join(V, "4_print_orientation.png"), ["Print orientation (no supports)"])
