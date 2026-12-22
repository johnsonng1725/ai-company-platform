# MG996R single-servo test (ESP32)

`servo_test_mg996r.ino` moves one MG996R on **GPIO 18** (the arm servo A pin in the main sketch). You control it by typing commands in the Serial Monitor. Use it to check a servo works, find its real end stops, and set it to the angle the pinion should be fitted at.

## Wiring

| Servo wire | Goes to |
|---|---|
| Orange / yellow (signal) | ESP32 GPIO 18 |
| Red (+) | **+6 V servo supply** (6 V UBEC rated 5 A or more, or 4 × NiMH AA) |
| Brown (−) | Servo supply −, **and** ESP32 GND |

Never power the MG996R from the ESP32's 5V or 3V3 pins.

## Commands (Serial Monitor at 115200 baud, line ending "Newline")

| Type | Does |
|---|---|
| `90` | Go to 90°, or any angle from 0 to 180, moving at the set speed |
| `s` | Sweep slowly between 20° and 160° until you send another command |
| `c` | Centre (90°) |
| `v 30` | Set speed to 30 °/s (1–300) |
| `u 1500` | Send a raw pulse in µs (500–2500), with no ramp |
| `o` | Off: stop the pulses, so the servo goes limp |
| `?` | Print the current state |

## Tests to run

1. **Does it move:** `s`. It should sweep smoothly with no buzzing.
2. **Real end stops:** send `u 600`, `u 550` and so on until the servo stops moving or starts buzzing, then back off a little. Do the same at the top end (`u 2400`, `u 2450`). If the usable range is narrower than 500–2500, put the values into `ARM_MIN_US` / `ARM_MAX_US` in the main sketch.
3. **Holding:** with the pinion fitted and the arm on, send the angle and push gently on the arm. A warm, humming servo is normal. Hot or buzzing loudly means it's overloaded: add the counterbalance band.
4. **Pinion fitting angle:** send `20`, which is `ARM_START` in the main sketch. Then fit the pinion with the arm resting at its lowest point.

At power-on the servo jumps to 90°, because a hobby servo can't report where it is. Run the first tests with the pinion off.
