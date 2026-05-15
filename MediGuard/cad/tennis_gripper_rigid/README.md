# Rigid tennis-ball gripper

A stiffer version of [`tennis_gripper_compact`](../tennis_gripper_compact/). The drive, the 60 to 78 mm jaw gap, the servo angles, the 66 mm horn span and the pitch bracket are the same, so the control code and the robot side don't change.

**Reprint parts 01 to 04. Keep your pinion and pitch bracket** (05 and 06 are the same as before).

![](previews/1_iso_gripping_vs_open.png)

## What was loose, and what changed

| Joint | Before | Now |
|---|---|---|
| Finger to jaw | 2 self-tapping screws in one row; screws unreachable once assembled | The finger has a 13 mm tongue that goes down into the jaw. 2 × M3 bolts pull it flat against a wall, into steel nuts. The bolt heads face outward, so you can retighten them any time |
| Jaw slide | Fixed 0.2 mm clearance, about ±0.6 mm of rock at the ball | An adjustable V-strip (gib) on each jaw, pushed in by 2 screws, takes out all the play |
| Rack | Thin free beam, about 0.25 mm of bend away from the pinion | Joined to the jaw's side wall, about 0.01 mm |
| Pitch lugs | Separate parts, 2 bolts each | One part with the plate, with ribs and gussets. About 2.3 × stiffer sideways |
| Jaw servo | Held by its 2 tab screws only | Also sits in a pocket, so its case can't twist |
| Open end | Jaw could slide off the rails | A stop screw on each side |

These are calculated figures (6 N at the ball, solid plastic), not measurements. `scripts/stiffness.py` has the sums.

## Print (`parts/`, already in print orientation, no supports)

| File | Qty | Material | Notes |
|---|---|---|---|
| `01_frame.stl` | 1 | PLA or PETG | Stands on the two rail tops, 66 mm tall. Use a 5 mm brim and 4 walls. |
| `02_jaw_x2.stl` | 2 | **PETG** | 100 % infill |
| `03_gib_x2.stl` | 2 | **PETG** | 100 % infill |
| `04_finger_x2.stl` | 2 | PLA or PETG | 4 walls |
| `05_pinion_..._UNCHANGED.stl` | – | | Only if you need a spare |
| `06_pitch_bracket_..._UNCHANGED.stl` | – | | Only if you need a spare |

Sliced with your 0.20 mm PLA profile (its normal walls and infill, not the heavier settings above), parts 01 to 04 take **about 2 h 46 min and 46 g**. The extra walls and infill will add to both.

The printed parts that move weigh about 48 g, against 39 g before.

## Hardware

- 4 × M3 × 12 bolts + 4 × M3 nuts: fingers
- 4 × M3 × 6 screws: gibs
- 2 × M3 × 6 screws: open-end stops
- The servo, horn and lug screws from the old gripper

## Assembly

1. **Test the slide.** Rest a gib in its jaw, with the V facing the rail, and slide both onto the bare frame from the end. With the gib screws out it should be loose. Clean any flare off the rails if it isn't. Take it off again.
2. **Finger nuts.** Push 2 nuts up into the slots under each jaw. Pull each one fully home with a bolt.
3. **Fingers.** Drop the tongue into the jaw, grip face inward, and tighten 2 × M3 × 12 from the outside. There should be no gap between the tongue and the wall.
4. **Gib screws.** Start 2 × M3 × 6 in each jaw's side, but leave them backed off.
5. **Pinion.** Press the trimmed cross horn (arms 10 mm or less) into the pinion. Stand it over the plate hole, hub down, loose and free to turn. It must go in before the jaws.
6. **Jaws.** Slide one on from each end, racks first, with the gib in place. Hold the pinion up from below with a pen and squeeze both jaws in together until the grip faces are 60 mm apart. Both must be 30 mm from the pinion centre. If one is about 4.7 mm off, it's a tooth out.
7. **Stop screws.** Put one M3 × 6 up through each end of the plate from below. The jaws can no longer come off.
8. **Set the gibs, before fitting the jaw servo.** Turn each jaw's 2 screws in a little at a time until the wobble just disappears, then back off about 1/16 turn. **The jaws must still slide easily by hand.** Too tight wastes grip force and can stall the servo.
9. **Jaw servo.** Power it, set the closed angle, unplug it, then push it up into its pocket and fit the 2 tab screws and the horn screw.
10. **Pitch joint.** Slide the lugs down over the horns and screw into the horn arms with M2 × 8. Use holes on **both** arms of each horn, above and below the centre. Then fit the horn screws.

Check the finger bolts and gib screws again after the first 20 or so grips. If the gib wears, turn its screws in slightly.

## Checks and regenerating

`scripts/check.py` covers part overlap at four jaw positions, gear mesh, slide play, the end stops, each assembly step, screwdriver access, ball entry and the ±130° pitch sweep.

```
pip install numpy trimesh matplotlib manifold3d==3.5.5
SEG=48 python scripts/check.py
SEG=96 python scripts/export.py .
```
