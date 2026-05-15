# Cap Ø35 mm with Ø5 mm pin

| Part | Size | Print |
|---|---|---|
| `parts/cap_35mm_pin_5mm.stl` | head Ø35 × 3 mm, pin Ø5 × 5 mm (8 mm overall) | 2.2 g · 6 min, head down, no supports |

- 1 mm 45° cone where the pin meets the head for strength; 0.5 mm chamfer on the pin tip; 0.4 mm chamfer on the bed edge.
- The pin is modelled at exactly 5.00 mm. For a tight hole, print one and sand, or change `PIN_D` in `scripts/build.py`.
- Rebuild: `SEG=96 python scripts/build.py .`
