"""Run the topology optimisations and save the density fields (topo_*.npz) used by build.py.
Run: python topo_run.py   (about a minute)"""
import os, sys
import numpy as np
from topopt import *

HERE = os.path.dirname(os.path.abspath(__file__))
F = float(os.environ.get("TOPO_F", "20"))        # design load per case, N (about 2 kg on the arm)

# ------------------------------------------------------------------ stand: front profile (XZ), extruded 9 mm along the axis
def run_stand(volfrac=0.2, h=0.5):
    AX_Z, R_POCKET, RING, FOOT_X0, FOOT_T = 15.0, 12.1, 2.0, 18.0, 4.0
    g = Grid(-28, 28, 0, 30, h)
    r = np.hypot(g.xc, g.zc - AX_Z)
    void = r < R_POCKET
    solid = ((r >= R_POCKET) & (r < R_POCKET + RING)) | ((np.abs(g.xc) > FOOT_X0) & (g.zc < FOOT_T))
    fixed_n = (g.zn < 1e-6) & (np.abs(g.xn) >= FOOT_X0)             # bolted feet
    fixed = np.concatenate([2 * np.flatnonzero(fixed_n), 2 * np.flatnonzero(fixed_n) + 1])
    dirs = [(0, -1), (0, 1), (1, 0), (-1, 0), (1, -1), (-1, -1)]
    loads = [bearing_load(g, 0, AX_Z, R_POCKET, d, F, solid) for d in dirs]
    rho = optimise(g, solid, void, loads, fixed, volfrac, rmin=1.6, log=print)
    return g, rho, solid, void, loads, fixed

# ------------------------------------------------------------------ holder: front profile (XZ, axis at origin), extruded 16 mm
def run_holder(volfrac=0.12, h=0.5):
    HUB_R, MOT_HX, MOT_Z0 = 6.5, 7.4, 9.0         # hub round the shaft; motor block (pocket + 1.25 walls) from the terminal gap up
    TOP = 37.5                                    # 37.6 rounded to the grid
    g = Grid(-12, 12, -12, TOP, h)
    r = np.hypot(g.xc, g.zc)
    solid = (r < HUB_R) | ((np.abs(g.xc) < MOT_HX) & (g.zc > MOT_Z0))
    void = np.zeros_like(solid)
    fixed_n = np.hypot(g.xn, g.zn) < 4.0                             # the shaft, held by the bearing
    fixed = np.concatenate([2 * np.flatnonzero(fixed_n), 2 * np.flatnonzero(fixed_n) + 1])
    top = (np.abs(g.zn - g.zn.max()) < 1e-6) & (np.abs(g.xn) < MOT_HX)
    loads = [edge_load(g, top, d, F) for d in [(1, 0), (-1, 0), (0, -1), (0, 1)]]
    rho = optimise(g, solid, void, loads, fixed, volfrac, rmin=1.6, log=print)
    return g, rho, solid, void, loads, fixed


if __name__ == "__main__":
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    res = {}
    for name, fn, t in (("stand", run_stand, 9.0), ("holder", run_holder, 16.0)):
        print(name)
        g, rho, solid, void, loads, fixed = fn()
        binr = (rho > 0.5).astype(float)
        sc = stress_check(g, np.where(binr > 0, 1.0, 1e-9), loads, fixed, t)
        print(f"  kept {binr.sum() * g.h**2:.0f} mm2 of {(~void).sum() * g.h**2:.0f} mm2;  per load case at {F:.0f} N:",
              ", ".join(f"{s:.1f} MPa / {u*1000:.0f} um" for s, u in sc))
        np.savez(os.path.join(HERE, f"topo_{name}.npz"), rho=rho, x0=g.x0, z0=g.z0, h=g.h, nx=g.nx, nz=g.nz,
                 vm=np.array([s for s, u in sc]), du=np.array([u for s, u in sc]))
        res[name] = (g, rho)
    fig, ax = plt.subplots(1, 2, figsize=(10, 5.5))
    for a, (name, (g, rho)) in zip(ax, res.items()):
        a.imshow(g.field(rho).T, origin="lower", cmap="Greys", vmin=0, vmax=1,
                 extent=[g.x0, g.x0 + g.nx * g.h, g.z0, g.z0 + g.nz * g.h])
        a.set_title(f"{name}: optimised density (front view, mm)"); a.set_aspect("equal")
    plt.tight_layout(); out = os.path.join(HERE, "..", "previews", "6_topology_density.png")
    plt.savefig(out, dpi=110); print("saved", out)
