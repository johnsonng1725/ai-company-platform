# Arm servo gears: 2:1, MG996R → lower arm

A 20-tooth pinion on the servo drives a 40-tooth gear bolted to the lower arm strip, 50 mm apart. This **doubles the servo's turning force** at the arm. The arm moves half as far as the servo: 180° of servo gives 90° of arm.

![](previews/2_front.png)
![](previews/1_assembly.png)

## How it fits

- **Arm gear (blue, 40 T):**
  - Its back face has a 22.4 mm channel. The 22 × 3 mm arm strip sits 2 mm deep in it.
  - The gear's back face stays 1 mm clear of the arm's inner face, the side toward the post.
  - 2 × M3 bolts go through the gear and the arm, 19 and 26 mm from the pivot. The heads sit in 2 mm counterbores on the gear's outer face.
  - The 25.8 mm bore goes round the **fixed** black bearing-cap hat (Ø25), so the gear turns with the arm and the hat stays still.
- **Servo pinion (orange, 20 T):**
  - Same 8 mm tooth width as the arm gear.
  - Behind a 0.8 mm gap is a Ø40 flange with a 2.5 mm pocket for the MG996R double-arm horn, measured at 38.0 × 12.2 mm. The 7 mm arm-end width is estimated.
  - A Ø6 hole through the centre lets the horn's centre screw and a screwdriver go in from the gear side, so the horn is screwed to the servo **and** held in the pocket.
- **Servo position:** **50 mm straight below the pivot** (your pivot is about 75 mm above the deck, so the servo axis is about 25 mm up), with the shaft parallel to the pivot and the servo body outboard.
  - The arm strip sits behind the gear, in the same plane as the pinion's teeth. So the servo must be outside the arm's sweep.
  - Below the pivot, the arm can go from 55° below horizontal to straight up without touching the pinion.

## Servo bracket

![](previews/4_bracket_assembly.png)
![](previews/5_bracket_side.png)

The bracket stands on the deck, outboard of the gears. It holds the MG996R by its four mounting tabs with the shaft **50 mm straight below the pivot**, pointing at the arm. One part does both jobs: it holds the servo and fixes the gear spacing. The arm gear needs no bracket of its own, because it rides on the arm and the arm's existing pivot carries the weight.

- **Plate:** 68 mm wide, 5 mm thick. The servo body goes through a window and its tabs sit on the plate's gear-side face.
- **Tab holes:** slotted, **±3 mm up and down**. This sets how deep the teeth mesh, and takes up any error in the 75 mm pivot height read from your photo.
- **Foot and gussets:** a foot runs 30 mm outboard along the deck under the servo body, with a gusset at each end.
- **Relief for the metal angle:** the whole underside between the two ears is cut away by **4.4 mm** (the angle's 1.8 mm + the 2.2 mm you asked for + 0.4 mm clearance), through the full depth. Only the ears touch the deck, so the angle's flat leg can sit anywhere along the plate. To keep the strength, the foot was made 4.4 mm thicker on top, so there is still a full 5 mm of plastic over the cut, and the ears are 9.4 mm tall with Ø7.5 counterbores so 12 mm screws still reach the deck. Setting: `ANG_EXTRA`, `RELIEF`.

![](previews/7_bracket_underside.png)
- **Deck screws:** 4, through ears past each end of the plate, so a screwdriver reaches them with the servo fitted. Countersunk for Ø3–3.5 mm wood screws.
- **One file for both sides:** turn it round for the other side. The servo body then points forward on one side and back on the other, and the gears don't care which.
- **Checked against the gears, a servo model and the arm strip:** nothing touches anywhere from 55° below horizontal to straight up.
- **Space it needs:** about 58 mm of deck outboard of the arm's inner face, and 88 mm along the robot.

**Estimated, not measured:**
- MG996R sizes: body 40.7 × 19.7 mm and tab holes 49.5 × 10 mm are the usual datasheet figures. The bracket depends on these. Hold your servo against the printed window and check before fitting.
- The shaft's distance from the end of the body, the tab height and the horn hub height are guesses. They only set where the bracket ends up on the deck, which you fix when fitting, so they don't change the part.

**Fitting (per side)**
1. **Check the metal angle under the pivot.** Its flat leg goes under the bracket, between the ears. If a screw head in that leg is taller than 2.6 mm, the bracket will rock: raise `ANG_EXTRA`. Also check the angle's upright leg: the servo gear turns in the same plane as the arm, so if the arm lies flat on the post, the gear can rub the angle's screw heads. Turn the arm by hand with the gears fitted and look.
2. Bolt the gear to the arm strip (see above).
3. Centre the servo first: power it and send it to the angle you want for the arm's middle position. Then push the pinion onto the spline and screw it down through the Ø6 hole.
4. Fit the servo in the bracket with 4 × M3 × 10 bolts. The nuts go on the outer face. Leave them finger-tight, with the servo at the middle of the slots.
5. Stand the bracket on the deck and slide it until the pinion meshes with the arm gear and is straight below the pivot. The gear faces should line up, and the shaft should be square to the gear.
6. Slide the servo up or down in the slots until a strip of paper fed through the mesh is lightly gripped, then tighten the 4 bolts.
7. Mark the 4 deck holes, drill pilot holes and screw the bracket down. Swing the arm through its full travel by hand with the servo off. It should not tighten or skip anywhere.

**If the deck is soft** (cardboard or foam board), screws won't hold against the gear's push. Use M3 bolts right through the deck with washers underneath. If the teeth skip under load, the bracket is moving: add a strap from the plate top to the post.

## Numbers

| | |
|---|---|
| Module | 1.667 (= 50 mm × 2 / 60 teeth). Both gears are printed, so a non-standard module is fine. |
| Pitch Ø | pinion 33.3 mm, arm gear 66.7 mm |
| Outside Ø | pinion 36.7 mm (flange 40), arm gear 70.0 mm |
| Pressure angle | 20° |
| Backlash | 0.25 mm. About 0.5° of play at the pinion, 0.25° at the arm, about 2 mm at the 50 cm tip. Gravity and the counterbalance spring keep the teeth pressed on one side, so it won't rattle. |
| Checked | No tooth overlap at any point of the mesh. Arm vs pinion: clear from −55° to +90°. |

**Torque:** the arm needs about 10.2 kg·cm with the arm horizontal (133 g at 50 cm + 140 g of links). With this gear, each servo side gives twice its torque. Two MG996Rs (one gear pair per side) give about 16–20 kg·cm steadily, which is a good margin even before the counterbalance spring.

## Parts (`parts/`, print orientation, no supports)

| File | Qty | Print |
|---|---|---|
| `01_arm_gear_40T.stl` | 1 per side | Channel face on the bed, counterbores up. |
| `02_servo_pinion_20T_MG996R.stl` | 1 per side | Horn flange on the bed, teeth up. The horn pocket's roof is a short bridge. |
| `03_servo_bracket_MG996R.stl` | 1 per side | Tab face on the bed; the foot and gussets stand up. 88 × 45 × 30 mm, about 24 cm³ solid. 4 walls, 40 % infill. |

The gears and the bracket work on both sides as printed. Print the teeth strong: **0.16 mm layers, 4 walls, 40 % infill** or more.

## Hardware (per side)

- 2 × M3 × 12 bolts + nuts (gear to arm). Drill 3.2 mm through the arm strip using the gear as a template. A drop of CA glue in the channel helps.
- The MG996R, its double-arm horn and its centre screw.
- 4 × M3 × 10 bolts + nuts (servo tabs to bracket).
- 4 × wood screws, Ø3–3.5 mm, about 12 mm long (bracket to deck), or M3 bolts through the deck if it's soft.

## Not done yet

- **Firmware:** R/F will drive the two MG996Rs as a mirrored pair. The servo moves twice the arm angle, so the arm limits need setting on the robot.

## Regenerating

```
SEG=96 python scripts/export.py .
```

Bracket settings are in the second half of `scripts/build.py`: `PIVOT_H` (pivot height above the deck), the MG996R sizes, `ADJ` (slot travel), `BR_W`, `FOOT_L` and `BODY_DIR` (which way the servo body points).

Gear settings at the top of `scripts/build.py`: `CD` (centre distance), `Z_PIN`/`Z_GEAR`, `BACKLASH`, `FACE`, `BORE_D`, `ARM_W`/`ARM_T`, `BOLT_R`, horn sizes, and `SERVO_AT` (the servo's direction from the pivot, used for the clearance check and previews).
