# Writes wiring.svg for this sketch. Run: python3 wiring_diagram.py wiring.svg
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
t(W/2, 26, "MediGuard robot: wiring for the ESP32 sketch (track test: 6 AA + 4 AA packs in series on one L298N)", 17, "middle", bold=True)

# motors
r(380, 50, 160, 66, "#e8e8e8", "LEFT track motor", "XR25-370, 12 V")
r(580, 50, 160, 66, "#e8e8e8", "RIGHT track motor", "XR25-370, 12 V")
t(560, 140, "Use only each motor's M+ / M− wires. Encoder wires (GND, VCC, A, B): leave unconnected for now.", 11, "middle", "#555", halo=True)

# L298N
r(380, 200, 320, 190, "#c9302c", "", tc="#fff")
t(540, 235, "L298N", 18, "middle", "#fff", True)
t(540, 258, "ENA + ENB jumpers: ON", 12, "middle", "#fff")
t(540, 278, "5V-EN (regulator) jumper: REMOVE", 12, "middle", "#fff", True)
t(540, 296, "(input is ~15–16 V, above 12 V)", 11, "middle", "#fff")
for x, l in ((410, "OUT1"), (470, "OUT2"), (610, "OUT3"), (670, "OUT4")): pin(x, 200, l, "T")
for y, l in ((240, "12V / VS"), (290, "GND"), (340, "+5V")): pin(380, y, l, "L")
for y, l in ((240, "IN1"), (270, "IN2"), (300, "IN3"), (330, "IN4")): pin(700, y, l, "R")
w([(410, 200), (410, 116)], BLU); w([(470, 200), (470, 116)], BLU)
w([(610, 200), (610, 116)], PUR); w([(670, 200), (670, 116)], PUR)
t(400, 170, "M+", 11, "end"); t(480, 170, "M−", 11); t(600, 170, "M+", 11, "end"); t(680, 170, "M−", 11)

# battery packs, in series
r(30, 200, 170, 75, "#f5e6b8", "Pack A: 6 × AA", "9 V (≈9.6 V fresh)")
r(30, 330, 170, 75, "#f5e6b8", "Pack B: 4 × AA", "6 V (≈6.4 V fresh)")
pin(200, 220, "+", "R"); pin(200, 255, "−", "R"); pin(200, 350, "+", "R"); pin(200, 385, "−", "R")
w([(200, 220), (290, 220), (290, 240), (380, 240)], RED)
t(250, 213, "≈15 V", 12, "middle", RED, True)
w([(200, 255), (240, 255), (240, 350), (200, 350)], ORG)
t(246, 306, "series", 11, col=ORG); t(246, 320, "link", 11, col=ORG)
w([(200, 385), (320, 385), (320, 290), (380, 290)], BLK)
w([(320, 385), (320, 1000)], BLK); dot(320, 385)
t(30, 430, "Packs in SERIES: A− to B+.", 12, bold=True)
t(30, 446, "Track speed slider up to ~90 %", 12)
t(30, 462, "(the motors are 12 V).", 12)

# ESP32
r(850, 200, 260, 430, "#2b2b2b", "", tc="#fff")
t(1010, 400, "ESP32", 18, "middle", "#fff", True)
t(1010, 422, "DevKit", 13, "middle", "#fff")
pins = [(240, "GPIO 25"), (270, "GPIO 26"), (300, "GPIO 32"), (330, "GPIO 33"), (360, "5V / VIN"),
        (420, "GPIO 18"), (450, "GPIO 19"), (480, "GPIO 21"), (510, "GPIO 22"), (540, "GPIO 23")]
for y, l in pins:
    out.append(f'<circle cx="850" cy="{y}" r="4" fill="#fff" stroke="#333" stroke-width="1.5"/>')
    t(860, y + 4, l, 12, col="#fff")
out.append('<circle cx="980" cy="630" r="4" fill="#fff" stroke="#333" stroke-width="1.5"/>'); t(980, 618, "GND", 12, "middle", "#fff")
out.append('<circle cx="980" cy="200" r="4" fill="#fff" stroke="#333" stroke-width="1.5"/>'); t(980, 218, "USB", 12, "middle", "#fff")
for y, c in ((240, GRN), (270, GRN), (300, GRN), (330, GRN)): w([(700, y), (850, y)], c, 2.5)
w([(850, 360), (770, 360), (770, 402), (355, 402), (355, 340), (380, 340)], ORG, 2.5)
t(560, 416, "5 V logic supply for the L298N (from the ESP32)", 11, "middle", ORG, halo=True)
r(895, 70, 170, 60, "#dfe9f5", "USB power bank", "powers the ESP32")
w([(980, 130), (980, 200)], "#555", 4)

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
r(30, 760, 200, 80, "#dff0d8", "Servo pack: 4 × NiMH AA", "4.8 V, rechargeable (NOT alkaline)")
pin(230, 780, "+", "R"); pin(230, 820, "−", "R")
w([(230, 780), (260, 780), (260, 800), (790, 800)], RED, 3)
t(285, 794, "+4.8 V servo rail (red wires)", 11, col=RED, halo=True)
w([(230, 820), (270, 820), (270, 1000)], BLK)

# ground bus
w([(270, 1000), (1000, 1000)], BLK, 4)
w([(980, 630), (980, 1000)], BLK); dot(980, 1000); dot(320, 1000); dot(270, 1000)
t(640, 1022, "COMMON GROUND: track pack B −, L298N GND, servo supply −, every servo brown wire, ESP32 GND", 12.5, "middle", bold=True)

# notes
notes = ["Notes",
         "• The track packs only power the L298N. Do not feed them to the servos or the ESP32.",
         "• 15 V − the L298N's ~2 V drop ≈ 13 V at the motors (about 12 V once alkalines sag under load): right for 12 V motors.",
         "• With the 5V-EN jumper removed, the L298N's logic gets 5 V from the ESP32's 5V/VIN pin (powered by USB).",
         "• Alkaline AAs sag under load; NiMH AAs (1.2 V each) give ~12 V in series (~10 V at the motors). Both are fine for testing; use a 3S Li-ion pack later."]
for i, s in enumerate(notes): t(30, 1052 + i * 0 if False else 1050 + i * 16 - 60 + 60, s, 12, bold=(i == 0)) if False else None
y0 = 1046
for i, s in enumerate(notes): t(30, y0 + i * 0, "", 1)
svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H+60}" viewBox="0 0 {W} {H+60}" font-family="Arial, Helvetica, sans-serif"><rect width="100%" height="100%" fill="#fff"/>' + "".join(out) + "".join(late)
svg += "".join(f'<text x="30" y="{1060 + i*18}" font-size="12.5"' + (' font-weight="700"' if i == 0 else '') + f'>{s}</text>' for i, s in enumerate(notes)) + "</svg>"
open(__import__("sys").argv[1], "w").write(svg)
