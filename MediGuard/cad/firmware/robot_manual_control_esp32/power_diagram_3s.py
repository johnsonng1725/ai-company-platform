# Writes power_3s.svg: power wiring only (no signal wires) for the self-built 3S Li-ion pack,
# the two buck converters and every actuator. Signal wiring is in wiring_3s.svg.
# Run: python3 power_diagram_3s.py power_3s.svg
import sys
out = []; late = []
W, H = 1500, 1010
RED, BLK, ORG, BLU, PUR, YEL, GRY = "#d62728", "#222", "#ff7f0e", "#1f77b4", "#9467bd", "#c9a400", "#555"
def box(x, y, w, h, fill, title, subs=(), tc="#111", size=14):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="#333" stroke-width="1.5"/>')
    n = len(subs); y0 = y + h / 2 - 8 * n + 5
    out.append(f'<text x="{x+w/2}" y="{y0}" text-anchor="middle" font-weight="700" font-size="{size}" fill="{tc}">{title}</text>')
    for i, s in enumerate(subs):
        out.append(f'<text x="{x+w/2}" y="{y0+17*(i+1)}" text-anchor="middle" font-size="11.5" fill="{tc}">{s}</text>')
def wire(pts, col, width=3, dash=None):
    d = " ".join(f"{x},{y}" for x, y in pts)
    out.append(f'<polyline points="{d}" fill="none" stroke="{col}" stroke-width="{width}" stroke-linejoin="round"'
               + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
def dot(x, y, col="#111"): out.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{col}"/>')
def txt(x, y, s, size=12, anchor="start", col="#111", bold=False, halo=True):
    (late if halo else out).append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{col}"' + (' font-weight="700"' if bold else '')
                                   + (' stroke="#fff" stroke-width="4" paint-order="stroke"' if halo else '') + f'>{s}</text>')
def pin(x, y, label=None, side="L", size=11):
    out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#fff" stroke="#333" stroke-width="1.5"/>')
    if label:
        if side == "L": txt(x + 8, y + 4, label, size, halo=False)
        elif side == "R": txt(x - 8, y + 4, label, size, "end", halo=False)
        elif side == "B": txt(x, y - 8, label, size, "middle", halo=False)
        else: txt(x, y + 16, label, size, "middle", halo=False)

txt(W / 2, 30, "MediGuard robot: power wiring from the self-built 3S pack to the lower-voltage actuators", 18, "middle", bold=True, halo=False)
txt(W / 2, 52, "Power only. Signal wires (ESP32 GPIO to L298N IN1–IN4 and to the servo signal leads) are in wiring_3s.png.", 12, "middle", GRY, halo=False)

# ---------------- 3S pack and BMS
for i, x in enumerate((30, 175, 320)):
    box(x, 90, 115, 56, "#f5e6b8", f"Cell {i+1}", ("INR18650-35V", "3.0–4.2 V"), size=13)
    txt(x - 3, 82, "−", 15, "start", bold=True, halo=False); txt(x + 108, 82, "+", 15, "start", bold=True, halo=False)
wire([(145, 118), (175, 118)], "#888", 6); wire([(290, 118), (320, 118)], "#888", 6)
txt(232, 166, "nickel-strip links between cells", 10, "middle", GRY)
box(30, 225, 420, 70, "#fde9d9", "HX-3S-25A BMS", ("balances the cells; cuts off on over-charge, over-discharge, over-current",), size=13)
for x, l in ((40, "B−"), (160, "B1"), (305, "B2"), (440, "B+")): pin(x, 225, l, "T", 11)
wire([(30, 118), (20, 118), (20, 200), (40, 200), (40, 225)], BLK, 2.5)      # cell 1 −  → B−
wire([(160, 118), (160, 225)], YEL, 2); dot(160, 118, YEL)                    # 1/2 junction → B1
wire([(305, 118), (305, 225)], YEL, 2); dot(305, 118, YEL)                    # 2/3 junction → B2
wire([(435, 118), (440, 118), (440, 225)], RED, 3)                            # cell 3 + → B+
txt(168, 205, "balance wires", 10, col="#8a7000")
pin(450, 275, None); txt(456, 292, "P−", 11, halo=False)

# ---------------- fuse, lever connectors, buses
wire([(440, 118), (500, 118), (500, 150)], RED, 3.5); dot(440, 118, RED)
txt(505, 110, "pack + (B+ = P+)", 11, col=RED)
box(472, 150, 56, 60, "#eeeeee", "10 A", ("fuse",), size=12)
box(440, 300, 180, 52, "#eeeeee", "2 × lever connectors", ("open the + one to switch off",), size=12.5)
pin(500, 300, None); pin(560, 300, None); txt(488, 296, "+", 14, "end", RED, True, False); txt(572, 296, "−", 14, "start", BLK, True, False)
wire([(500, 210), (500, 300)], RED, 3.5)
wire([(450, 275), (560, 275), (560, 300)], BLK, 3.5)
txt(250, 316, "P− = pack negative, switched by the BMS", 11, "middle")
PX, GX = 520, 575            # + bus and ground bus, running down past the lever connectors
wire([(500, 352), (500, 372), (PX, 372), (PX, 900)], RED, 4)
wire([(560, 352), (560, 372), (GX, 372), (GX, 930)], BLK, 4)
txt(PX - 6, 420, "+ bus 9–12.6 V", 11, "end", RED); txt(PX - 6, 434, "18 AWG", 11, "end", RED)
txt(GX - 8, 952, "ground bus (−)", 11, "end", BLK, True)

def feed(y_in_p, y_in_n, x_box):
    wire([(PX, y_in_p), (x_box, y_in_p)], RED, 3); dot(PX, y_in_p, RED)
    wire([(GX, y_in_n), (x_box, y_in_n)], BLK, 3); dot(GX, y_in_n, BLK)

BX, BW = 640, 245            # converter / driver column
# ---------------- branch 1: L298N straight from the pack
box(BX, 395, BW, 125, "#c9302c", "L298N", ("VS = pack, 9–12.6 V", "ENA + ENB jumpers ON", "5V-EN jumper REMOVED"), tc="#fff", size=16)
pin(BX, 425, "12V / VS", "L"); pin(BX, 485, "GND", "L"); pin(BX + BW / 2, 520, None)
txt(BX + BW / 2 + 10, 538, "+5V logic in", 10.5, "start", ORG)
feed(425, 485, BX)
for y, l in ((420, "OUT1/2"), (490, "OUT3/4")): pin(BX + BW, y, l, "R")
box(985, 388, 190, 56, "#e8e8e8", "LEFT track motor", ("XR25-370, 12 V",), size=13)
box(985, 462, 190, 56, "#e8e8e8", "RIGHT track motor", ("XR25-370, 12 V",), size=13)
wire([(BX + BW, 415), (985, 410)], BLU, 3); wire([(BX + BW, 425), (985, 422)], BLU, 3)
wire([(BX + BW, 485), (985, 484)], PUR, 3); wire([(BX + BW, 495), (985, 496)], PUR, 3)
txt(1190, 408, "M+ / M− only", 11); txt(1190, 424, "≈ 8–10.5 V at the motor", 11); txt(1190, 440, "(L298N drops ≈ 2 V)", 11)
txt(1190, 482, "≤ 2 A per channel", 11); txt(1190, 498, "encoders: 3.3 V later", 11)

# ---------------- branch 2: XL4016 at 6.0 V for all five servos
box(BX, 580, BW, 100, "#dff0d8", "XL4016 buck", ("IN 9–12.6 V  →  OUT 6.0 V", "up to 8 A (fan/heatsink on)"), size=15)
pin(BX, 605, "IN+", "L"); pin(BX, 655, "IN−", "L"); pin(BX + BW, 605, "OUT+", "R"); pin(BX + BW, 655, "OUT−", "R")
feed(605, 655, BX)
RY, NY = 605, 655
wire([(BX + BW, RY), (1480, RY)], RED, 4); wire([(BX + BW, NY), (1480, NY)], BLK, 4)
txt(1480, RY - 10, "+6.0 V servo rail (18 AWG)", 12, "end", RED, True)
txt(1480, NY + 18, "servo rail −", 12, "end", BLK, True)
# 1000 µF capacitor across the rail
cx = 960
wire([(cx, RY), (cx, 622)], RED, 2.5); wire([(cx, 638), (cx, NY)], BLK, 2.5); dot(cx, RY, RED); dot(cx, NY, BLK)
out.append(f'<line x1="{cx-14}" y1="622" x2="{cx+14}" y2="622" stroke="#111" stroke-width="3"/>')
out.append(f'<path d="M {cx-14} 640 Q {cx} 632 {cx+14} 640" fill="none" stroke="#111" stroke-width="3"/>')
txt(cx + 18, 628, "+", 12, bold=True, halo=False)
txt(cx + 4, 690, "1000 µF", 11, "start", bold=True); txt(cx + 4, 704, "16 V", 11, "start", bold=True)
servos = [("MG996R", "arm A (left)", "GPIO 18"), ("MG996R", "arm B (right)", "GPIO 19"), ("MG90S", "pitch A", "GPIO 21"),
          ("MG90S", "pitch B", "GPIO 22"), ("MG90S", "jaw", "GPIO 23")]
for i, (m, role, g) in enumerate(servos):
    x = 1010 + i * 85; bw = 78
    box(x, 735, bw, 62, "#f0f0f0", m, (role,), size=12.5)
    wire([(x + 22, RY), (x + 22, 735)], RED, 2.5); dot(x + 22, RY, RED)
    wire([(x + 39, NY), (x + 39, 735)], "#7a4a1e", 2.5); dot(x + 39, NY, BLK)
    wire([(x + 56, 735), (x + 56, 690)], ORG, 2.5, "4,3")
    txt(x + 39, 815, f"signal: {g}", 10, "middle", "#a15c00")
txt(1222, 842, "red = +6 V · brown = − · orange (dashed) = signal from the ESP32", 10.5, "middle", GRY)

# ---------------- branch 3: LM2596 at 5.0 V for the logic
box(BX, 860, BW, 90, "#dff0d8", "LM2596 buck", ("IN 9–12.6 V  →  OUT 5.0 V", "up to 3 A"), size=15)
pin(BX, 880, "IN+", "L"); pin(BX, 930, "IN−", "L"); pin(BX + BW, 880, "OUT+", "R"); pin(BX + BW, 930, "OUT−", "R")
feed(880, 930, BX)
wire([(BX + BW, 880), (1400, 880)], ORG, 3.5); wire([(BX + BW, 930), (1400, 930)], BLK, 3)
txt(1400, 872, "+5.0 V logic rail", 12, "end", ORG, True)
for i, (n, s) in enumerate((("Maker ESP32", "5V / VIN pin"), ("ESP32-CAM", "5V pin"))):
    x = 1000 + i * 190
    box(x, 955, 150, 50, "#2b2b2b", n, (s,), tc="#fff", size=13)
    wire([(x + 50, 880), (x + 50, 955)], ORG, 2.5); dot(x + 50, 880, ORG)
    wire([(x + 100, 930), (x + 100, 955)], BLK, 2.5); dot(x + 100, 930, BLK)
# L298N logic feed
wire([(915, 880), (915, 560), (BX + BW / 2, 560), (BX + BW / 2, 520)], ORG, 2.5, "7,4"); dot(915, 880, ORG)
txt(922, 575, "5 V to the L298N +5V terminal", 10.5, col="#a15c00")

# ---------------- left-hand notes
notes_l = [("Set each converter with a multimeter", True), ("BEFORE connecting any load:", True), ("XL4016 → 6.0 V, LM2596 → 5.0 V.", False),
           ("", False), ("Charging", True), ("12.6 V 1 A CC/CV charger through the", False), ("5.5 × 2.1 mm jack: + to pack +,", False),
           ("− to BMS P−. The BMS balances the cells.", False), ("Stop using the pack at about 10 V.", False),
           ("", False), ("Current budget (worst case)", True), ("Servos stalled: 2 × 2.5 A + 3 × 0.7 A ≈ 7 A", False),
           ("  → inside the XL4016's 8 A; normal ≈ 1–2 A", False), ("Logic: ESP32 + ESP32-CAM ≈ 0.5–0.8 A", False),
           ("Tracks: up to ≈ 2 A each through the L298N", False), ("The 10 A fuse covers the whole pack.", False)]
for i, (s, b) in enumerate(notes_l): txt(30, 420 + i * 19, s, 12, bold=b, halo=False)
txt(30, 760, "Crossing wires without a dot", 11.5, col=GRY, halo=False); txt(30, 776, "are NOT connected.", 11.5, col=GRY, halo=False)
txt(30, 810, "All negatives meet at BMS P−: L298N GND,", 11.5, bold=True, halo=False)
txt(30, 826, "both converters' IN− and OUT−, every servo", 11.5, bold=True, halo=False)
txt(30, 842, "brown wire, ESP32 GND and ESP32-CAM GND.", 11.5, bold=True, halo=False)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, Helvetica, sans-serif">'
       '<rect width="100%" height="100%" fill="#fff"/>' + "".join(out) + "".join(late) + "</svg>")
open(sys.argv[1], "w").write(svg)
print("wrote", sys.argv[1])
