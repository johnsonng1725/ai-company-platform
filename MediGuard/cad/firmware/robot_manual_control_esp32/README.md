# Robot manual control: ESP32 version

`robot_manual_control_esp32.ino` started as a copy of the NodeMCU sketch in `../robot_manual_control/`. It has the same web page, Wi-Fi network (**RobotControl** / `robot1234`, page at **http://192.168.4.1**), fail-safe and track, pitch and gripper controls.

**Since 2026-12-20 the arm is driven by 2 × MG996R servos through the 2:1 gears** (`cad/arm_servo_gears`), not the N20 lead screws. The NodeMCU sketch still drives the N20s and is unchanged.

## Wi-Fi: two ways

- **Robot's own network (default):** leave `HOME_SSID` and `HOME_PASS` empty (`""`). Join **RobotControl** / `robot1234` and open **http://192.168.4.1**.
- **Your house Wi-Fi:** type your 2.4 GHz Wi-Fi name and password into `HOME_SSID` / `HOME_PASS`, using straight `"` quotes (not curly `”`).
  - After uploading, Serial Monitor (115200) prints the address to open, e.g. `http://192.168.1.57`. `http://robot.local` usually works too.
  - If the robot can't join within 15 s, it falls back to RobotControl.
- Never put your house Wi-Fi name in `AP_SSID`: that makes the robot create a second network with the same name.

## Arm: two MG996R servos, a mirrored pair

- **R / F** raise / lower the arm. Both servos move together: servo B is set to the mirror of servo A (180 − angle) plus a trim.
- **The arm moves half the servo angle** because of the 2:1 gears. All the arm settings are **servo** angles: `ARM_MIN` 20 to `ARM_MAX` 160 is 70° of arm.
- **Smooth movement:** speed ramps up and down (`ARM_ACCEL`) and slows before each limit, so the 50 cm arm never starts or stops with a jerk. A full sweep takes about 5 s (`ARM_RATE` 30 servo °/s = 15 °/s of arm).
- **Holding:** with no key held, the servos hold their angle. The arm drops if servo power is lost: the MG996R doesn't hold when unpowered.
- **I / K trim servo B** up / down live, at 4 °/s. The page shows the value (`trim +2.5`). Copy it into `ARM_B_TRIM` and re-upload so it's kept.
- If R lowers the arm, set `ARM_INVERT = true`.
- Pulse range is 500–2500 µs (`ARM_MIN_US`, `ARM_MAX_US`), the usual MG996R range. The MG90S keep 500–2400.

### Setting up the arm servos (do this before fitting the pinions)

At power-on the arm servos get **no pulses** (0 % PWM duty): they stay limp and draw almost no current, so the two MG996R can't drag the supply down and reset the ESP32. They switch on the first time you press **R** or **F**, and then go straight to `ARM_START`, because a hobby servo can't report where it is. Keep the arm resting at its lowest point so that first move is small. To hold the arm from power-on instead, set `ARM_HOLD_AT_START = true`.

Fit the gears with the servos already at `ARM_START`:

1. Upload the sketch and power the servos with the pinions **off**. Press **F** once: both servos go to `ARM_START` (20°): servo A to 20°, servo B to 160°.
2. Rest the arm at its lowest position.
3. Push each pinion onto its servo spline so it meshes with the arm gear, then screw it down.
4. Hold R briefly and watch both sides. If one side lags or the arm twists, adjust the trim with I / K until both sides move together and neither servo buzzes when still. Copy the trim value into `ARM_B_TRIM`.
5. Raise the arm slowly to the top. If it hits anything before the slider stops, lower `ARM_MAX`.

**Watch for:** a servo that buzzes or gets hot when the arm is still means the two sides are fighting (fix the trim) or the arm is too heavy (add the counterbalance rubber band).

What changes on the ESP32:
- It uses the ESP32's own PWM, so no Servo library is needed.
- It uses different pins.
- None of these pins affect booting, so you don't need to unplug anything to upload.

## Wiring

![](wiring.png)

The diagram shows the **track test setup**: a 6 × AA pack and a 4 × AA pack **in series** (≈15 V) feeding one L298N.
- **At the motors:** 15 V minus the L298N's ~2 V drop is about 13 V, about 12 V once the alkalines sag. That's right for the 12 V motors.
- **5V-EN jumper removed:** fresh cells give about 16 V, so the L298N's regulator jumper must come off. Its logic then takes 5 V from the ESP32's 5V/VIN pin.
- **Speed slider:** up to about 90 % is fine.
- **The 4 × AA pack is part of the track supply here.** It must not also power the servos.

**Servo power (easiest option):** one 4 × NiMH AA pack (4.8 V) for all five servos, with no regulator. NiMH cells hold their voltage under the MG996Rs' current; alkalines don't. Later, a 6 V 5 A UBEC gives about 15 % more torque.

`wiring.svg` is the editable version. Regenerate it with `python3 wiring_diagram.py wiring.svg`.

### Final power: self-built 3S Li-ion pack

![](wiring_3s.png)

Pack (3 × INR18650-35V + HX-3S-25A BMS) → 10 A fuse → lever connectors (no plug-in connector) → L298N direct, XL4016 at 6.0 V for the servos, LM2596 at 5.0 V for the ESP32 and the L298N logic. Charge with a 12.6 V 1 A CC/CV charger. Regenerate with `python3 wiring_diagram_3s.py wiring_3s.svg`.

Power wiring only (pack, BMS, fuse, lever connectors, the XL4016 6.0 V servo rail and the LM2596 5.0 V logic rail, with each actuator's supply):

![](power_3s.png)

Regenerate with `python3 power_diagram_3s.py power_3s.svg`, then render the SVG to PNG.

Servo pins (signal GPIO, 6.0 V rail, common ground):

![](servo_pins.png)

Regenerate with `python3 servo_pins_diagram.py servo_pins.svg`, then render the SVG to PNG.

Pin numbers are the **GPIO numbers** printed on ESP32 DevKit boards (e.g. "D25" or "25").

| ESP32 pin | Goes to |
|---|---|
| 25, 26 | Track driver IN1, IN2 (left track) |
| 32, 33 | Track driver IN3, IN4 (right track) |
| 18 | Arm servo A signal (left MG996R) |
| 19 | Arm servo B signal (right MG996R, mirrored) |
| 21 | Pitch servo A signal (left) |
| 22 | Pitch servo B signal (right, mirrored) |
| 23 | Gripper servo signal |
| GND | **Every** ground: the track driver, the battery, the 6 V supply, all servos |

Pins 27 and 13 and the second motor driver are no longer used.

## Power

- **Battery:** the track motors are **12 V XR25-370**, so use a **3S lithium pack** (11.1 V nominal, 12.6 V full) that can give **10 A or more**. Either 3 × genuine high-drain 18650 cells (e.g. Samsung 25R/30Q, Molicel P26A, LG HG2) in a 3S holder with a 3S protection board, or a 3S LiPo of 1500–2200 mAh, 20C or more. Charge it with a proper 3S balance charger.
- **Tracks:** the track driver runs straight from the battery. A PP3 9 V battery can only give a few hundred mA, which is why the tracks stall when driven from the sketch.
- **Track driver voltage:** at 12.6 V, use an **L298N** (up to 46 V) or a BTS7960/other driver rated above 13 V. The **DRV8833 (10.8 V max) and MX1508 (about 10 V max) are not rated for 3S**. The L298N loses about 2 V, so the motors see about 9–10.5 V: a bit slower than rated, which is fine.
- **Encoders:** the sketch doesn't use them yet. If you connect them, power the encoders from **3.3 V**, not 5 V, because ESP32 inputs are 3.3 V only.
- **Servos:** all five (2 × MG996R, 3 × MG90S) run from a **6 V regulator rated 5 A or more**, fed from the same battery. An RC "UBEC" (6 V, 5 A or more) is the simplest choice. Two MG996Rs can draw about 5 A together when they stall.
- **ESP32:** from a separate 5 V regulator (or a power bank on its USB port), so servo current spikes don't reset it.
- **Join every ground.**

## Upload

1. Choose **Tools → Board → esp32 → ESP32 Dev Module**, then pick the board's port.
2. Click **Upload**.
3. If the upload stalls at "Connecting…", hold the board's **BOOT** button until it starts writing.

The N20 version was compiled with esp32 board package 3.3.12 (71% of flash). The servo version has only been checked with a host compiler against stub headers, not the real ESP32 toolchain: compile it once in the Arduino IDE before relying on it.
