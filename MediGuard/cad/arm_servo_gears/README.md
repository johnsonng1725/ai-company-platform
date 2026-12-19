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

The gears are symmetrical, so the same files work on both sides. Print the teeth strong: **0.16 mm layers, 4 walls, 40 % infill** or more.

## Hardware (per side)

- 2 × M3 × 12 bolts + nuts (gear to arm). Drill 3.2 mm through the arm strip using the gear as a template. A drop of CA glue in the channel helps.
- The MG996R, its double-arm horn and its centre screw.

## Not done yet

- **Servo bracket:** holds the MG996R 50 mm below the pivot, in line with it. It needs to be rigid: if the servo can move away from the gear, the teeth skip.
- **Firmware:** R/F will drive the two MG996Rs as a mirrored pair. The servo moves twice the arm angle, so the arm limits need setting on the robot.

## Regenerating

```
SEG=96 python scripts/export.py .
```

Settings at the top of `scripts/build.py`: `CD` (centre distance), `Z_PIN`/`Z_GEAR`, `BACKLASH`, `FACE`, `BORE_D`, `ARM_W`/`ARM_T`, `BOLT_R`, horn sizes, and `SERVO_AT` (the servo's direction from the pivot, used for the clearance check and previews).
