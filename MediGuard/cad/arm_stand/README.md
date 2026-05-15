# Arm lift stand: 628ZZ bearing + N20 motor holder

Two printed parts, built from your whiteboard sketch and then topology-optimised to use as little filament as possible:

- **Stand** (black): a 628ZZ bearing pressed in sideways, held by an A-frame truss (the trapezoid in the sketch) that the optimiser found. Two bolt-down feet with 2 × M3 each.
- **Holder** (red): grabs an N20 gear motor and turns in the bearing on a printed 8 mm shaft. The motor stands upright above the bearing with its shaft pointing up, as drawn. Below the motor, only a neck and a small hub round the shaft are left.

![](previews/6_topology_density.png)

## Topology optimisation

`scripts/topo_run.py` optimises each part's front profile, which is then extruded along the bearing axis. Extruding the front profile means each layer of the print has the same shape, so the result prints with no supports or overhangs.

- **Method:** 2D SIMP, minimum compliance (maximum stiffness) for a given amount of material. It uses a 0.5 mm grid, a density filter and Heaviside projection, so the result is crisp solid/void. The thinnest truss members come out 2.0 mm wide (5 nozzle lines).
- **Stand loads:** 20 N from the bearing in six directions (down, up, both sides, and both diagonals down). The two feet are bolted. The bearing pocket and a 2 mm ring round it are kept as they are.
- **Holder loads:** 20 N at the top of the motor block, in four directions (both sides, up and down), against the shaft held by the bearing. The motor pocket walls and the shaft hub are kept as they are.
- **Clean-up:** pin-holes under 8 mm² are filled, because they would only add perimeters.

| | Before | Topology-optimised |
|---|---|---|
| Stand | 8.9 g · 25 min | **4.5 g** · 25 min |
| Holder | 6.8 g · 21 min | **4.7 g** · 19 min (motor pocket lengthened since) |
| **Total** (your OrcaSlicer profile: 0.20 mm, 3 walls, 15 %) | 15.8 g · 46 min | **9.2 g (−42 %)** · 44 min |

Print time barely changes. Thin truss members are mostly perimeters, which print slowly.

**Strength at 20 N** (about 2 kg on the arm), from a 2D check of the final shape: peak stress is 2.3 MPa in the stand and 1.3 MPa in the holder. Printed PLA fails at around 40 MPa or more, so there's a big margin. The members are as thin as they are because of the minimum member size (filter radius 1.6 mm), not the load.

Other changes in this version:

- The holder's side walls are 1.25 mm (3 perimeters) instead of 2.2 mm.
- The holder is 14.7 mm deep instead of 16 mm.
- The stand's back flange and ribs are replaced by two feet, 10 × 18 mm each.

To re-run it with a different load, set `TOPO_F` (newtons) and run `topo_run.py`, then `export.py`.

![](previews/1_iso_front_back.png)
![](previews/2_front_and_side.png)

## Key numbers

- **Bearing axis height:** 15 mm above the table. That's as low as it goes: half the 24 mm bearing plus a 3 mm wall under it.
- **Stand:** 56 × 18 × 29 mm (W × D × H). The truss is 9 mm deep, the same depth as the bearing plus its lip, and the feet reach 18 mm back. The bearing pocket is open at the back and has a 1 mm lip at the front.
  - The lip touches the bearing's outer ring only.
  - The pocket is 24.2 mm across, which prints to a press fit on most printers.
- **Holder:** 15 × 24 × 44 mm.
  - It sits 1 mm in front of the stand.
  - An 11 mm shoulder bears on the bearing's inner ring only, so the outer ring and shields are free.
  - The shaft is 7.9 mm and ends 0.4 mm short of the bearing's back face, so the washer clamps the inner ring.
- **Motor:** the N20 (12 × 10 mm) slides into a pocket that's open at the front.
  - The pocket is 12.5 × 10.5 mm and 27.5 mm long, so it takes N20s from 24 to 27.5 mm long, not counting the shaft and terminals.
  - The gearbox face screws against the cap, and any spare length is left at the bottom, by the wires.
  - (The first version's pocket was exactly 24 mm long with only 0.3 mm of side clearance. A longer two-stage gearbox couldn't drop in.)
  - Its gearbox face goes against a 1.6 mm cap and is held by the gearbox's own 2 × M1.6 screws (9 mm apart).
  - A zip tie through the slot behind the motor holds it in the pocket.
  - There's a gap under the motor for the terminals and wires.
- **Swing:** the holder with the motor can turn ±95° from upright before it touches the table. Nothing else limits it.

## Parts (`parts/`, already in print orientation, no supports)

| File | Print |
|---|---|
| `01_stand_628ZZ.stl` | Front face on the bed. The truss profile is the layer shape and the bearing pocket prints as a true circle. The feet stand up as 4 mm walls. |
| `02_holder_N20.stl` | Front face on the bed (the open motor pocket facing down), shaft pointing up, so the shaft prints round. |

## Hardware

- 1 × 628ZZ bearing (8 × 24 × 8 mm)
- 1 × N20 gear motor
- 1 × M3 × 12 self-tapping screw + 1 × M3 large washer (DIN 9021, 9 mm across). The washer must be bigger than the 8 mm bore and smaller than the 12 mm inner ring.
- 2 × M1.6 × 3 screws (usually supplied with the N20)
- 1 small zip tie, 3 mm wide or less
- 4 × M3 screws to mount the stand (2 per foot)

## Assembly

1. **Bearing.** Press the 628ZZ into the stand from the back until it sits on the front lip. Use a vice or a flat block, pressing on the outer ring only. If it's loose, add a drop of CA glue. If it's too tight, sand the pocket lightly.
2. **Test the shaft.** Push the holder's shaft into the bearing from the front. It should slide in with light thumb pressure. If it doesn't, sand the shaft (it's printed at 7.9 mm for an 8 mm bore).
3. **Clamp.** From the back, drive the M3 × 12 screw through the washer into the hole in the end of the shaft until the inner ring is clamped. The holder should then turn freely with no wobble.
4. **Motor.** Slide the N20 into the front of the holder, gearbox up, until the gearbox face meets the cap. Screw 2 × M1.6 down through the cap into the gearbox. Run the zip tie through the slot and round the front of the motor. The wires come out under the motor.
5. **Mount** the stand with 4 × M3, 2 through each foot.

## Regenerating

```
python3 -m venv venv && venv/bin/pip install numpy scipy trimesh "manifold3d==3.5.5" matplotlib
venv/bin/python scripts/topo_run.py          # topology optimisation (about 4 min) -> scripts/topo_*.npz
SEG=48 venv/bin/python scripts/check.py      # bearing fit, shoulder/lip on the right rings, swing range
SEG=96 venv/bin/python scripts/export.py .   # parts/, assembly.stl, previews/
```

Every dimension is a parameter at the top of `scripts/build.py`. The ones you're most likely to change:

- `FIT_BRG`: the bearing press fit.
- `SHAFT_D`: the shaft fit.
- `MOT_Z0`: how high the motor sits above the bearing.
- `N20_POCKET_L`: pocket length (longest motor it takes, without the shaft).
- `MOT_CL`: pocket clearance over the motor's 12 × 10 mm section.
