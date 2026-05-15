# Motor-to-screw coupler

Joins the N20 gear motor's 3 mm D-shaft to a pan-head screw, so the screw spins with the motor.

![](previews/1_coupler_on_motor_shaft.png)
![](previews/2_heat_press_the_head_in.png)

## How it works

- **Motor end (bottom):** a D-shaped bore (3.12 mm, flat 2.62 mm) pushes onto the N20 shaft and takes 8.8 mm of it.
  - An M3 grub screw goes in from the side onto the shaft's flat, so it can't slip.
  - The bottom sits 1.8 mm above the holder's cap, clear of the 2 × M1.6 screw heads.
- **Screw end (top):** a round hole 7.4 mm across, 0.6 mm smaller than the screw's 8 mm pan head.
  - Heat the screw and press the head in from the top. The plastic melts round the head and into its cross recess, then sets. That holds the screw against turning (both directions) and against pulling out.
  - A 4.2 mm well under the hole takes the plastic the head pushes ahead of it, so the head can go all the way down (0.2 mm below the top face).
  - A small chamfer at the mouth centres the hot head.
- **Size:** 13 mm across, 14.7 mm tall. It turns clear of the arm-stand holder at any angle.

## Part (`parts/`, already in print orientation, no supports)

| File | Print | With your OrcaSlicer profile |
|---|---|---|
| `motor_screw_coupler.stl` | Motor end on the bed. | 1.4 g · 7 min |

Print it with 100 % infill or 4+ walls: it carries all the motor's torque.

## Hardware

- Your pan-head screw. The model assumes **M4** (head 8 mm across, 3.1 mm tall). No nut needed.
- 1 × M3 grub (set) screw, 4–6 mm long. It cuts its own thread in the 2.5 mm hole.

## Assembly

1. **Screw first, off the motor**, so the heat can't reach the motor or soften the D-bore.
2. Hold the screw by the shank with pliers. Heat the head with a soldering iron (about 220 °C for PLA) or a lighter for a few seconds.
3. Stand the coupler on the table, top up. Press the hot head straight down into the top hole until it is just below the top face. Keep the screw upright, ideally with a square or a drill press, and hold it still for about 10 s while it cools.
4. Push the coupler onto the motor shaft with the grub-screw hole facing the shaft's flat. Tighten the M3 grub screw.

## If your screw is a different size

Measure the head's diameter and height and the thread size, and change them at the top of `scripts/build.py`:

- `SCREW_D`: thread size (4 for M4, 3 for M3).
- `HEAD_D`, `HEAD_K`: head diameter and height. M3 pan head is about 5.6 × 2.4.
- `HEAT_UNDER`: how much smaller the hole is than the head (0.6 mm). Use more if the screw spins loose, less if it's hard to press in.
- `D_CL`: how tight the D-bore is on the motor shaft.

Then regenerate:

```
SEG=48 venv/bin/python scripts/check.py      # fits on the shaft, melt volume, clears the holder
SEG=96 venv/bin/python scripts/export.py .   # parts/, assembly.stl, previews/
```
