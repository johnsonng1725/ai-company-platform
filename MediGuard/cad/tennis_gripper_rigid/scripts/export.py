"""Export print-ready STLs (print orientation, on the bed) + assembly STLs + previews. Run: python export.py .."""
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
    "01_frame": frame().rotate([180, 0, 0]),                    # upside down on the rail tops, lugs up
    "02_jaw_x2": jaw_L().rotate([180, 0, 0]),                   # top face on the bed
    "03_gib_x2": gib_L().rotate([90, 0, 0]),                    # flat back on the bed, V up
    "04_finger_x2": finger_L().rotate([0, 90, 0]),              # grip face on the bed
    "05_pinion_m1.5_z12_UNCHANGED": pinion().rotate([180, 0, 0]),
    "06_pitch_bracket_2xMG90S_UNCHANGED": bracket_local(),
}
for name, m in PRINT.items():
    m = on_bed(m)
    m = on_bed(m.simplify(0.004))                              # drop sliver triangles so the STL stays closed
    tm(m).export(os.path.join(P, name + ".stl"))
    bb = m.bounding_box()
    print(f"{name:28s} {bb[3]-bb[0]:6.1f} x {bb[4]-bb[1]:6.1f} x {bb[5]-bb[2]:6.1f} mm  {m.volume()/1000:5.2f} cm3")

def merged(parts):
    return trimesh.util.concatenate([tm(m) for k, (m, c) in parts.items()])
merged(assembly(XF_CONTACT)).export(os.path.join(OUT, "assembly_gripping_ball.stl"))
merged(assembly(XF_OPEN, with_ball=False)).export(os.path.join(OUT, "assembly_open.stl"))

LIGHT = np.array([0.35, -0.6, 0.75]); LIGHT /= np.linalg.norm(LIGHT)
def render(scenes, out, titles, lims=None, figsize=6.0):
    fig = plt.figure(figsize=(figsize * len(scenes), figsize))
    for i, (parts, (el, az)) in enumerate(scenes):
        ax = fig.add_subplot(1, len(scenes), i + 1, projection="3d")
        allv, tris, fcs = [], [], []
        for k, (m, col) in parts.items():
            t = tm(m); sh = 0.38 + 0.62 * np.clip(t.face_normals @ LIGHT, 0, 1)
            tris.append(t.triangles); fcs.append(np.clip(np.array(matplotlib.colors.to_rgb(col))[None] * sh[:, None], 0, 1))
            allv.append(t.vertices)
        ax.add_collection3d(Poly3DCollection(np.vstack(tris), facecolors=np.vstack(fcs), edgecolors="none", linewidths=0))
        v = np.vstack(allv); lo, hi = v.min(0), v.max(0); c = (lo + hi) / 2; r = (hi - lo).max() / 2 * 0.82
        if lims: c, r = np.array(lims[0]), lims[1]
        ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
        ax.set_box_aspect((1, 1, 1)); ax.view_init(el, az); ax.set_axis_off(); ax.set_title(titles[i], fontsize=12)
    plt.subplots_adjust(0, 0, 1, 0.94, 0, 0)
    fig.savefig(out, dpi=110); plt.close(fig); print("render", os.path.basename(out))

A_c = assembly(XF_CONTACT); A_o = assembly(XF_OPEN, with_ball=False)
render([(A_c, (22, -55)), (A_o, (22, -55))], os.path.join(V, "1_iso_gripping_vs_open.png"),
       ["Gripping a 67 mm tennis ball", f"Open ({2*XF_OPEN:.0f} mm between grip faces)"])
render([(A_c, (0, -90)), (A_c, (0, 0))], os.path.join(V, "2_front_and_side.png"),
       ["Front (looking along Y)", "Side (looking along X, pitch axis)"])
render([(assembly(XF_CONTACT, pitch_deg=-60), (0, 0)), (assembly(XF_CONTACT, pitch_deg=0), (0, 0)),
        (assembly(XF_CONTACT, pitch_deg=90), (0, 0))], os.path.join(V, "3_pitch_-60_0_+90.png"),
       ["pitch -60°", "pitch 0°", "pitch +90°"], lims=((0, 0, 0), 110))
mech = {k: v for k, v in assembly(XF_CLOSED + 4, with_ball=False).items()
        if k in ("frame", "pinion", "jaw_L", "jaw_R", "gib_L", "gib_R", "bolts_L", "bolts_R", "sg_horn", "sg90")}
render([(mech, (50, -60)), (mech, (90, -90))], os.path.join(V, "4_mechanism_fingers_off.png"),
       ["Fingers off: orange = adjustable gibs", "Top view"])
E = assembly(XF_CLOSED + 4, with_ball=False)
off = {"finger_L": (-45, 0, 32), "finger_R": (45, 0, 32), "jaw_L": (-28, 0, 16), "jaw_R": (28, 0, 16),
       "gib_L": (-28, 22, 16), "gib_R": (28, -22, 16), "pinion": (0, 0, 34), "sg_horn": (0, 0, 22), "sg90": (0, 0, -32),
       "bracket": (0, 0, -62), "mg90s_x2": (0, 0, -62), "mg_horns": (0, 0, -42), "stops": (0, 0, -16)}
FBL, GSL = finger_bolts_L(), gib_screws_L()
R180 = lambda m: m.rotate([0, 0, 180])
E["bolts_L"] = (at_xf(FBL.translate([-62, 0, 16]) + GSL.translate([-28, 36, 16]), XF_CLOSED + 4, -1), "#c9ccd1")
E["bolts_R"] = (at_xf(R180(FBL.translate([-62, 0, 16]) + GSL.translate([-28, 36, 16])), XF_CLOSED + 4, 1), "#c9ccd1")
EX = {k: (m.translate(list(off.get(k, (0, 0, 0)))), c) for k, (m, c) in E.items()}
render([(EX, (18, -50))], os.path.join(V, "5_exploded.png"), ["Exploded"], figsize=9)
row, x = {}, -120
cols = ["#6b7a3a", "#7d8c45", "#e08a2e", "#3a3a3a", "#4a5628", "#555b63"]
for (name, m), col in zip(PRINT.items(), cols):
    m = on_bed(m); bb = m.bounding_box()
    row[name] = (m.translate([x - bb[0], 0, 0]), col); x += bb[3] - bb[0] + 10
render([(row, (35, -70))], os.path.join(V, "6_print_orientation.png"), ["Print orientation (as exported)"], figsize=10)
# section through a jaw at a gib screw
xs = -XF_CLOSED + GIB_SX[1]
c_ = lambda m, col: (m ^ box(xs - 0.4, xs + 0.4, -40, 40, -10, 20), col)
sec = {"frame": c_(frame(), "#6b7a3a"), "jaw": c_(jaw_L(), "#9fb05a"), "gib": c_(gib_L(), "#e08a2e"), "screw": c_(gib_screws_L(), "#c9ccd1")}
# section along the gripper through a finger bolt
c2 = lambda m, col: (m ^ box(-60, 0, FB_Y - 0.4, FB_Y + 0.4, -10, 40), col)
sec2 = {"frame": c2(frame(), "#6b7a3a"), "jaw": c2(jaw_L(), "#9fb05a"), "finger": c2(finger_L(), "#3a3a3a"), "bolt": c2(finger_bolts_L(), "#c9ccd1")}
render([(sec, (0, 0)), (sec2, (0, -90))], os.path.join(V, "7_sections.png"),
       ["Slide: orange gib pushed into the rail by a screw", "Finger joint: bolted flat to the jaw wall"], lims=None, figsize=7)
