# L hinge: M4 nut trap + 8 mm hole

![](previews/1_iso.png)

- **Size:** 30 × 30 mm legs, 20 mm wide, 5 mm thick. A 5 mm 45° web runs along the inside corner for stiffness.
- **Flat leg:** an M4 clearance hole (4.5 mm) with a hex trap in the inner face, centred 20 mm from the outer corner.
  - The trap is 7.3 mm across the flats and 3.4 mm deep, for a standard M4 nut (7.0 × 3.2 mm). The nut presses in and can't spin.
  - 1.6 mm of plastic is left under the nut. The bolt goes in from the outside.
- **Standing leg:** an 8 mm hole (the 628ZZ bore size), also centred 20 mm from the corner. It's modelled at 8.2 mm because printed holes come out about 0.2 mm small, so it should end up close to 8.0.
- **Walls:** about 6 mm of plastic is left round both holes.
- **Boss:** a 1 mm raised ring, 11.5 mm across, round the 8 mm hole on the outer face. It presses on the bearing's inner ring only, so the outer ring can turn freely (see `cad/bearing_caps`). Set `BOSS_H = 0` to remove it.
- **Print:** 4.0 g and 13 min with your OrcaSlicer profile.

## Print (`parts/l_hinge_M4nut_8mm.stl`, already oriented)

On its side, with the L profile on the bed. Layers then run round the corner, so the corner is as strong as the plastic. If you printed it standing on a leg, the other leg could split off along a layer line.

On its side, both holes are horizontal, so they have no flat roof to droop:

- **8 mm hole:** has a small 45° point (teardrop) at the top.
- **M4 nut trap:** set with one corner pointing up, so its roof is a self-supporting 120° peak.

No supports needed. If you need a perfectly round 8 mm hole, set `TEARDROP = False` and print it with supports or ream it.

## Regenerating

```
SEG=96 venv/bin/python scripts/export.py .
```

All the sizes are parameters at the top of `scripts/build.py`:

- `W`, `T`: width and leg thickness.
- `NUT_L`, `HOLE_L`: leg lengths.
- `HOLE_C`, `NUT_C`: where each hole sits, measured from the outer corner.
- `HOLE_D`: the 8 mm hole.
- `NUT_FIT`: how tight the nut trap is.
- `CH`: the corner web.
