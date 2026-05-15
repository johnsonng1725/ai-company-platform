"""Write the interactive 3D viewer for the small robot (snap-cup gripper).
Run: python export_viewer.py <out.html>   (template: viewer_template.html next to this script)"""
import sys, os, json, base64
import numpy as np
from build_small import *

def enc(a, dt):
    return base64.b64encode(np.ascontiguousarray(a, dtype=dt).tobytes()).decode()

def mesh(m):
    mm = m.to_mesh()
    return dict(p=enc(np.round(mm.vert_properties[:, :3], 3), np.float32), i=enc(mm.tri_verts, np.uint32))

ch, cb = cam_in_coupler()
h0 = hopper_world(0)
# (key, group, label, manifold in its group frame, colour)
PARTS = [
    ("kit", "static", "Tank chassis (bought)", KIT, "#3a3d42"),
    ("deck_f", "static", "Deck, front half", DECK_F, "#7d8792"),
    ("deck_r", "static", "Deck, rear half", DECK_R, "#7d8792"),
    ("towerL", "static", "Arm tower, left", TOWERS[1], "#8a929a"),
    ("towerR", "static", "Arm tower, right", TOWERS[-1], "#8a929a"),
    ("hs", "static", "MG996R hopper servo", h0(mg996r_ref()), "#2a4fbf"),
    ("hsb", "static", "Hopper servo bracket", h0(hop_servo_bracket), "#525a63"),
    ("hh", "static", "Hopper hinge bracket", h0(hop_hinge_R), "#525a63"),
    ("boomL", "boom", "Lower boom, left", BOOMS[1], "#e8b923"),
    ("boomR", "boom", "Lower boom, right", BOOMS[-1], "#e8b923"),
    ("linkL", "link", "Upper link", LINKS[1], "#e8b923"),
    ("linkR", "link", "Upper link", LINKS[-1], "#e8b923"),
    ("cL", "coupler", "Yellow pillar, left (curl servo)", coupler_L, "#e8b923"),
    ("cR", "coupler", "Yellow pillar, right", coupler_R, "#e8b923"),
    ("curl", "coupler", "Curl servo (SG90)", curl_servo, "#2a4fbf"),
    ("cross", "coupler", "Camera crossbar", crossbar, "#e8b923"),
    ("camh", "coupler", "ESP32-CAM housing", ch, "#4e8c57"),
    ("cam", "coupler", "ESP32-CAM", cb, "#1e6b3b"),
    ("bucket", "bucket", "Loader bucket", bucket, "#8a929a"),
    ("pitch", "bucket", "Cup pitch servo (MG90S)", pitch_servo, "#2a4fbf"),
    ("gates", "bucket", "Gate servo (SG90)", gate_servo, "#2a4fbf"),
    ("fin", "bucket", "Ejector fin", ejector_fin, "#c0563a"),
    ("gate", "gate", "Gate / chute", gate, "#f0f2f5"),
    ("hub", "gate", "Gate hub", gate_hub, "#525a63"),
    ("cup", "cup", "Snap cup", snap_cup, "#7a497a"),
    ("hopper", "hopper", "Hopper", hopper, "#9aa3ad"),
]
data = dict(
    parts=[dict(key=k, group=g, label=l, color=c, **mesh(m)) for k, g, l, m, c in PARTS],
    PIV=PIV.tolist(), PIV_UP=PIV_UP.tolist(), L_BOOM=float(L_BOOM), D_DROP=float(D_DROP), CURL_B=list(CURL_B), PIVOT_B=list(PIVOT_B),
    GATE_HINGE=list(GATE_HINGE), HOP_HINGE=list(HOP_HINGE), SYR=dict(a=float(SYR["a"]), c=float(SYR["c"]), base=[float(v) for v in SYR["base"]]),
    SYR_X=float(SYR_X), SY_OD=float(SY_OD), SY_FL=float(SY_FL), C0=[float(v) for v in SC.C0], BALL_R=float(BALL_R), B_T=float(B_T),
    EJECT=EJECT, POSES={k: round(float(v), 2) for k, v in POSES.items()}, DUMP_CURL=float(DUMP_CURL),
    PITCH=dict(min=PITCH_MIN, eject=PITCH_EJECT, max=PITCH_MAX), FREE_S=13.6,
)
tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "viewer_template.html")).read()
out = tpl.replace("__DATA__", json.dumps(data, separators=(",", ":")).replace("<", "\\u003c"))
open(sys.argv[1], "w").write(out)
print("wrote", sys.argv[1], round(len(out) / 1e6, 2), "MB,", sum(m.num_tri() for _, _, _, m, _ in PARTS), "triangles")
