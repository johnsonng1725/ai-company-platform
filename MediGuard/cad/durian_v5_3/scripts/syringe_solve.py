"""Pick syringe anchor points for the 1:3.64 arm (10 mL syringe, ~55 mm usable stroke)."""
import numpy as np
P = np.array([-112.0, 241.4])          # lower arm pivot (Y fwd, Z up), mm
TH = np.radians(np.arange(-15, 44.01, 0.5))
L0, L1 = 97.0, 147.0                   # allowed eye-to-eye range (closed 95, +55 stroke, small margins)
best = None
for a in np.arange(30, 151, 2.0):                 # attach distance along the boom
    for c in np.arange(-14, 15, 2.0):             # offset below (+) / above (-) the boom axis
        tip = P[None] + a * np.c_[np.cos(TH), np.sin(TH)] + c * np.c_[np.sin(TH), -np.cos(TH)]
        for yb in np.arange(-170, 60, 2.0):
            for zb in np.arange(140, 205, 2.0):
                L = np.hypot(tip[:, 0] - yb, tip[:, 1] - zb)
                if L.min() < L0 or L.max() > L1: continue
                if np.any(np.diff(L) <= 0): continue          # must extend monotonically as the arm rises
                # lever arm at horizontal (torque per unit force); bigger is better
                k = np.searchsorted(np.degrees(TH), 0.0)
                d = tip[k] - [yb, zb]; r = tip[k] - P
                lever = abs(r[0] * d[1] - r[1] * d[0]) / np.linalg.norm(d)
                lever_lo = min(abs((tip[i] - P)[0] * (tip[i] - [yb, zb])[1] - (tip[i] - P)[1] * (tip[i] - [yb, zb])[0]) / L[i] for i in (0, len(TH) - 1))
                score = min(lever, lever_lo)
                if best is None or score > best[0]:
                    best = (score, a, c, yb, zb, L.min(), L.max(), lever, lever_lo)
s, a, c, yb, zb, lmin, lmax, lev, levlo = best
print(f"attach {a:.0f} mm along boom, offset {c:+.0f} mm; base at Y {yb:.0f} Z {zb:.0f}")
print(f"eye-to-eye {lmin:.1f} .. {lmax:.1f} mm (stroke {lmax - lmin:.1f}); lever at 0 deg {lev:.1f} mm, worst end {levlo:.1f} mm")
