# Cap Ø35 mm with Ø5 mm pin

| Part | Size | Print |
|---|---|---|
| `parts/cap_35mm_pin_5mm.stl` | head Ø35 × 3 mm, pin Ø5 × 8 mm (11 mm overall) | ~2.3 g, head down, no supports |

- 1 mm 45° cone where the pin meets the head for strength; 0.5 mm chamfer on the pin tip; 0.4 mm chamfer on the bed edge.
- The pin is modelled at exactly 5.00 mm. For a tight hole, print one and sand, or change `PIN_D` in `scripts/build.py`.

## MG996R horn version: `parts/cap_35mm_pin_5mm_MG996R_horn.stl`

Head Ø35 × **6 mm** (thickened from 3) with a horn pocket in its underside; same Ø5 × 8 mm pin on top, so **14 mm overall**. Preview: `previews/cap_35mm_pin_5mm_MG996R_horn.png`.

- **Pocket:** shaped like the double-arm horn, 38.0 mm long and 12.2 mm wide at the hub (your caliper readings), +0.3 mm clearance, 2.6 mm deep. The horn is longer than the cap, so its tips stick out ~1.6 mm each side.
- **Centre recess:** Ø7 × 2.2 mm for the horn's centre screw head. Screw the horn onto the servo first, then press the cap over it.
- **Estimated, not measured:** arm-tip width 7.0 mm (`HORN_W_TIP`) and horn thickness 2.6 mm (`HORN_T`). Measure both and change them in `scripts/build.py` if they differ.
- **Holding it on:** the pocket carries the turning force. The pin covers the centre screw, so nothing screws the cap down: use a drop of CA glue, or drill 1.5 mm through the cap using the horn's outer holes as a guide and fit the horn's small screws.
- **Print:** head on the bed, pocket facing down. The pocket roof is a 12 mm bridge, which prints without supports on most printers.

- Rebuild: `SEG=96 python scripts/build.py .`
