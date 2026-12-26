# Writes wiring_3s.svg: the same sketch powered by the self-built 3S Li-ion pack.
# Run: python3 wiring_diagram_3s.py wiring_3s.svg
out = []; late = []
W, H = 1200, 1120
def r(x, y, w, h, fill, title, sub=None, tc="#111"):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="#333" stroke-width="1.5"/>')
    out.append(f'<text x="{x+w/2}" y="{y+(h/2 if not sub else h/2-6)+5}" text-anchor="middle" font-weight="700" font-size="14" fill="{tc}">{title}</text>')
    if sub: out.append(f'<text x="{x+w/2}" y="{y+h/2+14}" text-anchor="middle" font-size="11.5" fill="{tc}">{sub}</text>')
def w(pts, col, width=3, dash=None):
    d = " ".join(f"{x},{y}" for x, y in pts)
    out.append(f'<polyline points="{d}" fill="none" stroke="{col}" stroke-width="{width}" stroke-linejoin="round"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
def dot(x, y, col="#111"): out.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{col}"/>')
def t(x, y, s, size=12, anchor="start", col="#111", bold=False, halo=False):
    (late if halo else out).append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{col}"' + (' font-weight="700"' if bold else '')
               + (' stroke="#fff" stroke-width="5" paint-order="stroke"' if halo else '') + f'>{s}</text>')
def pin(x, y, label, side):
    out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#fff" stroke="#333" stroke-width="1.5"/>')
    if side == "L": t(x + 9, y + 4, label, 12)
    elif side == "R": t(x - 9, y + 4, label, 12, "end")
    elif side == "T": t(x, y + 18, label, 11, "middle")
    else: t(x, y - 9, label, 11, "middle")

RED, BLK, ORG, BLU, GRN, PUR, YEL = "#d62728", "#222", "#ff7f0e", "#1f77b4", "#2ca02c", "#9467bd", "#c9a400"
t(W/2, 26, "MediGuard robot: wiring for the ESP32 sketch, powered by the self-built 3S Li-ion pack", 17, "middle", bold=True)

# motors
r(380, 50, 160, 66, "#e8e8e8", "LEFT track motor", "XR25-370, 12 V")
r(580, 50, 160, 66, "#e8e8e8", "RIGHT track motor", "XR25-370, 12 V")
t(560, 140, "Use only each motor's M+ / M− wires. Encoder wires (GND, VCC, A, B): leave unconnected for now.", 11, "middle", "#555", halo=True)

# L298N
r(380, 200, 320, 190, "#c9302c", "", tc="#fff")
t(540, 235, "L298N", 18, "middle", "#fff", True)
t(540, 258, "ENA + ENB jumpers: ON", 12, "middle", "#fff")
t(540, 278, "5V-EN (regulator) jumper: REMOVE", 12, "middle", "#fff", True)
t(560, 316, "(logic 5 V from the LM2596)", 11, "middle", "#fff")
for x, l in ((410, "OUT1"), (470, "OUT2"), (610, "OUT3"), (670, "OUT4")): pin(x, 200, l, "T")
for y, l in ((240, "12V / VS"), (290, "GND"), (340, "+5V")): pin(380, y, l, "L")
for y, l in ((240, "IN1"), (270, "IN2"), (300, "IN3"), (330, "IN4")): pin(700, y, l, "R")
w([(410, 200), (410, 116)], BLU); w([(470, 200), (470, 116)], BLU)
w([(610, 200), (610, 116)], PUR); w([(670, 200), (670, 116)], PUR)
t(400, 170, "M+", 11, "end"); t(480, 170, "M−", 11); t(600, 170, "M+", 11, "end"); t(680, 170, "M−", 11)

# 3S pack, BMS, fuse
r(20, 190, 190, 80, "#f5e6b8", "3S Li-ion pack", "3 × INR18650-35V, 9–12.6 V")
r(20, 300, 190, 60, "#fde9d9", "HX-3S-25A BMS", "B−, B1, B2, B+ / P−")
r(20, 390, 190, 50, "#eeeeee", "10 A fuse", "+ lever connectors")
w([(115, 270), (115, 300)], "#555", 4); w([(115, 360), (115, 390)], "#555", 4)
pin(210, 405, "+", "R"); pin(210, 425, "−", "R")
w([(210, 405), (290, 405), (290, 240), (380, 240)], RED)
t(296, 232, "pack + (9–12.6 V)", 11, col=RED, halo=True)
w([(210, 425), (320, 425), (320, 290), (380, 290)], BLK)
w([(320, 425), (320, 1000)], BLK); dot(320, 425)
w([(290, 405), (290, 600)], RED); dot(290, 405)
t(20, 470, "Charge: 12.6 V 1 A CC/CV charger", 12, bold=True)
t(20, 486, "through the 5.5 × 2.1 mm jack", 12)
t(20, 502, "(+ to pack +, − to BMS P−).", 12)
t(20, 520, "Stop using the pack at ~10 V.", 12)

# buck converters
r(20, 560, 200, 66, "#dff0d8", "LM2596 → 5.0 V", "ESP32, ESP32-CAM, L298N logic")
r(20, 650, 200, 66, "#dff0d8", "XL4016 → 6.0 V", "servo rail, + 1000 µF cap")
w([(290, 600), (220, 600)], RED, 2.5); w([(290, 600), (290, 683), (220, 683)], RED, 2.5); dot(290, 600)
t(20, 832, "Set both outputs with a", 12, bold=True)
t(20, 848, "multimeter BEFORE", 12, bold=True)
t(20, 864, "connecting any load.", 12, bold=True)
# ESP32
r(850, 200, 260, 430, "#2b2b2b", "", tc="#fff")
t(1010, 400, "ESP32", 18, "middle", "#fff", True)
t(1010, 422, "Maker ESP32", 13, "middle", "#fff")
pins = [(240, "GPIO 25"), (270, "GPIO 26"), (300, "GPIO 32"), (330, "GPIO 33"), (360, "5V / VIN"),
        (420, "GPIO 18"), (450, "GPIO 19"), (480, "GPIO 21"), (510, "GPIO 22"), (540, "GPIO 23")]
for y, l in pins:
    out.append(f'<circle cx="850" cy="{y}" r="4" fill="#fff" stroke="#333" stroke-width="1.5"/>')
    t(860, y + 4, l, 12, col="#fff")
out.append('<circle cx="980" cy="630" r="4" fill="#fff" stroke="#333" stroke-width="1.5"/>'); t(980, 618, "GND", 12, "middle", "#fff")
out.append('<circle cx="980" cy="200" r="4" fill="#fff" stroke="#333" stroke-width="1.5"/>'); t(980, 218, "USB", 12, "middle", "#fff")
for y, c in ((240, GRN), (270, GRN), (300, GRN), (330, GRN)): w([(700, y), (850, y)], c, 2.5)
w([(850, 360), (770, 360), (770, 402), (355, 402), (355, 340), (380, 340)], ORG, 2.5)
t(560, 416, "5 V logic for the L298N", 11, "middle", ORG, halo=True)
w([(120, 560), (120, 545), (770, 545), (770, 402)], ORG, 2.5); dot(770, 402, ORG)
t(560, 538, "+5.0 V from the LM2596 to ESP32 5V/VIN and the L298N +5V", 11, "middle", ORG, halo=True)
# servos
servos = [("MG996R", "arm A (left)"), ("MG996R", "arm B (right)"), ("MG90S", "pitch A"), ("MG90S", "pitch B"), ("MG90S", "gripper")]
pins_y = [420, 450, 480, 510, 540]
for i, ((n, sub), py) in enumerate(zip(servos, pins_y)):
    x = 380 + i * 96
    r(x, 680, 90, 60, "#f0f0f0", n, sub)
    sx = x + 45
    w([(850, py), (sx, py), (sx, 680)], YEL, 2.5)
    out.append(f'<circle cx="{sx}" cy="680" r="3" fill="{YEL}"/>')
    w([(x + 25, 740), (x + 25, 800)], RED, 2.5); dot(x + 25, 800, RED)
    w([(x + 65, 740), (x + 65, 1000)], BLK, 2.5); dot(x + 65, 1000)
t(380, 662, "signal (orange/yellow wire) from the ESP32 →", 11, col="#8a7000", halo=True)
w([(120, 716), (120, 800), (790, 800)], RED, 3)
t(285, 794, "+6.0 V servo rail (red wires)", 11, col=RED, halo=True)
w([(210, 716), (210, 735), (270, 735), (270, 1000)], BLK)
# ground bus
w([(270, 1000), (1000, 1000)], BLK, 4)
w([(980, 630), (980, 1000)], BLK); dot(980, 1000); dot(320, 1000); dot(270, 1000)
t(640, 1022, "COMMON GROUND: BMS P−, L298N GND, both buck converters −, every servo brown wire, ESP32 GND", 12.5, "middle", bold=True)

# notes
notes = ["Notes",
         "• One pack powers everything: the L298N straight from the pack, the servos from the XL4016 (6.0 V), the logic from the LM2596 (5.0 V).",
         "• 12.6 V full − the L298N's ~2 V drop ≈ 10.5 V at the motors, falling to ~8 V near empty: fine for 12 V motors.",
         "• Keep the L298N 5V-EN jumper removed; its +5V terminal is fed from the LM2596 like the ESP32.",
         "• The BMS balances the cells, so a plain 2-wire 12.6 V CC/CV charger is enough."]
for i, s in enumerate(notes): t(30, 1052 + i * 0 if False else 1050 + i * 16 - 60 + 60, s, 12, bold=(i == 0)) if False else None
y0 = 1046
for i, s in enumerate(notes): t(30, y0 + i * 0, "", 1)
svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H+60}" viewBox="0 0 {W} {H+60}" font-family="Arial, Helvetica, sans-serif"><rect width="100%" height="100%" fill="#fff"/>' + "".join(out) + "".join(late)
svg += "".join(f'<text x="30" y="{1060 + i*18}" font-size="12.5"' + (' font-weight="700"' if i == 0 else '') + f'>{s}</text>' for i, s in enumerate(notes)) + "</svg>"
open(__import__("sys").argv[1], "w").write(svg)
