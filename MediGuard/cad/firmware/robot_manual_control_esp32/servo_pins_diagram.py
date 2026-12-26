# Writes servo_pins.svg: ESP32 signal pins and 6.0 V power for the five servos.
# Run: python3 servo_pins_diagram.py servo_pins.svg
import sys
out, late = [], []
W, H = 1180, 700
RED, BRN, ORG, BLK, GRY = "#d62728", "#7a4a1e", "#ff7f0e", "#222", "#555"
def box(x, y, w, h, fill, title, subs=(), tc="#111", size=14):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="#333" stroke-width="1.5"/>')
    y0 = y + h / 2 - 8 * len(subs) + 5
    out.append(f'<text x="{x+w/2}" y="{y0}" text-anchor="middle" font-weight="700" font-size="{size}" fill="{tc}">{title}</text>')
    for i, s in enumerate(subs):
        out.append(f'<text x="{x+w/2}" y="{y0+17*(i+1)}" text-anchor="middle" font-size="11.5" fill="{tc}">{s}</text>')
def wire(pts, col, width=3):
    out.append(f'<polyline points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="none" stroke="{col}" stroke-width="{width}" stroke-linejoin="round"/>')
def dot(x, y, col): out.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{col}"/>')
def pin(x, y): out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#fff" stroke="#333" stroke-width="1.5"/>')
def txt(x, y, s, size=12, anchor="start", col="#111", bold=False, halo=True):
    (late if halo else out).append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{col}"' + (' font-weight="700"' if bold else '')
                                   + (' stroke="#fff" stroke-width="4" paint-order="stroke"' if halo else '') + f'>{s}</text>')

txt(W / 2, 30, "MediGuard robot: servo pin diagram (robot_manual_control_esp32.ino)", 18, "middle", bold=True, halo=False)
txt(W / 2, 52, "Each servo has 3 wires: orange = signal, red = +6.0 V, brown = ground (−)", 12.5, "middle", GRY, halo=False)

# ESP32
box(40, 80, 230, 470, "#2b2b2b", "", tc="#fff")
txt(155, 112, "Maker ESP32", 17, "middle", "#fff", True, False)
txt(155, 132, "powered by USB or the LM2596 5 V", 10.5, "middle", "#ccc", halo=False)
rows = [("GPIO 18", "MG996R", "arm A (left)", "ARM_A_PIN"), ("GPIO 19", "MG996R", "arm B (right, mirrored)", "ARM_B_PIN"),
        ("GPIO 21", "MG90S", "pitch A (left)", "PITCH_A_PIN"), ("GPIO 22", "MG90S", "pitch B (right, mirrored)", "PITCH_B_PIN"),
        ("GPIO 23", "MG90S", "jaw open / close", "GRIP_PIN")]
RX, BX, SX = 760, 800, 880          # red bus, brown bus, servo box left edge
for i, (g, m, role, const) in enumerate(rows):
    yc = 180 + i * 70
    pin(270, yc); txt(262, yc + 4, g, 13, "end", "#fff", True, False)
    box(SX, yc - 28, 250, 56, "#f0f0f0", m, (role,), size=14)
    for dy, col in ((-16, ORG), (0, RED), (16, BRN)): pin(SX, yc + dy)
    wire([(270, yc), (600, yc), (600, yc - 16), (SX, yc - 16)], ORG, 3)            # signal
    wire([(RX, yc), (SX, yc)], RED, 3); dot(RX, yc, RED)                          # +6 V
    wire([(BX, yc + 16), (SX, yc + 16)], BRN, 3); dot(BX, yc + 16, BRN)           # ground
    txt(420, yc - 6, const, 11, "middle", "#a15c00")
# ESP32 GND to the servo ground
pin(270, 500); txt(262, 504, "GND", 13, "end", "#fff", True, False)
wire([(270, 500), (BX, 500)], BLK, 3.5); dot(BX, 500, BRN)
txt(500, 492, "common ground: REQUIRED", 12, "middle", BLK, True)

# rails and XL4016
wire([(RX, 180), (RX, 590)], RED, 4.5); wire([(BX, 196), (BX, 590)], BRN, 4.5)
box(690, 590, 180, 74, "#dff0d8", "XL4016 buck", ("OUT 6.0 V, up to 8 A", "IN from the 3S pack"), size=14)
pin(RX, 590); pin(BX, 590)
txt(RX - 8, 580, "OUT+", 11, "end", RED, True); txt(BX + 8, 580, "OUT−", 11, "start", BRN, True)
txt(RX - 10, 575, "+6.0 V rail", 12, "end", RED, True); txt(BX + 10, 560, "servo ground", 12, "start", BRN, True)
# capacitor across the rails
cy = 545
wire([(RX, cy), (777, cy)], RED, 2); wire([(783, cy), (BX, cy)], BRN, 2); dot(RX, cy, RED); dot(BX, cy, BRN)
out.append('<line x1="777" y1="533" x2="777" y2="557" stroke="#111" stroke-width="3"/>')
out.append('<path d="M 785 533 Q 779 545 785 557" fill="none" stroke="#111" stroke-width="3"/>')
txt(735, 532, "1000 µF 16 V (+ to red)", 10.5, "end", "#111")

notes = ["Notes",
         "• Never power the servos from the ESP32's 3.3 V or 5 V pins: two MG996R can draw ≈ 5 A when stalled.",
         "• Set the XL4016 to 6.0 V with a multimeter BEFORE plugging in any servo.",
         "• Arm B and pitch B are mirrored in the sketch (180° − angle + trim), so both sides turn the same way.",
         "• Pulse ranges in the sketch: MG996R 500–2500 µs, MG90S 500–2400 µs, at 50 Hz.",
         "• Crossing wires without a dot are NOT connected."]
for i, s in enumerate(notes): txt(40, 590 + i * 18, s, 12, bold=(i == 0), halo=False)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, Helvetica, sans-serif">'
       '<rect width="100%" height="100%" fill="#fff"/>' + "".join(out) + "".join(late) + "</svg>")
open(sys.argv[1], "w").write(svg); print("wrote", sys.argv[1])
