"""Export the printable parts (print orientation), assemblies and previews. Run: python export_small.py <out_dir>"""
import sys, os, json
import numpy as np, trimesh
from build_small import *
from render import render

OUT = sys.argv[1]
PARTS = os.path.join(OUT, "parts_small"); PREV = os.path.join(OUT, "previews_small")
os.makedirs(PARTS, exist_ok=True); os.makedirs(PREV, exist_ok=True)

def R(axis, deg):
    return trimesh.transformations.rotation_matrix(np.radians(deg), axis)

def export_part(m, name, Rm=None):
    tm = to_tm(m)
    if Rm is not None: tm.apply_transform(Rm)
    b = tm.bounds
    tm.apply_translation([-(b[0][0] + b[1][0]) / 2, -(b[0][1] + b[1][1]) / 2, -b[0][2]])
    path = os.path.join(PARTS, name)
    tm.export(path)
    rt = trimesh.load(path)
    if not rt.is_watertight or len(rt.split(only_watertight=False)) != 1:
        rt.merge_vertices(digits_vertex=4)
        rt.update_faces(rt.nondegenerate_faces(height=1e-4)); rt.remove_unreferenced_vertices()
        rt.export(path); rt = trimesh.load(path)
    pieces = len(rt.split(only_watertight=False))
    return dict(extents=np.round(rt.extents, 1).tolist(), watertight=bool(rt.is_watertight), pieces=pieces, volume_cm3=round(rt.volume / 1000, 1))

# (file, manifold, print rotation, qty, note)
PRINT = [
    ("deck_front_half.stl", DECK_F, None, 1, "flat"),
    ("deck_rear_half.stl", DECK_R, None, 1, "flat; syringe clevis ears print upright"),
    ("arm_tower_left.stl", TOWERS[1], R([0, 1, 0], 90), 1, "on its outer face"),
    ("arm_tower_right.stl", TOWERS[-1], R([0, 1, 0], -90), 1, "on its outer face"),
    ("lower_boom_left.stl", BOOMS[1], R([0, 1, 0], 90), 1, "inner face down, syringe lug up"),
    ("lower_boom_right.stl", BOOMS[-1], R([0, 1, 0], -90), 1, "inner face down, syringe lug up"),
    ("upper_link_x2.stl", LINKS[1], R([0, 1, 0], 90), 2, "flat"),
    ("coupler_plate_left_curl_servo.stl", coupler_L, R([0, 1, 0], 90), 1, "flat (yellow pillar, holds the curl SG90)"),
    ("coupler_plate_right.stl", coupler_R, R([0, 1, 0], -90), 1, "flat (yellow pillar)"),
    ("camera_crossbar.stl", crossbar, R([1, 0, 0], 180), 1, "upside down, tilt lugs up"),
    ("esp32cam_housing.stl", cam_housing, R([1, 0, 0], -90), 1, "back plate down"),
    ("loader_bucket.stl", bucket, None, 1, "upright; supports under the side ears, cheeks and servo saddles"),
    ("loader_gate_chute.stl", gate, R([1, 0, 0], -90), 1, "flat, rails up"),
    ("loader_gate_hub.stl", gate_hub, R([0, 1, 0], 90), 1, "flat"),
    ("gripper_snap_cup.stl", snap_cup, R([0, 1, 0], 90), 1, "PETG, on the left (M3) lug's outer face so the petals bend in-layer; supports under the cup"),
    ("loader_ejector_fin.stl", ejector_fin, R([0, 1, 0], 90), 1, "flat on its side, foot block up"),
    ("hopper.stl", hopper, R([1, 0, 0], 180), 1, "upside down on its rim"),
    ("hopper_servo_bracket_MG996R.stl", hop_servo_bracket, None, 1, "base down"),
    ("hopper_hinge_bracket_right.stl", hop_hinge_R, None, 1, "base down"),
    ("syringe_barrel_clamp_x2.stl", BARREL_CLAMP, None, 2, "as is"),
    ("syringe_thumb_clip_x2.stl", THUMB_CLIP, None, 2, "as is"),
    ("electronics_tray.stl", TRAY, None, 1, "flat"),
]
info = {}
for name, m, Rm, qty, note in PRINT:
    info[name] = export_part(m, name, Rm)
    info[name].update(qty=qty, note=note)
    e = info[name]["extents"]
    print(f"{name:40s} {str(e):24s} {info[name]['volume_cm3']:6.1f} cm3  pieces {info[name]['pieces']}  watertight {info[name]['watertight']}  x{qty}")
bad = [n for n, v in info.items() if v["pieces"] != 1 or not v["watertight"]]
print("NOT ONE SOLID:", bad or "none")

# ---- assemblies (mm, Z up, Y forward)
def asm(theta, **kw):
    return [(to_tm(m), c) for n, m, c in pose(theta, **kw)]
POSE_SET = {
    "1_catch_pose": (POSES["catch"], dict(th2=0, held=True)),
    "2_ground_pickup": (POSES["ground"], dict(th2=-62, held=True)),
    "3_cup_eject_into_loader": (POSES["catch"], dict(th2=PITCH_MAX, held=True)),
    "4_loader_dump": (POSES["dump"], dict(th2=0, curl=DUMP_CURL)),
    "5_hopper_unload": (POSES["ground"], dict(th2=0, hop=42)),
}
for nm, (th, kw) in POSE_SET.items():
    meshes = asm(th, **kw)
    trimesh.util.concatenate([m for m, c in meshes]).export(os.path.join(OUT, f"assembly_small_{nm}.stl"))
    render(meshes, os.path.join(PREV, f"{nm}.png"), [(15, -40), (0, 0)], f"{nm.split('_', 1)[1].replace('_', ' ')}: arm {th:.1f} deg")
    print("assembly + preview:", nm)

json.dump(dict(parts=info, syringe={k: (list(v) if isinstance(v, tuple) else float(v)) for k, v in SYR.items()}, poses=POSES,
               scale=S, pivot=PIV.tolist(), boom=L_BOOM, drop=D_DROP,
               pitch=dict(min=PITCH_MIN, eject_from=PITCH_EJECT, max=PITCH_MAX), eject_mm_vs_pitch=EJECT), open(os.path.join(OUT, "design_values_small.json"), "w"), indent=1)
