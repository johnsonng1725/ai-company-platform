"""Fit checks. Run: SEG=48 python check.py"""
import importlib.util
import math
from build import *

def ov(a, b):
    i = a ^ b
    return 0.0 if i.is_empty() else round(i.volume(), 3)

C = coupler()
print(f"coupler {OD:.0f} mm across x {Z1 - Z0:.1f} mm tall; bottom {Z0} mm above the cap, top {Z1:.1f}")
print("overlaps (all 0): shaft", ov(C, n20_shaft()), " M1.6 heads", ov(C, cap_screw_heads()))
melt = ov(C, screw())
well = math.pi * (WELL_D / 2) ** 2 * WELL_H
print(f"head pressed in: {HEAT_UNDER / 2:.2f} mm of plastic melted all round ({melt:.1f} mm3), well under it {well:.1f} mm3; "
      f"head {HEAD_SINK} mm below the top face")
print("shaft grips (> 0 when the shaft is 0.1 mm fatter):", ov(C, d_prism(SH_D + D_CL + 0.1, SH_FLAT + D_CL + 0.1, 0, SH_L)), "mm3")
print(f"D bore {SH_D + D_CL:.2f} / flat {SH_FLAT + D_CL:.2f}, {BORE_TOP - Z0:.1f} mm of shaft engaged; shaft tip {BORE_TOP - SH_L:.1f} below the bore end")
print(f"walls: round the head {(OD - HEAD_D) / 2:.2f} mm once it is in, round the shaft {(OD - SH_D) / 2:.1f} mm; "
      f"solid between the motor shaft and the well {Z_WELL0 - BORE_TOP:.1f} mm")
# on the real holder: does it spin clear?
spec = importlib.util.spec_from_file_location("arm", os.path.join(HERE, "..", "..", "arm_stand", "scripts", "build.py"))
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
ym = A.H_Y1 + (A.N20_T + A.MOT_CL) / 2
H = A.holder_local()
print("vs arm-stand holder (any angle of the coupler):",
      max(ov(H, C.rotate([0, 0, a]).translate([0, ym, A.H_TOP])) for a in range(0, 360, 30)), "mm3")
