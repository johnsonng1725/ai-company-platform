"""Print-ready STL + assembly STL + previews. Run: SEG=96 python export.py .."""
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

c = coupler().translate([0, 0, -Z0])                 # bottom (motor side) on the bed
tm(c).export(os.path.join(P, "motor_screw_coupler.stl"))
bb = c.bounding_box(); print(f"motor_screw_coupler  {bb[3]-bb[0]:.1f} x {bb[4]-bb[1]:.1f} x {bb[5]-bb[2]:.1f} mm  {c.volume()/1000:.2f} cm3")
trimesh.util.concatenate([tm(m) for m, col in assembly().values()]).export(os.path.join(OUT, "assembly.stl"))

LIGHT = np.array([0.35, -0.6, 0.75]); LIGHT /= np.linalg.norm(LIGHT)
def render(scenes, out, titles):
    fig = plt.figure(figsize=(5.5 * len(scenes), 6))
    for i, (parts, (el, az)) in enumerate(scenes):
        ax = fig.add_subplot(1, len(scenes), i + 1, projection="3d")
        allv = []
        for m, col in parts.values():
            t = tm(m); sh = 0.38 + 0.62 * np.clip(t.face_normals @ LIGHT, 0, 1)
            rgb = np.array(matplotlib.colors.to_rgb(col))
            ax.add_collection3d(Poly3DCollection(t.triangles, facecolors=np.clip(rgb[None] * sh[:, None], 0, 1), edgecolor="none"))
            allv.append(t.vertices)
        v = np.vstack(allv); ctr = (v.max(0) + v.min(0)) / 2; r = (v.max(0) - v.min(0)).max() / 2
        ax.set_xlim(ctr[0] - r, ctr[0] + r); ax.set_ylim(ctr[1] - r, ctr[1] + r); ax.set_zlim(ctr[2] - r, ctr[2] + r)
        ax.set_box_aspect((1, 1, 1)); ax.view_init(el, az); ax.set_axis_off(); ax.set_title(titles[i])
    plt.tight_layout(); plt.savefig(os.path.join(V, out), dpi=110); plt.close()

asm = assembly()
short = dict(asm); short["screw"] = (screw(14.0), "#c0c4c8")
cut = Manifold.cube([40, 40, 80]).translate([-20, 0, -5])          # keep y <= 0 for the section
sec = {k: (m - cut, col) for k, (m, col) in short.items()}
render([(short, (20, -60)), (sec, (0, 90))], "1_coupler_on_motor_shaft.png",
       ["On the N20 shaft, screw head heat-pressed in", "Section: D-bore, grub screw, well, head hole"])
expl = {"coupler": asm["coupler"], "screw": (screw(14.0).translate([0, 0, 10]), "#c0c4c8")}
render([(expl, (25, -60))], "2_heat_press_the_head_in.png", ["Heat the screw, press the head into the top hole"])
render([({"c": (c, "#3a9a5a")}, (35, -130))], "3_print_orientation.png", ["Print: motor end on the bed, no supports"])
