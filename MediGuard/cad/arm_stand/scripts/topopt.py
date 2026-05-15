"""2D topology optimisation (SIMP, minimum compliance, several load cases) for profiles that are
extruded into printed parts.

Plane stress, bilinear quad elements on a regular grid of h x h mm, density filter, optimality-
criteria update. Passive-solid and passive-void masks keep the functional geometry (bearing ring,
bolt feet, motor pocket, shaft hub). The result is a density field; profile() turns it into a
manifold3d CrossSection by contouring at 0.5.
"""
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.ndimage import gaussian_filter

E_PLA, NU = 2500.0, 0.35            # MPa, printed PLA (conservative)


def ke_q4(nu=NU):
    """Element stiffness (E = 1, t = 1, unit square), nodes CCW from bottom-left, dofs (x, z) per node."""
    D = 1 / (1 - nu ** 2) * np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]])
    xi = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    K = np.zeros((8, 8)); g = 1 / np.sqrt(3)
    for a in (-g, g):
        for b in (-g, g):
            dN = np.array([[0.25 * s * (1 + t * b) for s, t in xi], [0.25 * t * (1 + s * a) for s, t in xi]])
            dN *= 2.0                                  # d/dx = 2 d/dxi for a unit square
            B = np.zeros((3, 8))
            B[0, 0::2] = dN[0]; B[1, 1::2] = dN[1]; B[2, 0::2] = dN[1]; B[2, 1::2] = dN[0]
            K += B.T @ D @ B * 0.25                    # det J = 1/4
    return K, D


class Grid:
    def __init__(self, x0, x1, z0, z1, h):
        self.h, self.x0, self.z0 = h, x0, z0
        self.nx, self.nz = int(round((x1 - x0) / h)), int(round((z1 - z0) / h))
        ex, ez = np.meshgrid(np.arange(self.nx), np.arange(self.nz), indexing="ij")
        self.ex, self.ez = ex.ravel(), ez.ravel()
        self.xc, self.zc = x0 + (self.ex + 0.5) * h, z0 + (self.ez + 0.5) * h          # element centres
        nxn, nzn = np.meshgrid(np.arange(self.nx + 1), np.arange(self.nz + 1), indexing="ij")
        self.xn, self.zn = x0 + nxn.ravel() * h, z0 + nzn.ravel() * h                    # node coords
        nid = lambda i, j: i * (self.nz + 1) + j
        n = np.stack([nid(self.ex, self.ez), nid(self.ex + 1, self.ez), nid(self.ex + 1, self.ez + 1), nid(self.ex, self.ez + 1)], 1)
        self.edof = np.repeat(n, 2, 1) * 2 + np.tile([0, 1], 4)
        self.ndof = 2 * (self.nx + 1) * (self.nz + 1)
        self.KE, self.D = ke_q4()

    def field(self, rho):
        return rho.reshape(self.nx, self.nz)


def solid_nodes(g, solid):
    m = np.zeros(g.ndof // 2, bool); m[np.unique(g.edof[solid][:, 0::2] // 2)] = True
    return m

def bearing_load(g, cx, cz, r, direction, F, solid):
    """Nodal forces for a bearing pushing on the bore surface (radius r) in `direction`, total F (N).
    Only nodes that belong to solid elements, within one element of the bore, are loaded."""
    d = np.asarray(direction, float); d /= np.linalg.norm(d)
    f = np.zeros(g.ndof)
    rr = np.hypot(g.xn - cx, g.zn - cz)
    ring = solid_nodes(g, solid) & (rr < r + g.h)
    nrm = np.stack([(g.xn - cx) / np.maximum(rr, 1e-9), (g.zn - cz) / np.maximum(rr, 1e-9)], 1)
    w = np.where(ring, np.clip(nrm @ d, 0, None), 0.0)
    w /= w.sum()
    f[0::2] = F * d[0] * w; f[1::2] = F * d[1] * w
    return f


def edge_load(g, mask_nodes, direction, F):
    d = np.asarray(direction, float)
    f = np.zeros(g.ndof); w = mask_nodes.astype(float); w /= w.sum()
    f[0::2] = F * d[0] * w; f[1::2] = F * d[1] * w
    return f


def solve(g, rho, loads, fixed, penal=3.0, E=1.0, t=1.0, emin=1e-6):
    Ee = (emin + rho ** penal * (1 - emin)) * E * t
    iK = np.repeat(g.edof, 8, 1).ravel(); jK = np.tile(g.edof, 8).ravel()
    sK = (g.KE.ravel()[None, :] * Ee[:, None]).ravel()
    K = sp.coo_matrix((sK, (iK, jK)), shape=(g.ndof, g.ndof)).tocsc()
    free = np.setdiff1d(np.arange(g.ndof), fixed)
    Kf = K[free][:, free]
    U = []
    for f in loads:
        u = np.zeros(g.ndof); u[free] = spsolve(Kf, f[free]); U.append(u)
    return U


def optimise(g, solid, void, loads, fixed, volfrac, rmin=1.2, penal=3.0, iters=250, log=None):
    """volfrac = fraction of the free (non-passive) area to keep. Density filter + Heaviside projection
    (beta doubled 1 -> 32) so the result ends up crisp solid / void, with members about 2*rmin wide or more."""
    from scipy.ndimage import convolve
    design = ~(solid | void)
    rho = np.where(solid, 1.0, np.where(void, 1e-3, volfrac))
    r = int(np.ceil(rmin / g.h))
    di, dj = np.meshgrid(np.arange(-r, r + 1), np.arange(-r, r + 1), indexing="ij")
    wk = np.maximum(0, rmin / g.h - np.hypot(di, dj))
    norm = convolve(np.ones((g.nx, g.nz)), wk, mode="constant").ravel()
    filt = lambda a: convolve(g.field(a), wk, mode="constant").ravel() / norm
    filt_t = lambda a: convolve(g.field(a / norm), wk, mode="constant").ravel()     # transpose, for the chain rule
    eta = 0.5
    def proj(x, b):
        return (np.tanh(b * eta) + np.tanh(b * (x - eta))) / (np.tanh(b * eta) + np.tanh(b * (1 - eta)))
    def dproj(x, b):
        return b * (1 - np.tanh(b * (x - eta)) ** 2) / (np.tanh(b * eta) + np.tanh(b * (1 - eta)))
    phys = lambda x, b: np.where(solid, 1.0, np.where(void, 1e-3, proj(filt(x), b)))
    target = volfrac * design.sum() + solid.sum()
    beta, it, since = 1.0, 0, 0
    while it < iters:
        it += 1; since += 1
        rt = filt(rho); rp = phys(rho, beta)
        U = solve(g, rp, loads, fixed, penal)
        c, dc = 0.0, np.zeros_like(rho)
        for u in U:
            ue = u[g.edof]
            ce = np.einsum("ij,jk,ik->i", ue, g.KE, ue)
            c += ((1e-6 + rp ** penal * (1 - 1e-6)) * ce).sum()
            dc += -penal * rp ** (penal - 1) * ce
        dp = np.where(design, dproj(rt, beta), 0.0)
        dc = np.minimum(filt_t(dc * dp), -1e-12)
        dv = np.maximum(filt_t(dp), 1e-12)
        l1, l2, move = 1e-12, 1e12, 0.1
        while (l2 - l1) / (l1 + l2) > 1e-5:
            lm = np.sqrt(l1 * l2)
            new = np.clip(rho * np.sqrt(-dc / (lm * dv)), np.maximum(1e-3, rho - move), np.minimum(1.0, rho + move))
            new = np.where(solid, 1.0, np.where(void, 1e-3, new))
            if phys(new, beta)[design].sum() + solid.sum() > target: l1 = lm
            else: l2 = lm
        change = np.abs(new - rho).max(); rho = new
        if log and (it % 20 == 0 or it == 1):
            grey = np.mean((rp[design] > 0.1) & (rp[design] < 0.9))
            log(f"  it {it:3d}  beta {beta:4.0f}  compliance {c:12.3f}  change {change:.3f}  grey {grey:.2f}")
        if beta < 32 and (since >= 40 or change < 0.01):
            beta *= 2; since = 0
    rp = phys(rho, beta)
    return np.where(solid, 1.0, np.where(void, 0.0, rp))


def stress_check(g, rho_bin, loads, fixed, t):
    """Von Mises stress (MPa) and peak displacement (mm) of the thresholded design, real PLA modulus."""
    U = solve(g, rho_bin, loads, fixed, penal=3.0, E=E_PLA, t=t, emin=1e-9)
    Bc = np.zeros((3, 8))                                    # strain at the element centre
    dN = np.array([[-1, 1, 1, -1], [-1, -1, 1, 1]]) * 0.5 / g.h
    Bc[0, 0::2] = dN[0]; Bc[1, 1::2] = dN[1]; Bc[2, 0::2] = dN[1]; Bc[2, 1::2] = dN[0]
    out = []
    for u in U:
        eps = (Bc @ u[g.edof].T).T
        s = eps @ (E_PLA * g.D).T
        vm = np.sqrt(s[:, 0] ** 2 - s[:, 0] * s[:, 1] + s[:, 1] ** 2 + 3 * s[:, 2] ** 2)
        vm = np.where(rho_bin > 0.5, vm, 0)
        att = solid_nodes(g, rho_bin > 0.5)
        out.append((vm.max(), np.hypot(u[0::2], u[1::2])[att].max()))
    return out


def profile(g, rho, level=0.5, smooth=0.6):
    """Contour the density field at `level` -> list of closed polygons (mm)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    f = gaussian_filter(g.field(rho), smooth)
    pad = np.pad(f, 1, constant_values=0.0)
    xs = g.x0 + (np.arange(g.nx + 2) - 0.5) * g.h
    zs = g.z0 + (np.arange(g.nz + 2) - 0.5) * g.h
    fig = plt.figure(); cs = plt.contour(xs, zs, pad.T, levels=[level]); plt.close(fig)
    polys = []
    for path in cs.get_paths():
        for poly in path.to_polygons():
            if len(poly) > 3:
                polys.append([tuple(p) for p in poly])
    return polys
