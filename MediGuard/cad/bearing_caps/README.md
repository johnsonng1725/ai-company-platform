# Bearing caps: a two-piece pin through the bearing and the L hinge

Two printed caps join through the middle of an 8 × 24 × 8 mm bearing (628ZZ) and the L hinge's 8 mm hole. They take the place of a rod or bolt.

![](previews/2_section.png)
![](previews/1_iso_on_l_hinge.png)

## How it works

- **Cap B (yellow):**
  - Its head is 14 mm across and sits on the inside of the L hinge, on your board.
  - The pin leaves 9 mm between the head and the bearing for the L hinge + board (`STACK_T`).
  - **15 mm overall** (head 2.7 + pin 12.3), on request. The tip is 7.7 mm shorter than the full-length pin (`PIN_CUT`). With 9 mm of L hinge + board, it goes 3.3 mm into the 8 mm bearing and stops 4.7 mm short of its free face.
  - One solid 7.95 mm pin goes through the L hinge hole and the **whole** bearing, and sticks out 3 mm past the bearing's free face.
- **Cap A (orange):** a hollow cap, like a hat, that presses over that 3 mm of pin. **No screw:** it stays on by friction.
  - Its brim is 25 mm across and **covers the whole bearing face** (24 mm).
  - Only the 11.5 mm ring in the middle touches the bearing, on the inner ring.
  - The rest of the brim stands 0.8 mm off the bearing, so it turns with the pin without rubbing the outer ring.
  - The back of the cap slopes in at 45° to the closed end.
- **What it holds together:** pressed home, the cap holds this stack together:

  **yellow head | board | L hinge leg | L hinge boss | bearing inner ring | cap rim**

  - The pin end stops 0.4 mm short of the inside of the cap, so the rim seats on the inner ring and not on the pin end.
- **Inner ring only:** the cap rim and the L hinge's boss are both 11.5 mm across, smaller than the inner ring (12 mm). So nothing rubs the outer ring or the shields.
- **Fit:** the cap's hole is modelled 0.1 mm bigger than the pin (8.05 mm). Printed holes come out about 0.15 mm small, so it ends up a light press fit.
  - If it's loose, add a drop of CA glue, or lower `CUP_ID` to 8.0.
  - If it's too tight, sand the pin end.
- **What turns:** the L hinge, both caps and the inner ring turn as one part. The outer ring goes in your stand.

**The L hinge has changed:** it now has a 1 mm raised boss, 11.5 mm across, round the 8 mm hole on its outer face. Without it, the L hinge's flat face would rub the bearing's outer ring. Reprint it from `cad/l_hinge` (4.0 g, 14 min).

## Parts (`parts/`, already in print orientation, no supports)

| File | Print | With your OrcaSlicer profile |
|---|---|---|
| `01_cap_A_hat.stl` | Closed end on the bed, opening upward. The 45° slope holds the brim up, so no supports. | 1.3 g · 4 min |
| `02_cap_B_pin_through-L-and-bearing.stl` | Head on the bed, pin up (prints round). 15 mm tall. | about 0.8 g |
| `02b_cap_B_pin_10mm_overall.stl` | Short version of cap B: head Ø14 × 2.7 + pin Ø7.95 × 7.3 = **10 mm overall**. Head on the bed, pin up. With 9 mm of L hinge + board the pin does **not** reach the bearing (it stops 1.7 mm short), so use it only where the stack under the head is 7 mm or less. | about 0.6 g |
| `02c_cap_B_pin_20mm_overall.stl` | Long version of cap B: head Ø14 × 2.7 + pin Ø7.95 × 17.3 = **20 mm overall**. Head on the bed, pin up. With 9 mm of L hinge + board the pin goes **through the whole bearing** and sticks out only 0.3 mm, too little for cap A to grip (it needs about 3 mm, i.e. 23 mm overall). | about 1.1 g |
| `02d_cap_B_pin_19mm_overall.stl` | Cap B: head Ø14 × 2.7 + pin Ø7.95 × 16.3 = **19 mm overall**. Head on the bed, pin up. With 9 mm of L hinge + board the pin goes 7.3 mm into the 8 mm bearing and stops 0.7 mm short of its free face. Cap A can't grip it. | about 1.0 g |

For the pin, 4 walls or 100 % infill makes it stronger, at almost no extra filament.

## MG996R horn version of cap A: `03_cap_A_hat_MG996R_horn.stl`

Use it in place of `01_cap_A_hat.stl` when an MG996R servo turns the pin.

![](previews/5_hat_MG996R_horn.png)

- **What changed:** a 2.5 mm layer, 25 mm across, is added to the hat's closed end. It has a slot the shape of the servo's double-arm horn. The hat is **8.5 mm** tall, up from 4.9 mm: the closed end is also thickened from 1.5 to 2.6 mm (`HORN_HAT_H`). The back is a solid 25 mm cylinder, with no 45° slope: the horn layer holds the brim up when printing. Everything on the bearing side is unchanged.
- **Slot:** 38.0 mm long and 12.2 mm wide at the hub (your caliper readings), plus 0.3 mm clearance, and 2.5 mm deep. The horn is longer than the 25 mm hat, so its arms stick out about 6.5 mm on each side. The slot walls inside the hat take the turning force.
- **Estimated, not measured:** arm-end width 7.0 mm (`HORN_W_TIP`). The horn must be 2.5 mm thick or less to sit flush.
- **Centre screw:** the pin sits right behind the closed end, so there is no recess for the horn's centre screw head. Fit the horn **without** that screw: glue the horn into the slot (CA glue), then push it onto the servo's spline. The servo mount and the bearing keep everything in line along the axis.
- **Print:** slot face on the bed, opening up. The slot's roof is a short 12.5 mm bridge, so no supports are needed.

## Hardware

- 1 × bearing, 628ZZ (8 × 24 × 8 mm). No screws.

## Assembly

1. **Test the fit.** Push the pin into the bearing. It should slide in with light thumb pressure. If not, sand it (it's printed at 7.95 mm for an 8 mm bore).
2. **Yellow:** push it through the L hinge from the inside of the L, then all the way through the bearing (with the bearing already in your stand). Its end sticks out 3 mm.
3. **Orange:** press the cap over the pin end until its centre ring sits on the bearing's inner ring. A vice or a firm squeeze helps. The brim should then cover the bearing with a small even gap, and the L hinge should turn freely with the inner ring.
   - If the bearing sits flush in your stand, the brim also runs 0.8 mm off the stand's face. Check that nothing on the stand sticks out within 12.5 mm of the axis.

## Regenerating

```
SEG=48 venv/bin/python scripts/check.py      # overlaps, stack contacts, cap gap and fit
SEG=96 venv/bin/python scripts/export.py .   # parts/, assembly STL, previews/
```

The settings you're most likely to change are at the top of `scripts/build.py`:

- `PIN_D`: pin diameter.
- `PIN_OUT`: how far the pin sticks out past the bearing.
- `CUP_OD`, `CUP_ID`: size of the centre ring, and how tightly the cap presses onto the pin.
- `COVER_D`, `STANDOFF`: brim diameter, and its gap from the bearing.
- `CUP_GAP`: gap between the pin end and the inside of the cap.
- `HEAD_B_D`: cap B's head size.
- `PIN_CUT`: how much shorter the yellow pin tip is made (7.7 mm gives 15 mm overall with the 2.7 mm head).
- `STACK_T`: thickness of the L hinge + board, from under the yellow head to the bearing.
- `BRG_W`: bearing width.

The script reads the L hinge's hole position, thickness and boss from `cad/l_hinge/scripts/build.py`, so the caps follow it if the L hinge changes.
