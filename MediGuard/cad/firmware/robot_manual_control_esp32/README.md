# Robot manual control: ESP32 version

`robot_manual_control_esp32.ino` does the same thing as the NodeMCU sketch in `../robot_manual_control/`, which is unchanged. It has the same keys, web page, Wi-Fi network (**RobotControl** / `robot1234`, page at **http://192.168.4.1**), fail-safe and tuning settings. See that folder's README for the controls, power notes and first-run tuning.

## Wi-Fi: two ways

- **Robot's own network (default):** leave `HOME_SSID` and `HOME_PASS` empty (`""`). Join **RobotControl** / `robot1234` and open **http://192.168.4.1**.
- **Your house Wi-Fi:** type your 2.4 GHz Wi-Fi name and password into `HOME_SSID` / `HOME_PASS`, using straight `"` quotes (not curly `”`).
  - After uploading, Serial Monitor (115200) prints the address to open, e.g. `http://192.168.1.57`. `http://robot.local` usually works too.
  - If the robot can't join within 15 s, it falls back to RobotControl.
- Never put your house Wi-Fi name in `AP_SSID`: that makes the robot create a second network with the same name.

## Arm: two N20 motors, one per driver channel

- **R / F** move both arm motors up / down together.
- **U / J** move only the left motor, and **I / K** only the right one. Use them to level the arm if one side gets ahead.
- If R raises one side but lowers the other, set that side's `INVERT_ARM_L` or `INVERT_ARM_R` to `true`.
- If the arm keeps tilting while going up, lower the faster side's `ARM_SPEED_L` or `ARM_SPEED_R` a little (e.g. 0.9).

What changes on the ESP32:
- It uses the ESP32's own PWM, so no Servo library is needed.
- It uses different pins.
- None of these pins affect booting, so you don't need to unplug anything to upload.

## Wiring

Pin numbers are the **GPIO numbers** printed on ESP32 DevKit boards (e.g. "D25" or "25").

| ESP32 pin | Goes to |
|---|---|
| 25, 26 | Track driver IN1, IN2 (left track) |
| 32, 33 | Track driver IN3, IN4 (right track) |
| 18, 19 | Arm driver IN1, IN2 → **left** N20 (driver OUT1/OUT2) |
| 27, 13 | Arm driver IN3, IN4 → **right** N20 (driver OUT3/OUT4) |
| 21 | Pitch servo A signal (left) |
| 22 | Pitch servo B signal (right, mirrored) |
| 23 | Gripper servo signal |
| GND | **Every** ground: both drivers, the 6 V and 9 V supplies, all servos |

**Power:** power the ESP32 from a power bank through its USB port, and join its GND to the 6 V and 9 V negatives. The servos stay on 6 V.

## Upload

1. Choose **Tools → Board → esp32 → ESP32 Dev Module**, then pick the board's port.
2. Click **Upload**.
3. If the upload stalls at "Connecting…", hold the board's **BOOT** button until it starts writing.

The sketch was compiled with esp32 board package 3.3.12: 71% of flash.
