import sys, os
OUTDIR = sys.argv[1]
sys.argv = ["build.py", os.path.join(OUTDIR, "_tmp")]
exec(open("build.py").read())
from render import render

PARTS = os.path.join(OUTDIR, "parts"); PREV = os.path.join(OUTDIR, "previews")
os.makedirs(PARTS, exist_ok=True); os.makedirs(PREV, exist_ok=True)

def on_bed(tm):
    tm = tm.copy(); b = tm.bounds
    tm.apply_translation([-(b[0][0] + b[1][0]) / 2, -(b[0][1] + b[1][1]) / 2, -b[0][2]])
    return tm

def rot(axis, deg):
    return trimesh.transformations.rotation_matrix(np.radians(deg), axis)

def export_part(m, name, R=None):
    tm = to_tm(m)
    if R is not None: tm.apply_transform(R)
    tm = on_bed(tm)
    assert tm.is_watertight, name
    path = os.path.join(PARTS, name)
    tm.export(path)
    # STL round trip: weld vertices that differ by float noise and drop zero-area slivers, then re-check
    rt = trimesh.load(path)
    if not rt.is_watertight or len(rt.split(only_watertight=False)) != 1:
        rt.merge_vertices(digits_vertex=4)
        rt.update_faces(rt.nondegenerate_faces(height=1e-4))
        rt.remove_unreferenced_vertices()
        rt.export(path)
        rt = trimesh.load(path)
    assert rt.is_watertight and len(rt.split(only_watertight=False)) == 1, name + " is not one solid after STL round trip"
    return tm

# ---- printable parts (mm, print orientation)
info = {}
info["gripper_frame.stl"] = export_part(gripper_frame, "gripper_frame.stl", rot([0, 1, 0], 90))      # lie on its side
info["gripper_jaw_A_servo_gear.stl"] = export_part(jawA, "gripper_jaw_A_servo_gear.stl", rot([1, 0, 0], 90))
info["gripper_jaw_B_idler_gear.stl"] = export_part(jawB, "gripper_jaw_B_idler_gear.stl", rot([1, 0, 0], 90))
info["hinge_tube.stl"] = export_part(tube, "hinge_tube.stl", rot([0, 1, 0], 90))
info["hinge_cap_x2.stl"] = export_part(capR, "hinge_cap_x2.stl", rot([0, 1, 0], 90))
info["hinge_sleeve_x2.stl"] = export_part(sleeveR, "hinge_sleeve_x2.stl", rot([0, 1, 0], 90))
info["second_layer_plate.stl"] = export_part(layer2, "second_layer_plate.stl", rot([1, 0, 0], 180))  # plate on bed, brackets up
info["second_layer_spacer_47mm_x6.stl"] = export_part(spacer, "second_layer_spacer_47mm_x6.stl")
info["top_deck_modified.stl"] = export_part(deck_mod, "top_deck_modified.stl")
info["container_with_ramp.stl"] = export_part(container_mod, "container_with_ramp.stl")
info["camera_riser.stl"] = export_part(cam_riser, "camera_riser.stl")
for k, v in info.items():
    print(f"{k:38s} {np.round(v.extents,1)}  vol {v.volume/1000:.1f} cm3")


# ---- camera: corner bracket + Cytron KIT-PT-SG90 placeholder (nominal shape, for clearance/visuals only)
PANX, PANY, PZ = CAM_X, CAM_Y, CAM_BASE_Z
kit = (box(PANX - 16, PANX + 16, PANY - 16, PANY + 16, PZ, PZ + 6)                 # base plate
       + box(PANX - 6, PANX + 6, PANY - 11, PANY + 12, PZ + 6, PZ + 30)            # pan servo
       + box(PANX - 17, PANX + 17, PANY - 9, PANY + 9, PZ + 30, PZ + 33)           # pan horn plate
       + box(PANX - 17, PANX - 14, PANY - 9, PANY + 9, PZ + 33, PZ + 58)           # U-bracket sides
       + box(PANX + 14, PANX + 17, PANY - 9, PANY + 9, PZ + 33, PZ + 58)
       + box(PANX - 13, PANX + 13, PANY - 6, PANY + 6, PZ + 40, PZ + 52))          # tilt servo
cam_board = box(PANX - 12.5, PANX + 12.5, PANY - 13, PANY - 11, PZ + 44, PZ + 68) + cyl_y(4, PANY - 18, PANY - 13, PANX, PZ + 56)

# ---- full assembly at grab pose (F frame, mm)
def collect(theta, alpha=0.0, ball=True):
    am, tip = arm_pose(theta)
    g = gripper_at(theta, alpha, with_ball=ball)
    out = [(to_tm(static["deck"]), "#7799cc"), (to_tm(static["layer2"]), "#5f86c4"), (to_tm(static["spacers"]), "#999999"),
           (to_tm(static["container"]), "#d8d8d8"), (to_tm(am), "#cc7755")]
    for b in drive: out.append((b, "#333333"))
    out += [(to_tm(cam_riser), "#5f86c4"), (to_tm(kit), "#222222"), (to_tm(cam_board), "#2e7d32")]
    for k, v in g.items():
        col = {"ball": "#e8b020", "servo": "#2a4fbf", "jawA": "#f4f4f4", "jawB": "#f4f4f4", "frame": "#e9e9e9"}.get(k, "#8a8a8a")
        out.append((to_tm(v), col))
    return out

brd = trimesh.util.concatenate([b.copy() for b in board])
c = brd.bounds.mean(0)
brd.apply_translation(-c); brd.apply_transform(rot([1, 0, 0], 90))
brd.apply_translation([0, -30, L_BOT + PLATE_T + 6 - brd.bounds[0][2]])

asm_grab = collect(THETA_GRAB) + [(brd, "#2244aa")]
asm_all = trimesh.util.concatenate([m for m, _ in asm_grab])
asm_mm = asm_all.copy()
# back to the source file frame/units (metres, same orientation as Assembly 1-2.stl)
asm_src = asm_all.copy(); asm_src.apply_transform(np.linalg.inv(ROT)); asm_src.apply_scale(0.001)
asm_src.export(os.path.join(OUTDIR, "Assembly_with_gripper.stl"))
asm_mm.apply_translation([0, 0, -GROUND])
asm_mm.export(os.path.join(OUTDIR, "Assembly_with_gripper_mm_upright.stl"))
print("assembly faces", len(asm_all.faces))

# ---- previews
render(asm_grab, os.path.join(PREV, "1_grab_pose.png"), [(18, -50), (0, 0), (12, -125)], "Grab pose: arm %.1f deg, 40 mm ball on ground" % THETA_GRAB)
REL = 48.0
dump = collect(REL, 30.0, ball=False) + [(brd, "#2244aa")]
_bb = gripper_at(REL, 0.0)["ball"].bounding_box(); _cy = (_bb[1] + _bb[4]) / 2
_landed = to_tm(gripper_at(REL, 0.0)["ball"]); _landed.apply_translation([0, 0, zs_(_cy) + BALL_R / np.cos(np.radians(RAMP_DEG)) - (_bb[2] + _bb[5]) / 2])
dump.append((_landed, "#e8b020"))
render(dump, os.path.join(PREV, "2_release_on_ramp_48deg.png"), [(0, 0), (22, -55)], "Arm at 48 deg (lowest release): jaws open, ball lands on the ramp")
_old = os.path.join(PREV, "2_raised_over_ramp.png")
if os.path.exists(_old): os.remove(_old)
gl = [(to_tm(gripper_frame), "#e9e9e9"), (to_tm(servo), "#2a4fbf"), (to_tm(ball_local), "#e8b020")]
A, B = jaw_pose(0)
render(gl + [(to_tm(A), "#f0f0f0"), (to_tm(B), "#cfcfcf")], os.path.join(PREV, "3_gripper_closed.png"), [(5, -90), (20, -40), (5, 180)], "Gripper closed on 40 mm ball")
A, B = jaw_pose(30)
render([(to_tm(gripper_frame), "#e9e9e9"), (to_tm(servo), "#2a4fbf"), (to_tm(A), "#f0f0f0"), (to_tm(B), "#cfcfcf"), (to_tm(ball_local), "#e8b020")],
       os.path.join(PREV, "4_gripper_open.png"), [(5, -90)], "Jaws open 30 deg")
lay = [(to_tm(static["layer2"]), "#5f86c4"), (to_tm(static["spacers"]), "#999999"), (brd, "#2244aa")] + [(b, "#333333") for b in drive]
lay += [(to_tm(cam_riser), "#5f86c4")]
render(lay, os.path.join(PREV, "5_second_layer.png"), [(25, -60), (0, -90)], "Second layer (50 mm) with wheels at its bottom")
render([(to_tm(static["container"]), "#d8d8d8")], os.path.join(PREV, "6_container_ramp.png"), [(25, -120), (0, 0)], "Container with front ramp")
render(collect(THETA_GRAB), os.path.join(PREV, "7_camera_centre_mount.png"), [(25, -55), (8, -90), (0, 0)], "Pan-tilt camera in the middle, in the deck notch")
render(collect(30.0), os.path.join(PREV, "7b_arm_passing_camera_30deg.png"), [(0, 0), (20, -60)], "Arm at 30 deg (closest pass to the camera)")
json.dump(state, open(os.path.join(OUTDIR, "_state.json"), "w"), indent=1)
