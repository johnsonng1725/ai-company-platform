# MediGuard scaled robot: handoff for a new chat (2026-12-22)

Paste or attach this file at the start of a new chat. Repo `johnsonng1725/ai-company-platform`, branch `main-pdlsw0`. Everything below is committed and pushed.

## 1. The robot as built

- **Chassis:** tracked tank chassis with 2 × **XR25-370 12 V DC motors with encoders** (encoders not used yet) on **one L298N**.
- **Arm:** 50 cm parallelogram arm.
  - Load: about 133 g at the tip (gripper + ping-pong ball) and about 140 g of links and crossbars, so about **10.2 kg·cm** at the base pivot when the arm is level.
  - Base pivot: about 75 mm above the deck. The 22 × 3 mm lower arm strip turns round a fixed black Ø25 bearing-cap hat.
- **Arm lift:** the old drive (2 × GA12-N20 turning M4 lead screws) was too weak. It's being **replaced by 2 × MG996R**, one per side, each driving the arm through a printed **2:1 gear pair**.
- **Gripper:** 2 × MG90S for pitch (a mirrored pair) and 1 × MG90S for the jaw.
- **Electronics:** ESP32 DevKit (the ESP8266 NodeMCU version is kept, unchanged) and an ESP32-CAM (not set up yet).
- **Track motor test power:** a 6 AA pack and a 4 AA pack **in series (≈15 V)** into the L298N.

## 2. CAD (all in `MediGuard/cad/`, Python + manifold3d, each folder has its own README)

| Folder | What | Status |
|---|---|---|
| `arm_servo_gears/` | **2:1 gear set + servo bracket**: 40 T arm gear (bolted to the arm strip with 2 × M3, bore goes round the Ø25 hat), 20 T pinion with an MG996R horn pocket, and a deck-mounted bracket holding the MG996R **50 mm below the pivot** | Printed by the user. Bracket v3 (see below) not yet test-fitted. |
| `bearing_caps/` | 628ZZ pin + hat caps; `03_cap_A_hat_MG996R_horn` (8.5 mm, horn slot) | Done (superseded by the gears for driving the arm) |
| `pin_cap_35/` | Ø35 pin cap, pin made 11 mm overall | Done |
| `l_hinge/`, `arm_stand/` | Older parts (N20 stand and holder) | Reference only |

**Gear set facts:**
- Module 5/3, 20° pressure angle, 0.25 mm backlash, 8 mm face width, 50 mm centre distance.
- Arm travel is half the servo's: 180° servo gives 90° arm.
- Clear of the arm from −55° to +90°.

**Servo bracket (latest):**
- Plate with a window for the servo. The 4 tab holes are slotted **±3 mm** to set the gear mesh.
- Foot with gussets. Only the 4 deck-screw ears touch the deck.
- **4.4 mm relief under the whole span** so the metal angle (15 × 1.8 mm, + 2.2 mm asked for) fits under it.
- The foot is 5 mm thick above the relief.
- One STL works for both sides.

**Still to check on the bracket:**
- Real MG996R sizes (I used datasheet values).
- Whether the angle's upright leg rubs the pinion.

Regenerate any part with `SEG=96 python3 scripts/export.py .` in its folder. Needs `pip install manifold3d trimesh matplotlib numpy`.

## 3. Firmware (`MediGuard/cad/firmware/`)

| Sketch | What |
|---|---|
| `robot_manual_control_esp32/` | **Main sketch.** Web page over Wi-Fi (AP "RobotControl" / robot1234, http://192.168.4.1). Keys: WASD tracks, **R/F arm (2 × MG996R mirrored)**, I/K live trim for servo B, T/G pitch, Q/E gripper, Space stop. Fail-safe 500 ms. |
| `servo_test_mg996r/` | One MG996R on GPIO 18, controlled from the Serial Monitor: angle, `s` sweep, `v` speed, `u` raw µs, `o` off, `?` state |
| `robot_manual_control/` | Old ESP8266 version, still drives the N20 motors, unchanged |

**Pins (ESP32):**
- Tracks: L298N IN1–IN4 on GPIO 25, 26, 32, 33.
- **Arm servos A/B: GPIO 18 / 19.**
- Pitch A/B: 21 / 22. Gripper: 23.

**Arm settings:**
- All in **servo** degrees: `ARM_START` = `ARM_MIN` = 20, `ARM_MAX` = 160 (= 70° of arm).
- Speed 30 °/s with easing (`ARM_ACCEL` 60).
- Pulse range 500–2500 µs.

**Setup rule:** at power-on the arm servos jump to `ARM_START`. So fit the pinions with the arm resting at its lowest point and the servos at 20°.

**Not yet verified:** both sketches were only compiled on this machine against stand-in headers, plus a logic simulation. **Compile them in the Arduino IDE (esp32 core 3.x, "ESP32 Dev Module") before trusting them.**

## 4. Wiring

See `firmware/robot_manual_control_esp32/wiring.png` (editable `wiring.svg`, generator `wiring_diagram.py`).

- **Track packs** (6 AA + 4 AA in series) → L298N 12V/GND.
  - **Remove the L298N's 5V-EN jumper** (input is over 12 V), and feed its +5V terminal from the ESP32's 5V/VIN pin.
  - Leave the ENA/ENB jumpers **on**.
- **Servos:** **4 × NiMH AA (4.8 V)**, no regulator. Never use 9 V on the servos (MG90S max 6 V, MG996R max 7.2 V). Alkaline AAs sag too much for the MG996Rs.
- **ESP32:** USB power bank.
- **All grounds joined.**

## 5. Planned power upgrade: one battery for everything

**Option A, easiest:** a 3S LiPo, 11.1 V 2000 mAh 25C (about RM35). Needs a 3S balance charger.

**Option B, DIY:** 3 × **EVE INR18650-35V** (3500 mAh, 10 A) + **HX-3S-FL25A-A** BMS (3S 25 A, with balancing).
- More run time (about 1–1.5 h vs about 40 min) and built-in protection.
- Needs spot-welded **pure nickel strip 0.15 × 8 mm**. Never solder onto the cells.
- BMS order: B− first, then B1 (3.7 V), B2 (7.4 V), B+ (11.1 V). **Load − goes to P−.**
- Charger: a **12.6 V 2 A Li-ion charger** (2-wire, CC/CV) into a DC-022B socket (+ to pack +, − to P−). No balance plug or LiPo charger needed: the BMS balances.

**Distribution, same for both options:**
- Pack → **10 A blade fuse** → (no connector: lever connectors such as Wago 221; open the + one to switch off) → split three ways:
  - **L298N** (tracks).
  - **XL4016 set to 6.0 V** → servo rail, with a 1000 µF 16 V capacitor.
  - **LM2596 set to 5.0 V** → ESP32 5V/VIN, ESP32-CAM and L298N +5V.
- **Set both buck converters with a multimeter before connecting anything.**
- Stop using the pack at about 10 V (3.3 V per cell).

**Available from qqtrading.com.my** (checked 2026-12-22):

| Part | Price |
|---|---|
| INR18650-35V | RM28 each |
| HX-3S-FL25A | RM20 |
| XL4016 8A | RM20 |
| LM2596 | RM6.50 |
| XT60 pair | RM2.50 |
| Blade fuse + inline holder | RM0.50 + RM0.80 |
| 1000 µF capacitor | RM0.50 |
| 18 AWG red/black wire | RM2.80/m |

**Not available there:** nickel strip and welding, a 12.6 V charger, Kapton tape, fish paper, large heat-shrink, a 15 A+ switch. qqtrading's own 3-cell protection board (8 A, no balancing) and any 10 A BMS are **too weak**.

## 6. Open items / next steps

1. Compile both sketches in the Arduino IDE. Run `servo_test_mg996r`: sweep, then find the real µs end stops.
2. Test-fit bracket v3. Check the metal angle (screw heads, upright leg vs the pinion).
3. Fit the pinions at 20° with the arm down. Tune `ARM_B_TRIM` with I/K. Set `ARM_MAX` on the robot.
4. Add the **counterbalance rubber band**: about 15 cm above the pivot to about 20 cm out on the arm, about 8 N. Two MG996Rs through 2:1 have margin, but the band takes most of the load.
5. Buy and build the 3S pack (or LiPo) plus the distribution parts, then update the wiring diagram to the one-battery layout.
6. Later: use the track encoders (power them from 3.3 V), set up the ESP32-CAM, and add an optional clamp plate for the arm gear.
