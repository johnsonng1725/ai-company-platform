# Robot manual control (NodeMCU V3, keyboard over Wi-Fi)

`robot_manual_control.ino`: the NodeMCU starts a Wi-Fi network called **RobotControl** (password `robot1234`). Join it from a laptop or phone and open **http://192.168.4.1**. Hold a key to move; let go to stop.

| Key | Action |
|---|---|
| W / S | Tracks forward / backward |
| A / D | Turn left / right (spin on the spot, or arc when W or S is also held) |
| R / F | Arm up / down (both N20 lead-screw motors together) |
| T / G | Gripper pitch up / down (2 × MG90S) |
| Q / E | Gripper open / close (1 × MG90S) |
| Space | Stop everything |

The page also has touch buttons for a phone, a track-speed slider, and a box where you can paste the ESP32-CAM stream URL to watch while you drive. If the page stops sending (Wi-Fi drops or the tab closes), every motor stops within 0.5 s. The servos stay where they are.

## Robot hardware (as corrected)

- **Chassis:** 2 track motors on a dual motor driver, powered from 9 V.
- **Arm lift:** 2 × 6 V GA12-N20 geared motors. Each turns an M4 bolt that lifts a nut fixed to the arms.
- **Gripper:** 2 × MG90S for pitch, mounted mirrored; 1 × MG90S that opens and closes the parallel gripper.
- **Electronics:** LOLIN NodeMCU V3 (ESP8266), 6 V supply, 9 V supply, ESP32-CAM.

## Wiring

| NodeMCU pin | Goes to |
|---|---|
| D1, D2 | Track driver IN1, IN2 (left track) |
| D5, D6 | Track driver IN3, IN4 (right track) |
| D7, D8 | Arm driver IN1, IN2. Both N20 motors are wired **in parallel** on this one output. |
| D3 | Pitch servo A signal (left) |
| D4 | Pitch servo B signal (right, mirrored) |
| D0 | Gripper servo signal |
| GND | **Every** ground: both drivers, the 6 V and 9 V supplies, all servos, the ESP32-CAM |

**Power**
- **9 V:** feeds the track driver's motor supply.
- **NodeMCU:** either through its **micro-USB from a power bank** (recommended: motor current spikes can't reset it), or from the 9 V supply through its **VIN** pin. Use one or the other, never both.
  - With a power bank, connect the NodeMCU's **GND** to the negative of the 6 V **and** 9 V supplies. Without that shared ground the drivers and servos can't read the control signals.
  - Many power banks switch off when the load is small (the NodeMCU draws about 80 mA). If yours shuts off after a few seconds, use one with an always-on or low-current mode.
- **6 V:** feeds the arm driver's motor supply and the red wires of all 3 servos. Never take servo power from the NodeMCU's 3V3 pin.
- **ESP32-CAM:** needs 5 V. An L298N on 9 V has a 5 V output terminal you can use (keep its 5 V jumper on).

**Motor drivers:** the sketch drives each motor with two inputs (IN1/IN2).
- **L298N:** leave the ENA/ENB jumpers on. It loses about 2 V, so on the 6 V arm supply the N20s get only about 4 V and run slowly. For the arm, an MX1508, DRV8833 or TB6612-style board is better.
- **TB6612:** its PWMA/PWMB and STBY pins must be tied high.

## Upload

1. In Arduino IDE, go to **File → Preferences → Additional boards manager URLs** and add `http://arduino.esp8266.com/stable/package_esp8266com_index.json`.
2. In **Boards Manager**, install **esp8266**.
3. Select the board **NodeMCU 1.0 (ESP-12E Module)** and the board's USB port, then upload. No extra libraries are needed.
4. If the upload fails, unplug the servo on D3 (GPIO0) and try again: D3 and D4 must be high when the board boots.

## First run: set these at the top of the sketch

1. **Track and arm direction:** check that W drives forward and R raises the arm. If a motor runs the wrong way, set `INVERT_LEFT`, `INVERT_RIGHT` or `INVERT_ARM` to `true`.
2. **Pitch:** fit the servo horns with the gripper level at 90°. Then tune `PITCH_MIN` / `PITCH_MAX`.
   - If the two pitch servos fight each other (buzzing, hot), adjust `PITCH_B_TRIM` a few degrees at a time.
   - If T pitches the gripper down, set `PITCH_INVERT` to `true`.
3. **Gripper:** set `GRIP_OPEN` and `GRIP_CLOSED`. Set closed so the jaws just grip the ball; don't let the servo stall against it.
4. **Arm (no end stops):** the arm doesn't know where the ends of the screws are. Let go of R/F before the nut reaches either end, or the N20s will stall.
5. **ESP32-CAM:** load the **CameraWebServer** example (from the ESP32 board package) with its Wi-Fi name and password set to `RobotControl` / `robot1234`, so it joins the robot's network.
   - Its Serial Monitor prints its IP address, usually 192.168.4.2.
   - Paste `http://<that IP>:81/stream` into the camera box on the control page.
