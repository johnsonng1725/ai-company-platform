"""Fit and clearance checks. Run: SEG=48 python check.py"""
from build import *

def ov(a, b):
    i = a ^ b
    return 0.0 if i.is_empty() else i.volume()

st, brg = stand(), bearing()
bb = st.bounding_box()
print(f"axis height {AX_Z:.1f} mm, stand {bb[3]-bb[0]:.0f} x {bb[4]-bb[1]:.0f} x {bb[5]-bb[2]:.0f} mm (W x D x H)")
print("bearing vs stand overlap          :", round(ov(brg, st), 3), "(0 = pocket clear, the 0.2 mm is the press fit)")
print("bearing seated on lip             :", round(ov(brg.translate([0, -0.05, 0]), st), 2), "mm3 when pushed 0.05 forward (> 0 = it bears on the lip)")
lip_ring = (BRG_OD - LIP_D) / 2
print(f"lip on the outer ring             : {lip_ring:.1f} mm radial, inner edge {LIP_D/2:.1f} > outer ring bore {BRG_OUT_RACE/2:.1f}")
print(f"shoulder on the inner ring        : shoulder r {SHOULDER_D/2:.1f} < inner ring r {BRG_IN_RACE/2:.1f} and > bore r {BRG_ID/2:.1f}")

h0 = holder_at(0)
print("holder vs bearing (shaft in bore) :", round(ov(h0, brg), 3))
print("n20 vs holder                     :", round(ov(holder_at(0, n20_local()), h0), 3))

# rotation: holder + motor against stand, table
free = []
for d in range(-180, 181, 5):
    h = holder_at(d) + holder_at(d, n20_local())
    zmin = h.bounding_box()[2]
    ok = ov(h, st) < 0.01 and zmin > 0.5
    free.append((d, ok, zmin))
run = [d for d, ok, _ in free if ok]
neg = [d for d in range(0, -181, -5) if dict((a, b) for a, b, _ in free)[d]]
pos = [d for d in range(0, 181, 5) if dict((a, b) for a, b, _ in free)[d]]
lo = next((d for d in range(0, -181, -5) if not dict((a, b) for a, b, _ in free)[d]), -180) + 5
hi = next((d for d in range(0, 181, 5) if not dict((a, b) for a, b, _ in free)[d]), 180) - 5
print(f"holder + motor swing (5° steps)    : {lo}° .. +{hi}° from upright, limited by the table")
print(f"holder lowest point upright       : {holder_at(0).bounding_box()[2]:.1f} mm above the table")
