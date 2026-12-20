"""Print-ready STLs + previews. Run: SEG=96 python scripts/export.py ."""
import sys, os
import numpy as np, trimesh, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import *

OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "..")
P = os.path.join(OUT, "parts"); V = os.path.join(OUT, "previews")
os.makedirs(P, exist_ok=True); os.makedirs(V, exist_ok=True)

def tm(m):
    q = m.to_mesh()
    return trimesh.Trimesh(np.asarray(q.vert_properties[:, :3], float), np.asarray(q.tri_verts), process=False)

def on_bed(m):
    b = m.bounding_box()
    return m.translate([-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]])

PRINT = {
    "01_arm_gear_40T": arm_gear(),                       # arm channel on the bed, counterbores up
    "02_servo_pinion_20T_MG996R": pinion().rotate([180, 0, 0]),   # horn flange on the bed, teeth up
    "03_servo_bracket_MG996R": bracket(),                # tab face on the bed, foot and gussets up
}
for name, m in PRINT.items():
    m = on_bed(m); t = tm(m); t.export(os.path.join(P, name + ".stl"))
    b = m.bounding_box()
    print(f"{name:30s} {b[3]-b[0]:5.1f} x {b[4]-b[1]:5.1f} x {b[5]-b[2]:5.1f} mm  {m.volume()/1000:5.2f} cm3  watertight={t.is_watertight}")

# dummies: arm strip (inner face at z = CHAN_D - ARM_T), fixed hat round the pivot
arm = Manifold.cube([120, ARM_W, ARM_T]).translate([-12, -ARM_W / 2, CHAN_D - ARM_T])
hat = Manifold.cylinder(4.9, HAT_D / 2, -1.0, SEG).translate([0, 0, CHAN_D])

LIGHT = np.array([0.35, -0.6, 0.75]); LIGHT /= np.linalg.norm(LIGHT)
def render(parts, out, title, el, az, r, c):
    fig = plt.figure(figsize=(7, 6)); ax = fig.add_subplot(111, projection="3d")
    for m, col in parts:
        t = tm(m); sh = 0.38 + 0.62 * np.clip(np.abs(t.face_normals @ LIGHT), 0, 1)
        ax.add_collection3d(Poly3DCollection(t.triangles, facecolors=np.clip(np.array(matplotlib.colors.to_rgb(col))[None] * sh[:, None], 0, 1), edgecolors="none"))
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(el, az); ax.set_axis_off(); ax.set_title(title, fontsize=12)
    plt.subplots_adjust(0, 0, 1, 0.94); fig.savefig(out, dpi=110); plt.close(fig); print("render", os.path.basename(out))

g, p = placed(0)
render([(arm, "#c8964a"), (hat, "#222222"), (g, "#2f6db5"), (p, "#e0a030")], os.path.join(V, "1_assembly.png"),
       "Arm gear (blue) on the arm strip, servo pinion (orange) below", 30, -60, 55, (30, -20, 5))
render([(arm, "#c8964a"), (hat, "#222222"), (g, "#2f6db5"), (p, "#e0a030")], os.path.join(V, "2_front.png"),
       "Front: servo 50 mm below the pivot, arm horizontal", 90, -90, 60, (30, -20, 5))
render([(on_bed(PRINT["01_arm_gear_40T"]).translate([-40, 0, 0]), "#2f6db5"),
        (on_bed(PRINT["02_servo_pinion_20T_MG996R"]).translate([25, 0, 0]), "#e0a030")],
       os.path.join(V, "3_print_orientation.png"), "Print orientation (no supports)", 35, -60, 45, (-5, 0, 5))

br, sv = bracket(), servo_dummy()
deck = Manifold.cube([150, 4, 90]).translate([-85, -PIVOT_H - 4, -15])
up = lambda m: m.rotate([90, 0, 0])                    # this frame has y up; the renderer has z up
parts = [(up(arm), "#c8964a"), (up(hat), "#222222"), (up(g), "#2f6db5"), (up(p), "#e0a030"),
         (up(sv), "#333333"), (up(br), "#3aa05a"),
         (up(Manifold.cube([ANG_W, ANG_T, 45]).translate([BODY_CX + BR_W / 2 - ANG_W - 3, DECK_Y, -3])), "#a8adb3")]  # angle's deck leg
render(parts + [(up(deck), "#d9c7a0")], os.path.join(V, "4_bracket_assembly.png"),
       "Bracket (green) holding the MG996R 50 mm below the pivot", 20, -125, 65, (-5, -25, -30))
render(parts + [(up(deck), "#d9c7a0")], os.path.join(V, "5_bracket_side.png"),
       "Side view: arm + gears | servo | bracket, on the deck", 0, 0, 60, (0, -25, -35))
render([(on_bed(br), "#3aa05a")], os.path.join(V, "6_bracket_print.png"),
       "Bracket print orientation (no supports)", 35, -60, 50, (0, 0, 15))
render([(up(br), "#3aa05a")], os.path.join(V, "7_bracket_underside.png"),
       "Underside: 4.4 mm relief between the ears for the metal angle", -35, -120, 50, (-10, -40, -72))
