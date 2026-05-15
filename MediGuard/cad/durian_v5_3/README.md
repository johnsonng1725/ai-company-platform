# Durian robot v5.3: full-size export + 1:3.64 printable version

## What's in this folder

| File | What it is |
|---|---|
| `durian_robot_v5_3_full_size_m.stl` | The v5.3 HTML model, exported by the page's own STL exporter: metres, Y up (same as its Export button). Arm at the 1.2 m catch pose. |
| `durian_robot_v5_3_full_size_mm_zup.stl` | Same model in mm, Z up (855 × 1573 × 1549 mm). |
| `parts_small/` | 22 printable parts for the small version, mm, in print orientation. |
| `assembly_small_*.stl` | The whole small robot (mm, Z up, Y forward) in 5 poses: catch, ground pickup, cup eject into the loader, loader dump, hopper unload. |
| `previews_small/*.png` | Renders of those 5 poses, plus `6_snap_cup_closeup.png` (the cup and fin at 4 pitch angles). |
| `design_values_small.json` | Solved numbers (syringe anchors, pose angles, part sizes). |
| `scripts/` | Python that builds and checks everything (`build_small.py` holds the dimensions). |

## Scale and basis

- Scaled **0.275 (1:3.64)** so the robot fits the **XiaoR Geek aluminium Big Tank chassis** (2 × GM25-370 motors). Retail listings give it as **300 × 230 × 124 mm** (L × W × H). The HTML's 0.84 m track width becomes 231 mm.
- The kit is not printed. A 6 mm printed deck sits on the kit's top plate, assumed to be **124 mm** above the ground. Its 16 slots (M3, 80 mm long) line up with whatever holes the kit plate has. I couldn't read the kit's hole pattern from the listing.
- Real parts stay real size: SG90 / MG996R servos, 10 mL syringes and the ESP32-CAM.
- The scaled durian would be a 45 mm ball, but the gripper is sized for the printable robot's 40 mm ball.

## How it works (small version)

- **Arm:** a 4-bar parallel linkage, as in the HTML. A 297 mm lower boom and a 297 mm upper link both pivot on the rear towers. Two yellow coupler plates ("pillars") join their tips and stay vertical at every angle.
- **Lift:** one **10 mL syringe per side**, outboard of each boom:
  - The barrel clamp pivots on an M3 bolt between two ears on the deck: X ±98, Y 0, Z 158 mm.
  - The plunger thumb clip pins to a lug 48 mm along the boom, 12 mm above its centre line.
  - Over the arm's whole range (−15° to +44°) the syringe goes from 98 to 147 mm eye-to-eye, a 49 mm stroke. Leverage is at least 41 mm at every angle.
- **Pumping:** connect both arm syringes to **one 20 mL master syringe through a T-piece** so the left and right sides always move together. Each slave moves about 8 mL, 16 mL in total. Fill with water and remove air bubbles.
- **Loader:** one bucket, no slots. Walls 60 mm, depth 82 mm, lip 33 mm. It is 148 mm wide at the front, narrowing to 94 mm at the rear so it pours into the hopper.
  - **Tilting (curl):** an SG90 in the left pillar tips the bucket back, on an axis 14 mm forward of its rear edge and 24 mm up. An M3 bolt in the right pillar is the other pivot.
- **Gate / chute:** the 120 mm white rear wall is hinged at the bottom of the bucket's back edge.
  - An SG90 on the right side drives it directly through `loader_gate_hub.stl`.
  - Closed, it stands upright as the backstop. When dumping, tip the bucket back 35° and open the gate 110°. It then becomes a 55° slide with its tip **23 mm below the hopper rim**, inside the hopper.
- **Gripper: a snap cup, no jaw servo.** Centred on the lip, on a pivot 12 mm ahead of the lip and 6 mm above it.
  - **The cup:** a 40 mm ball socket. Its top and bottom petals reach 21° past the ball's equator, so the opening is 38 mm across, 1 mm narrower than the ball on each side. Diagonal slits let those petals flex. The side petals stop at the equator and carry the yoke arms.
  - **Picking up:** pitch the cup to −62° and lower the arm onto the ball. The ball snaps in.
  - **Pitching:** one servo in the right-cheek cradle turns the cup from −62° to +112°. That's 174°, inside an SG90/MG90S's 180°. The old jaw gripper needed 232°.
  - **Releasing:** from about +76° a fixed **ejector fin** (`loader_ejector_fin`, bolted to the front wall with 2 × M3) slides through a slot in the top of the cup and pushes the ball out along the cup's axis:

    | Pitch | 80° | 90° | 100° | 104° | 112° |
    |---|---|---|---|---|---|
    | Ball pushed out | 1.0 mm | 4.7 mm | 10.9 mm | 14.1 mm | 19.3 mm |

    The petals let go at about 13.6 mm. By +112° the ball rests on the fin's tip, leaning 7.6° backwards, so it rolls off into the bucket and lands about 32 mm behind the front wall. It falls from about 106 mm.
  - **Servo torque:** while the petals still hold the ball, the cup moves the ball at most 46 mm per radian of pitch. So every 1 N of snap-out force costs about 0.46 kg·cm. Use an **MG90S** (2.2 kg·cm) for pitch. If it stalls, sand the petal lips or print the cup in a softer PETG.
- **Camera:** the ESP32-CAM housing hinges on the **crossbar across the tops of the two yellow pillars**. It sits 20 mm left of centre, clear of the ejector fin on the centreline. The tilt is fixed by an M3 bolt, 55° down by default. Because the pillars stay vertical, the view doesn't change as the arm lifts.
- **Hopper:** 126 × 231 × 99 mm. An **MG996R is the rear hinge**: the servo shaft is the hinge axis, and the horn screws into the left hinge lug. Its other hinge is an M3 bolt in `hopper_hinge_bracket_right`. At rest the hopper sits on two posts on the deck, so the servo carries no load. It tilts up to 42° to unload.

## Arm poses

| Pose | Arm | Gripper pitch | Notes |
|---|---|---|---|
| Ground pickup | −15° | −62° | Ball on the ground. Lowest point of the cup 3.3 mm up. Loader 9.5 mm clear of the tracks. |
| Scaled 1.2 m catch | +36.2° | 0° | Ball centre at 330 mm (= 1.2 m × 0.275). |
| Eject into the loader | any | +112° | The fin pushes the ball out from about +76°. |
| Dump into the hopper | +44° | 0° | Tip the bucket back 35°, gate open 110°. |
| Hopper unload | low | – | Hopper tilts to 42°. |

## Parts to print (`parts_small/`)

PLA unless noted, 3–4 walls, 25–40% infill.

| Part | Qty | Size (mm) | Print |
|---|---|---|---|
| `deck_front_half` | 1 | 187 × 118 | Flat. Lap-joins the rear half with 4 × M3. |
| `deck_rear_half` | 1 | 223 × 208 | Flat. Includes the syringe base ears. |
| `arm_tower_left` / `_right` | 1 + 1 | 162 × 56 × 20 | On the outer face. |
| `lower_boom_left` / `_right` | 1 + 1 | 317 × 28 | Inner face down. **317 mm long: print diagonally on a bed of 250 × 250 or larger.** |
| `upper_link_x2` | 2 | 308 × 11 | Flat, diagonally. |
| `coupler_plate_left_curl_servo` / `coupler_plate_right` | 1 + 1 | 161 × 54 | Flat (the yellow pillars). |
| `camera_crossbar` | 1 | 184 × 28 | Upside down. |
| `esp32cam_housing` | 1 | 34 × 53 | Back plate down. |
| `loader_bucket` | 1 | 156 × 115 × 66 | Upright. Supports under the side ears, cheeks and servo saddles. |
| `loader_gate_chute` | 1 | 93 × 125 | Flat, rails up. |
| `loader_gate_hub` | 1 | Ø14 | Flat. |
| `gripper_snap_cup` | 1 | 91 × 84 × 46 | **PETG.** Lie it on the left (M3) lug's outer face so the petals flex along their layers. Supports under the cup. |
| `loader_ejector_fin` | 1 | 93 × 70 × 22 | Flat on its side, foot block up. |
| `hopper` | 1 | 238 × 127 × 121 | Upside down on its rim. |
| `hopper_servo_bracket_MG996R` | 1 | 69 × 39 | Base down. |
| `hopper_hinge_bracket_right` | 1 | small | Base down. |
| `syringe_barrel_clamp_x2` | 2 | Ø22 | As is. |
| `syringe_thumb_clip_x2` | 2 | Ø29 | As is. |
| `electronics_tray` | 1 | 160 × 120 | Flat. A 10 mm grid of M3 pilot holes, for the kit's body. |

## Hardware

- **Servos:**
  - 1 × MG90S: cup pitch.
  - 2 × SG90 (MG90S recommended for curl): bucket curl, chute gate.
  - 1 × MG996R: hopper tilt.
- **Hydraulics:** 2 × 10 mL syringes (arm lift), 1 × 20 mL syringe (master), silicone tube and a T-connector.
- **Camera:** ESP32-CAM (AI-Thinker, 27 × 40.5 mm).
- **Pivot bolts:** M4 × 25 bolts + nylocks: 4 at the towers, 4 at the pillars. Use a washer between each moving part.
- **Other bolts:** M3 bolts + nuts for the following:
  - Deck lap joint (4)
  - Deck to kit (up to 16, through the slots)
  - Towers (4)
  - Syringe trunnions (4)
  - Bucket right pivot (1)
  - Gate left hinge (1)
  - Cup pivot, left side (1)
  - Ejector fin to the front wall (2)
  - Hopper right hinge (1)
  - Hopper brackets (4)
  - Crossbar to pillars (4)
  - Camera hinge (1)
- **Small hardware:** M2 / servo self-tapping screws for all servo tabs and horns, and 2 zip ties for the syringe clamps.

## Electronics (in the kit body, on `electronics_tray`)

- **Controller:** ESP32 (the same board family as the printable robot).
- **Servo driver:** PCA9685 16-channel, for the cup pitch, curl, gate and hopper servos. Give the servos their own 6 V 5 A supply; the MG996R can draw over 2 A when stalled.
- **Drive:** a dual motor driver for the kit's 2 GM25-370 motors. Check the motor label: listings say anything from 7 to 15 V.
- **Camera power:** the ESP32-CAM streams on its own over Wi-Fi and needs only 5 V and ground. Run 2 wires down the left boom with the servo leads.
- **Syringe pump:** if a servo pushes the master syringe, that's one more PCA9685 channel.

## Clearance checks (`scripts/check_small.py`)

- **Arm sweep (−15° to +44°, gripper level or folded up):** moving parts stay ≥ 2.0 mm from the deck, towers, hopper and kit. The syringes stay ≥ 2.3 mm from everything they don't attach to.
- **Cup pitch sweep (−62° to +112°, holding the ball):**
  - The cup and ball stay ≥ 10 mm from the bucket, pillars and camera. The exception is the cup's lugs, which run 0.5 mm from the bucket cheeks by design, with washers.
  - The fin runs 0.53 mm inside the cup's slot.
  - Before the push starts, the ball stays 0.27 mm clear of the fin.
  - The cup, fin and ball stay ≥ 21.7 mm from the arm and camera at every arm angle.
- **Bucket curl (0–35°) at the dump angle:** ≥ 15 mm from the hopper. The bucket's pivot ears run 0.5 mm from the pillars' inner faces, by design.
- **Hopper tilt (0–42°):** clear. Its only contact is the 0.4 mm gap to its rest posts.
- **Camera:**
  - At the catch pose it sees the ball 39° below level, with 3 of 5 sight lines clear.
  - At the ground, with the ball in the cup, 2 of 5 are clear: the cup and fin hide part of the ball, but its centre stays visible.
  - While ejecting at +100°, 5 of 5 are clear.
  - As the cup approaches at −62°, the ball is visible at every distance.

## Check before printing

1. **Kit top-plate height:** measure it. If it isn't 124 mm, change `KIT_H` in `scripts/dsmall.py` and rerun `export_small.py`.
2. **Kit hole pattern:** hold the deck halves against the kit plate and check that the slots reach its holes.
3. **Syringes:** measure yours. The clamp expects a 16.4 mm barrel and a 22 mm plunger thumb, and the stroke must reach 49 mm. Set `SY_OD` and the syringe length limits in `build_small.py` for a different syringe.
4. **SG90 sizes:** they vary between brands. The cradles use 22.8 × 12.6 × 22.7 mm with tab holes 27.8 mm apart.
5. **Bed size:** the booms (317 mm) and links (308 mm) only fit laid diagonally, and the rear deck half is 223 × 208 mm. You need a bed of at least 250 × 250 mm.
