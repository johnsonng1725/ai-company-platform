# Compact tennis-ball gripper

This is a flat-plate rack-and-pinion gripper for a 67 mm tennis ball:

- **Drive:** one SG90 hangs 6.5 mm under a 3 mm base plate on two screw posts. It turns a pinion between two racks.
- **Jaws:** each rack is printed in one piece with its carriage (the *jaw*). The jaw straddles both side rails. A printed V-ridge on each of its side walls runs in a V-groove along each rail, so there are no extra sliding parts. Print the jaws in PETG so they slide against the PLA rails.
- **Fingers:** frame-style fingers bolt onto the jaws.
- **Pitch:** two lugs under the plate clamp onto the horns of the same twin-MG90S pitch bracket as before.

![](previews/1_iso_gripping_vs_open.png)

## Compared with the previous design

| | Previous | Compact |
|---|---|---|
| Printed parts (without the pitch bracket) | 7 parts · 73 g · about 4 h 00 min | **8 small parts · 39 g · about 2 h 14 min** |
| Size, SG90 bottom to finger tip (L × W × H) | 140 (open) × 36 × 107 mm | **92 × 41 × 87 mm** |
| Moving mass, without the ball | about 95 g | **about 53 g** |
| Pitch servo load when holding a ball level | 1.0 kg·cm | **0.8 kg·cm** (2 × MG90S = 3.6 kg·cm) |
| Pitch range | ±110° | **±130°** |

## Key numbers

- **Jaw gap:** 78 mm open and 60 mm closed. The ball touches at about 66 mm, which leaves 3 mm of squeeze per side.
- **Opening clearance:** 5.5 mm per side over a nominal ball, and 4.7 mm over a 68.6 mm ball.
- **Servo travel:** 9 mm per jaw, which is **57° of servo rotation**. The ball is touched 20° after closed.
- **Grip force:** about 6 N per finger with an SG90 at stall and PETG jaws.
  - The rack pushes the jaw near rail height but the ball pushes back 38 mm higher, so the jaw tilts on its rails. Rail friction then takes about a third of the force.
  - The jaw side walls are 32 mm long so the jaws can't jam. With PLA jaws, expect about 5.4 N per finger.
- **Over-close stop:** each rack's free end hits the other jaw at about a 56 mm gap. That's a hard stop, so a bad command can't jam the gears.
- **Ball position:** 49.5 mm above the plate, 1.5 mm over the pinion.
- **Gears:** module 1.5, 12-tooth pinion with +0.3 profile shift (no undercut), 20° pressure angle.
  - Tips trimmed to r 10.6 so each pinion tooth keeps a 1.07 mm tip (two nozzle lines), not 0.6 mm.
  - 0.3 mm backlash gives 0.14 mm clearance per tooth side, and still 0.09 mm with both jaws pushed 0.15 mm into the pinion.
  - Contact ratio 1.44.
  - The bed-side edge of the pinion and rack teeth is stepped in 0.3 mm, so the squashed first layer doesn't rub.
  - Root stress at SG90 stall is about 4 MPa, roughly 8× margin in PLA.

## Parts (`parts/`, already in print orientation, no supports)

| File | Qty | Print |
|---|---|---|
| `01_base_plate.stl` | 1 | Upside down, standing on the rail tops, servo posts up. The plate between the rails prints as a 24 mm bridge, which any decent printer handles without supports. |
| `02_lug_x2.stl` | 2 | Slotted face on the bed. |
| `03_pinion_m1.5_z12.stl` | 1 | Gear top on the bed. 0.12 to 0.16 mm layers, 100 % infill. |
| `04_jaw_x2.stl` | 2 | **PETG** (PLA works with about 15 % less grip). Top face on the bed, 100 % infill. |
| `05_finger_x2.stl` | 2 | Grip face on the bed (the knurl prints on the first layers). |
| `06_pitch_bracket_2xMG90S.stl` | 1 | Unchanged from the previous design. |

With your OrcaSlicer profile (0.20 mm, 3 walls, 15 %), a full set takes **2 h 51 min and 49 g**. That includes the bracket, which is 37 min and 10 g of it.

## Hardware

- **Gripper servo:** 1 × SG90 or MG90S, with its 2 tab screws and its horn screw. Trim the cross horn's arms to **10 mm or less from the centre**.
- **Pitch servos:** 2 × MG90S with double-arm horns, plus their tab screws and horn screws.
- **Fingers:** 4 × M3 × 12 self-tapping screws, going up through each jaw into its finger.
- **Lugs:** 4 × M3 × 10 bolts and 4 × M3 nuts. The bolts go up through the lug flange and the plate, and the nuts sit on top of the plate.
- **Horn arms:** 2–4 × M2 × 8 self-tapping screws per lug, into the horn arms. Use the lug holes that line up with your horn.
- **Bracket mount:** 4 × M3 to mount the bracket (holes at ±24 × ±7 mm).

## Assembly

Order matters. The pinion's bottom flange sits under the racks (it keeps the pinion from lifting), so it can't drop in from above. It has to be in place, loose and free to turn, **before** the jaws go on. The servo is fitted last, from below.

1. **Check the rails.** On the bare plate, slide each jaw on from one end and check that it runs freely, then take it off again.
   - Scrape any first-layer flare off the rail tops and the V-groove edges.
   - Add a little PTFE or silicone grease to the grooves.
   - Play is about ±0.2 mm. If a jaw binds, the clearance is `GV_CL` in `build.py`.
2. **Fingers.** Screw each finger onto its jaw with 2 × M3 × 12 from underneath. Do it now: once the jaw is on the rails, the screw heads are only 8 mm above the plate and you can't reach them.
3. **Lugs.** Bolt one lug under each end of the plate, slotted faces pointing inward: M3 × 10 up through the lug flange and the plate, nuts on top. Tighten them now, while nothing covers the nuts.
4. **Pinion, loose.** Press the trimmed cross horn (arms 10 mm or less from the centre) into the pinion's underside. Stand the pinion over the plate hole with the horn hub down through the hole. Don't fit the servo yet. The pinion must be able to turn freely.
5. **Jaws.** Slide one jaw on from each end, racks first. Hold the pinion up at working height: push the horn hub up from below with a pen through the plate hole. Then squeeze both jaws toward the centre. The free pinion turns and pulls them in together. Stop at the closed position, 60 mm between the grip faces.
   - Check both grip faces are the same distance (30 mm) from the pinion centre. If they differ by about 4.7 mm, one rack went in a tooth off. Slide that jaw back out until it disengages and go again.
   - When you let go, the pinion drops a few mm. That's fine as long as nothing turns it.
6. **SG90.** Power it, command the closed angle (about 30°), then unplug it.
   - Offer it up from below, body toward +X. Push the spline up into the horn hub, which lifts the pinion back into mesh. Wiggle a jaw ±1 mm if the spline doesn't find its tooth.
   - Screw its two tabs to the two 6.5 mm posts with the SG90's own screws.
   - Drive the horn screw down through the hole in the top of the pinion.
   - Don't fit the pinion to the servo first and push the jaws on afterwards. The pinion has to turn about 176° from the first tooth to closed, which is past the SG90's range.
7. **Calibrate the grip.** The spline only goes on in steps of about 17°, so closed can be up to ±8° off. Find the angle that gives exactly 60 mm and use it as "closed". Open is closed + 57°.
8. **Pitch joint.**
   1. Mount the bracket (4 × M3, holes at ±24 × ±7 mm). Fit the MG90S pair in it, cable ends down through the notches. With the horns on, the two horn faces are **66 mm apart**, the same as the lug slot floors.
   2. Power both, command pitch 0 (90° each), and fit the horns with the arms vertical.
   3. Lower the gripper so the horn arms slide up into the lug slots.
   4. Screw through the lugs into the horn arms (M2 × 8, the holes that line up with your horn).
   5. Leave a slack loop in the SG90 cable around the pitch axis, so it isn't pulled tight anywhere in ±130°.

## Control

```
grip  : SG90 = closed + 57.3° × (gap − 60) / 18      open = closed + 57°, contact ≈ closed + 20°
        squeeze: command closed + 10°
pitch : servo A = 90° + p + trimA,  servo B = 90° − p + trimB     (p within ±130°)
```

Trim the two pitch servos until their combined idle current is at its lowest, so they don't fight each other.

There's no stop at the open end. If you push a jaw past "open" by hand while the servo is unpowered, it can slide off the end of the rails. Keep the servo commands between closed and open.

## Regenerating

```
python3 -m venv venv && venv/bin/pip install numpy trimesh manifold3d matplotlib
SEG=48 venv/bin/python scripts/check.py      # collisions, gear mesh, ball, rail play, pitch sweep
SEG=96 venv/bin/python scripts/export.py .   # parts/, assembly STLs, previews/
```

Every dimension is a parameter at the top of `scripts/build.py`.

## Measured on your build (fixed in this version)

- **SG90 horn height:** the horn arms sit 10.5 mm above the case top (`SG["arm_above_case"]`), not 4.0. The servo hangs 6.5 mm lower on two posts (`SG_DROP`) so the pinion stays level with the racks. The pitch axis moved down by the same 6.5 mm (now 45.9 mm under the plate).
- **Pitch slot span:** the lug slot floors are 66.0 mm apart (`SLOT_SPAN`). The bracket spaces the two MG90S so their horn faces land exactly there, with each case bottom 0.5 mm off the centre spine. If your MG90S horn faces measure more than 31.0 mm from the case bottom (`MG["horn_face"]`), change that value and regenerate. The bracket absorbs up to 0.5 mm extra per side by closing the gap at the spine. Beyond that, also reduce `SPINE_T`. The build script stops with an error if the servos would overlap the spine.

## Going back to PTFE runners

Run `GUIDE=ptfe` before `scripts/export.py` to get the earlier version back. It has 16 mm jaws, each carrying two 16 mm pieces of 4 mm PTFE Bowden tube in its side walls. You need to reprint the plate and both jaws.
