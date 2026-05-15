"""Print-ready STL (on its side, profile on the bed) + previews. Run: SEG=96 python export.py .."""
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

printed = on_bed(l_hinge().rotate([0, -90, 0]))      # +x (teardrop / hex points) goes up
tm(printed).export(os.path.join(P, "l_hinge_M4nut_8mm.stl"))
bb = printed.bounding_box()
print(f"l_hinge  {bb[3]-bb[0]:.1f} x {bb[4]-bb[1]:.1f} x {bb[5]-bb[2]:.1f} mm  {printed.volume()/1000:.2f} cm3")

LIGHT = np.array([0.35, -0.6, 0.75]); LIGHT /= np.linalg.norm(LIGHT)
def render(scenes, out, titles):
    fig = plt.figure(figsize=(5.5 * len(scenes), 5.5))
    for i, (parts, (el, az)) in enumerate(scenes):
        ax = fig.add_subplot(1, len(scenes), i + 1, projection="3d")
        tris, fcs, allv = [], [], []
        for m, col in parts.values():
            t = tm(m); sh = 0.38 + 0.62 * np.clip(t.face_normals @ LIGHT, 0, 1)
            tris.append(t.triangles); allv.append(t.vertices)
            fcs.append(np.clip(np.array(matplotlib.colors.to_rgb(col))[None] * sh[:, None], 0, 1))
        ax.add_collection3d(Poly3DCollection(np.vstack(tris), facecolors=np.vstack(fcs), edgecolors="none"))
        v = np.vstack(allv); lo, hi = v.min(0), v.max(0); c = (lo + hi) / 2; r = (hi - lo).max() / 2 * 0.8
        ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
        ax.set_box_aspect((1, 1, 1)); ax.view_init(el, az); ax.set_axis_off(); ax.set_title(titles[i], fontsize=12)
    plt.subplots_adjust(0, 0, 1, 0.93, 0, 0)
    fig.savefig(out, dpi=110); plt.close(fig); print("render", os.path.basename(out))

A = assembly(); H = {"hinge": A["hinge"]}
render([(A, (25, 40)), (H, (35, 40)), (H, (-30, 220))], os.path.join(V, "1_iso.png"),
       ["With M4 bolt + nut and an 8 mm shaft", "M4 nut trap (inner face)", "Underside / 8 mm hole"])
render([({"p": (printed, "#2f6db5")}, (25, -60))], os.path.join(V, "2_print_orientation.png"), ["Print on its side (no supports)"])
