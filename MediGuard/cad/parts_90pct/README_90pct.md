# 90% scaled parts

Every part in `../robot_print_parts/` scaled uniformly to 90% (mm, print orientation unchanged). Print quantities are the same as in the main README (hinge caps ×2, sleeves ×2, spacers ×6).

The bought parts stay full size, so check these before printing:

| Interface | Full size | At 90% | Effect |
|---|---|---|---|
| Gripper ball | 40 mm | grips ~36 mm | A 40 mm ball will not fit between the closed jaws. |
| SG90 servo pocket (gripper) | 22.8 × 12.6 mm, tab holes 27.8 mm apart | 20.5 × 11.3 mm, 25.0 mm apart | The servo will not fit the frame. |
| TT motor holders (second-layer plate) | spaced for a TT motor | 10% narrower | The motors will not fit between the walls. |
| M3 bolt holes | Ø3.4 | Ø3.06 | Too tight for M3: drill out to 3.4 mm. |
| M3 spacer height | 47 mm (50 mm layer) | 42.3 mm (45 mm layer) | Fine; use 5 mm shorter bolts. |
| Arm-tip holes / hinge caps | 28 / 27.5 mm | 25.2 / 24.75 mm | Still match, if the arm and caps are both printed at 90%. |
| Gears | module 2 | module 1.8 | Still mesh with each other. |
| Camera riser slots | ~27 mm square | ~24 mm square | May not match the Cytron kit's base. |
| Wheels | 66 mm | 66 mm (not printed) | Ground clearance and the arm's grab angle change slightly. |

Mixing 90% and full-size parts will not fit together; print the whole set at one scale.
