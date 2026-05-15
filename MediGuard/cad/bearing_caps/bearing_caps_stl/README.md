# Bearing caps: a two-piece pin through the bearing and the L hinge

Two printed caps join through the middle of an 8 × 24 × 11 mm bearing (628 size, 11 mm wide) and the L hinge's 8 mm hole. They take the place of a rod or bolt.

![](previews/2_section.png)
![](previews/1_iso_on_l_hinge.png)

## How it works

- **Cap A (bearing side):**
  - Its head is 11.5 mm across and sits on the bearing's free face.
  - Its 7.95 mm pin goes into the bearing.
- **Cap B (L hinge side):**
  - Its head is 14 mm across and sits on the inside of the L hinge.
  - Its 7.95 mm pin goes through the L hinge hole and into the bearing from the other end.
- **One M3 × 18 screw** goes through cap B's head and pin and threads into cap A's pin (about 5 mm of thread).
  - Its head sits flush in a counterbore in cap B.
- **Clamping:** tightening the screw squeezes this stack:

  **cap B head | L hinge leg | L hinge boss | bearing inner ring | cap A head**

  - The two pins meet in the middle of the bearing, 0.4 mm apart. Both pins are guided by the bearing's bore, so they stay in line. Because they don't touch, the screw squeezes the stack instead of pushing pin against pin.
- **Inner ring only:** cap A's head and the L hinge's boss are both 11.5 mm across, smaller than the inner ring (12 mm). So nothing rubs the outer ring or the shields.
- **What turns:** the L hinge, both caps and the inner ring turn as one part. The outer ring goes in your stand.

**The L hinge has changed:** it now has a 1 mm raised boss, 11.5 mm across, round the 8 mm hole on its outer face. Without it, the L hinge's flat face would rub the bearing's outer ring. Reprint it from `cad/l_hinge` (4.0 g, 14 min).

## Parts (`parts/`, already in print orientation, no supports)

| File | Print | With your OrcaSlicer profile |
|---|---|---|
| `01_cap_A_bearing-side.stl` | Head on the bed, pin up (prints round) | 0.5 g · 3.5 min |
| `02_cap_B_through-L-hinge.stl` | Head on the bed, pin up | 1.1 g · 7 min |

For the pins, 4 walls or 100 % infill makes them stronger, at almost no extra filament.

## Hardware

- 1 × bearing, 8 × 24 × 11 mm
- 1 × M3 × 18 screw, socket head or pan head. It cuts its own thread in cap A.

## Assembly

1. **Test the fit.** Push each pin into the bearing. It should slide in with light thumb pressure. If not, sand the pin (it's printed at 7.95 mm for an 8 mm bore).
2. **Cap B:** push it through the L hinge from the inside of the L, then into the bearing (with the bearing already in your stand).
3. **Cap A:** push it into the bearing from the free side.
4. **Screw:** drive the M3 × 18 through cap B's head until it's snug. The L hinge should then turn freely with the inner ring, with no play.

## Regenerating

```
SEG=48 venv/bin/python scripts/check.py      # overlaps, clamp stack contacts, screw engagement
SEG=96 venv/bin/python scripts/export.py .   # parts/, assembly STL, previews/
```

The settings you're most likely to change are at the top of `scripts/build.py`:

- `PIN_D`: pin diameter.
- `HEAD_A_D`, `HEAD_B_D`: head sizes.
- `JOINT_GAP`: gap between the pin ends.
- `M3_LEN`: screw length.
- `BRG_W`: bearing width.

The script reads the L hinge's hole position, thickness and boss from `cad/l_hinge/scripts/build.py`, so the caps follow it if the L hinge changes.
