# Robot additions: gripper, second layer, container ramp, middle camera

Generated from `~/Downloads/Assembly 1-2.stl`. All part files in `parts/` are in **mm**, in print orientation.

| File | What it is |
|---|---|
| `Assembly_with_gripper.stl` | Whole robot, same units (metres) and orientation as the original file, so it overlays it 1:1. Arm shown at the grab pose holding the 40 mm ball. |
| `Assembly_with_gripper_mm_upright.stl` | Same assembly in mm, wheels down, ground at Z = 0 (easier to view). |
| `previews/*.png` | Renders: grab pose, release at 48° with the ball on the ramp, gripper, second layer, container, camera mount, and the camera's own view. |
| `scripts/` | Python that generates everything (`build.py` holds all dimensions). |

## Parts to print

| Part | Qty | Notes |
|---|---|---|
| `arm_original.stl` | 1 | Your original arm, unchanged, laid level. 140 × 222 × 48 mm: on a 220 mm bed, place it diagonally. |
| `gripper_frame.stl` | 1 | Servo plate + C-shaped hanger + bore that spins on the hinge tube. Needs supports. |
| `gripper_jaw_A_servo_gear.stl` | 1 | Gear m=2, 14 teeth, plus jaw. The servo horn screws into the recess on its servo-side face. |
| `gripper_jaw_B_idler_gear.stl` | 1 | Mirrored jaw, idler gear (teeth offset half a pitch so the gears mesh). |
| `hinge_tube.stl` | 1 | Ø18 × 129.2 mm. Sits between the arm-tip plates. |
| `hinge_sleeve_x2.stl` | 2 | Keep the gripper centred on the tube. |
| `hinge_cap_x2.stl` | 2 | Ø27.5 journal in the arm's Ø28 holes, Ø34 flange outside. |
| `second_layer_plate.stl` | 1 | 3 mm plate with the motor brackets copied from the deck, plus 2 holes for the camera riser and a Ø12 cable hole. Prints plate-down, brackets up. |
| `second_layer_spacer_47mm_x6.stl` | 6 | Plate (3 mm) + spacer (47 mm) = 50 mm layer. |
| `camera_riser.stl` | 1 | 25 mm pedestal for the pan-tilt kit, bolted to the second-layer plate. |
| `top_deck_modified.stl` | 1 | Original deck with the under-deck motor brackets removed, 6 × Ø3.4 spacer holes, and a 62 mm-wide camera notch in the front edge. |
| `container_with_ramp.stl` | 1 | Original container + a 10° catch ramp (116 mm wide, 4 mm thick, 10 mm side lips, 45° side ribs underneath) reaching 48.5 mm out in front, + 4 × Ø3.4 floor holes. The front wall is cut down to 51.5 mm between the ribs so the ramp runs straight in. **Print upright with supports under the ramp** (its underside is only 10° from flat). |

## Hardware
- 1 × SG90 micro servo for the gripper (modelled at nominal 22.8 × 12.6 × 22.7 mm) + 2 self-tapping screws for its tabs
- Gripper servo horn: cross horn, screwed into gear A with 2–4 small self-tappers; the servo's own M2 horn screw goes through the centre
- 1 × M3 × 16 bolt + nylock nut: idler pin for jaw B (keep it slightly loose)
- 2 × M3 × 12 screws: hinge caps into the tube ends
- 4 × M3 × 60 and 2 × M3 × 65 bolts + nuts: through the deck (and container floor at the rear 4), spacer and plate
- 2 × M3 × 10 bolts + nuts: camera riser to the second-layer plate
- Cytron KIT-PT-SG90 pan-tilt kit (2 × SG90) + your camera board

## Pan-tilt camera (in the middle)
- **Where:** on the robot's centreline, in a notch in the deck's front edge just in front of the container. The pan axis is at X 0, Y −100 mm in the original file's coordinates (mm; −Y is the arm side).
- **Mounting:** the kit stands on `camera_riser.stl`, which bolts to the second-layer plate. The kit's base sits 27 mm below the deck top, so the camera's top stays below the gripper's swing path. Fix the kit base with the 4 slots (~27 mm square, slotted, so measure your kit) or 2 cable ties. Run the cables down through the Ø12 hole in the plate.
- **What it sees:**
  - **Grabbing:** pan 0°, tilt about −62°. It looks straight at the jaws and the ball between them (`previews/8_camera_view_from_middle.png`).
  - **Driving:** raise the arm to ~60° and tilt the camera about −12° for a clear view ahead. With the arm low, the gripper hangs right in front of the camera.
- **Clearances:** the kit's whole pan-swing envelope (Ø56 × 72 mm) stays 7.8 mm from the swinging gripper. The closest pass is with the arm at about 28°. It keeps ≥ 2 mm from the notch edges and the container wall.
- Your printed MG90S parts 02–04 are too big for this spot (80 mm-wide frame). Use the Cytron kit's own brackets.

## How it works
- **Free hinge:** the arm holds the tube and caps; the gripper's bore spins freely on the tube, so the gripper always hangs vertically. It is balanced on the hinge (estimated 47 g including the servo).
- **Gripper orientation:** the jaws and gears face the robot and the servo sits on the far side of the plate. That way the middle camera sees the jaws and ball, not the back of the servo. Balanced like this, the ball hangs 30 mm behind the hinge line. A heavy ball tilts the gripper a few degrees; a ping-pong-weight ball does not noticeably.
- **C-shaped hanger:** a straight hanger would hit the arm's tip crossbar once the arm rises above horizontal. The hanger therefore drops down in front of the crossbar's path.
- **Grabbing:** the ball's centre sits 120.5 mm below the hinge. With the 50 mm layer added, the ball is on the ground when the arm is at **−16.4°**, about 11° above the arm's modelled rest angle (−27.8°). Stop the arm there; lowering it further pushes the jaws into the ground. When closed, the jaw tips are 5 mm above the ground and hook 35° under the ball's widest point. Open the jaws **20–30°** to lower them over the ball.
- **Dropping:** raise the arm to **48° or more** and open the jaws. From 48° to about 64° the ball drops 32–60 mm onto the ramp and rolls into the container; above that it drops straight in. Keep the arm at **85° or less**.
- **Why 48° is the floor:** the ramp's front edge (48.5 mm in front of the container, 60.5 mm above the deck) is as far out and as high as it can go while staying 8 mm below the path of the gripper and the ball it carries. Further out it would have to be lower, and then it can't slope down into the container without hitting the camera's swing space (now 3.3 mm away). `scripts/ramp_height_search.py` finds this limit and `scripts/check_ramp.py` checks it. If your arm can't reach 48°, the camera has to move lower or out of the way before the ramp can go lower.

## Clearance check results (computed in `scripts/check.py` and `scripts/cam_sweep_mid.py`)
- Sweeping the arm from −16.4° to 85° in 2.5° steps found no collisions.
- Smallest gaps:
  - 8.0 mm between the gripper and the arm's crossbar (at about 60°)
  - 17.1 mm between the gripper and the robot (at about 36°); 8.3 mm counting the ball it carries (ramp front edge, at about 34°)
  - 5 mm sideways between the ramp's side ribs and the arm plates (parallel, at every angle)
  - 7.8 mm between the gripper and the camera envelope
- Jaws opened anywhere from −4° to 40° never touch each other, the frame or the servo. The gear teeth never overlap.

## Other changes
- One wheel/motor set (front-left in the upright view) was 45 mm out of place and 10 mm off in the original file. It is now level with the other three.
- All 4 wheel/motor sets moved down 50 mm to the bottom of the second layer.
- The blue ESP32-style board that was floating in front of the robot now lies in the second layer as an example of a component placed there.

## Things to check before printing
- SG90 sizes vary between brands. Check the tab-hole spacing (27.8 mm), the shaft offset (6 mm from the body end) and the horn size against your servo. All of these are set near the top of the gripper section in `build.py`.
- The Cytron kit's base hole pattern is estimated. Hold your assembled kit against the riser's slots before printing.
- To keep your current deck instead of reprinting it, you'd need to drill the 6 spacer holes (Ø3.4 at X ±68 mm, Y −132, −40, +64 mm) and cut the camera notch (62 mm wide, from the front edge back to the container's front wall).
