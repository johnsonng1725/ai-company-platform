"""Cap with a 35 mm head and a 5 mm pin. Built in print orientation: head on the bed (z=0), pin up.
Run: SEG=96 python build.py <out_dir>"""
import os, sys
import numpy as np, trimesh, matplotlib
from manifold3d import Manifold, CrossSection
try:  # older manifold3d only; revolve() below gets the segment count directly
    from manifold3d import set_circular_segments
    set_circular_segments(int(os.environ.get("SEG", 96)))
except ImportError:
    pass

HEAD_D, HEAD_T = 35.0, 3.0    # cap: 35 mm across (asked for), 3 mm thick like the yellow pin's head
PIN_D, PIN_L   = 5.0, 8.0     # pin: 5 mm across; 8 mm long so the part is 11 mm overall (asked for)
ROOT_R   = 1.0                # 45° cone where the pin meets the head (stops it snapping off)
TIP_CH   = 0.5                # chamfer on the pin tip (lead-in)
FOOT_CH  = 0.4                # chamfer on the head's bed edge (no elephant foot)
TOP_CH   = 0.6                # chamfer on the head's top edge

def cap():
    r, R = PIN_D / 2, HEAD_D / 2
    z1 = HEAD_T + PIN_L
    prof = [(0, 0), (R - FOOT_CH, 0), (R, FOOT_CH), (R, HEAD_T - TOP_CH), (R - TOP_CH, HEAD_T),
            (r + ROOT_R, HEAD_T), (r, HEAD_T + ROOT_R),
            (r, z1 - TIP_CH), (r - TIP_CH, z1), (0, z1)]
    return Manifold.revolve(CrossSection([prof]), int(os.environ.get("SEG", 96)))

if __name__ == "__main__":
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "..")
    P, V = os.path.join(OUT, "parts"), os.path.join(OUT, "previews")
    os.makedirs(P, exist_ok=True); os.makedirs(V, exist_ok=True)
    m = cap(); mm = m.to_mesh()
    t = trimesh.Trimesh(np.asarray(mm.vert_properties[:, :3], float), np.asarray(mm.tri_verts), process=False)
    t.export(os.path.join(P, "cap_35mm_pin_5mm.stl"))
    b = m.bounding_box()
    print(f"cap {b[3]-b[0]:.2f} x {b[4]-b[1]:.2f} x {b[5]-b[2]:.2f} mm  {m.volume()/1000:.2f} cm3  watertight={t.is_watertight}")
    rad = np.hypot(t.vertices[:, 0], t.vertices[:, 1]); up = t.vertices[:, 2] > HEAD_T + ROOT_R + 0.01
    print(f"pin max dia {2*rad[up].max():.2f} mm, head max dia {2*rad.max():.2f} mm")
    L = np.array([0.35, -0.6, 0.75]); L /= np.linalg.norm(L)
    fig = plt.figure(figsize=(11, 5.5))
    for i, (el, az, ttl, cut) in enumerate([(25, -50, f"Cap Ø{HEAD_D:g} × {HEAD_T:g}, pin Ø{PIN_D:g} × {PIN_L:g} (print orientation)", False),
                                           (0, -90, "Section", True)]):
        ax = fig.add_subplot(1, 2, i + 1, projection="3d")
        mm2 = (m ^ Manifold.cube([40, 40, 30]).translate([-20, 0, -5])) if cut else m
        q = mm2.to_mesh(); tt = trimesh.Trimesh(np.asarray(q.vert_properties[:, :3], float), np.asarray(q.tri_verts), process=False)
        sh = 0.38 + 0.62 * np.clip(tt.face_normals @ L, 0, 1)
        ax.add_collection3d(Poly3DCollection(tt.triangles, facecolors=np.clip(np.array([0.88, 0.63, 0.19])[None] * sh[:, None], 0, 1), edgecolors="none"))
        ax.set_xlim(-19, 19); ax.set_ylim(-19, 19); ax.set_zlim(-16, 22); ax.set_box_aspect((1, 1, 1))
        ax.view_init(el, az); ax.set_axis_off(); ax.set_title(ttl, fontsize=12)
    plt.subplots_adjust(0, 0, 1, 0.92, 0, 0); fig.savefig(os.path.join(V, "cap_35mm_pin_5mm.png"), dpi=110)
