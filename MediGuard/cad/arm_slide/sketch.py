"""Concept sketch: canvas slide + front loader bucket (the red part). Sizes in mm.
L is the real arm length; the other sizes are scaled from the user's whiteboard drawing."""
import sys, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle
plt.rcParams["font.family"] = ["Arial", "Arial Unicode MS", "Heiti TC", "Hiragino Sans GB", "DejaVu Sans"]

L, H = 300.0, 138.0            # arm length, gap between upper and lower pins
BAR = 410.0                    # red bar length
FLOOR, FRONT = 118.0, 63.0     # bucket floor, front wall
TILT = 15.0                    # bucket floor slopes down to the back
W = 110.0                      # between the two red bars (assumed)
DOWN, UP = -30.0, 50.0
RED, BLUE, INK, CLOTH, GREY = "#d9291c", "#2f6fde", "#222222", "#e9c98f", "#8a8f98"
r = np.radians
u = lambda a: np.array([np.cos(r(a)), np.sin(r(a))])

A, B = np.array([0, H]), np.zeros(2)
def pose(t):
    D = B + L*u(t); C = D + [0, H]
    d = (A-D)/np.linalg.norm(A-D)
    F = D + FLOOR*u(TILT)                # front bottom corner
    G = F + FRONT*u(136)                 # top of front wall, leaning back
    return dict(D=D, C=C, d=d, E=D+BAR*d, F=F, G=G, s=np.linalg.norm(A-D))

def beam(ax, p, q, w=34, c=BLUE, ext=(18, 18), z=2):
    e = (q-p)/np.linalg.norm(q-p); n = np.array([-e[1], e[0]])*w/2
    p, q = p-e*ext[0], q+e*ext[1]
    ax.add_patch(Polygon([p+n, q+n, q-n, p-n], closed=True, fc=c+"14", ec=c, lw=1.5, zorder=z))

def note(ax, txt, xy, at, c=INK, ha="center", size=11):
    ax.annotate(txt, xy=xy, xytext=at, ha=ha, va="center", fontsize=size, color=c, zorder=20,
                arrowprops=dict(arrowstyle="-", color=c, lw=.9, shrinkA=3, shrinkB=1))

def side(ax, t, up):
    P = pose(t); D, C, d, E, F, G = (P[k] for k in "DCdEFG")
    beam(ax, B, A, ext=(26, 26)); beam(ax, D, C, ext=(26, 26)); beam(ax, A, C); beam(ax, B, D)
    # side wall, canvas, bar, bucket
    ax.add_patch(Polygon([D, F, G, D+90*pose(DOWN)["d"]], closed=True, fc=RED+"1c", ec=RED, lw=1, ls=(0, (4, 3)), zorder=4))
    x = np.linspace(0, 1, 60)[:, None]; n = np.array([d[1], -d[0]])
    if n[1] > 0: n = -n
    cl = D + (E-D)*x + n*13*np.sin(np.pi*x)
    ax.add_patch(Polygon(np.vstack([cl, [E, D]]), closed=True, fc=CLOTH, ec="#a8803a", lw=1, zorder=5))
    ax.plot(*zip(D, E), color=RED, lw=4.5, solid_capstyle="round", zorder=7)
    ax.plot(*zip(D, F, G), color=RED, lw=4.5, solid_joinstyle="round", solid_capstyle="round", zorder=7)
    # gripper on the front wall
    PV = G + 41*u(-2)
    ax.plot(*zip(G+10*u(-44), PV, G+46*u(-44)), color=BLUE, lw=2.2, zorder=8)
    a = -42 if up else 158
    J = PV + 58*u(a); e, m = u(a), u(a+90)
    if not up:
        ax.plot(*zip(PV, PV+58*u(-42)), color=BLUE, lw=1.4, ls=":", zorder=6)
        th = np.linspace(-36, 150, 50); arc = PV + 60*np.c_[np.cos(r(th)), np.sin(r(th))]
        ax.plot(*arc.T, color=BLUE, lw=1.2, ls="--", zorder=6)
        ax.annotate("", xy=arc[-1], xytext=arc[-4], arrowprops=dict(arrowstyle="-|>", color=BLUE), zorder=6)
    ax.plot(*zip(PV, J), color=BLUE, lw=2.6, zorder=8)
    ax.plot(*zip(J+13*m+22*e, J+13*m, J-13*m, J-13*m+22*e), color=BLUE, lw=2.6, zorder=8)
    for p in (A, B, C, D): ax.add_patch(Circle(p, 12, fc="white", ec=INK, lw=1.8, zorder=9))
    ax.add_patch(Circle(PV, 7, fc="white", ec=INK, lw=1.6, zorder=9))
    ax.plot(*D, "o", color=RED, ms=6, zorder=10)
    # swivel sleeve at A
    n2 = np.array([-d[1], d[0]])*7
    ax.add_patch(Polygon([A+17*d+n2, A-17*d+n2, A-17*d-n2, A+17*d-n2], closed=True, fc=INK, ec=INK, zorder=11))
    return P

def ball(ax, p, R=17, ghost=False):
    ax.add_patch(Circle(p, R, fc="#c9d84a" if not ghost else "none", ec="#76801c", lw=1.3, ls="--" if ghost else "-", zorder=12))

fig = plt.figure(figsize=(16, 14.6), facecolor="white")
def panel(rect, title, at):
    ax = fig.add_axes(rect); ax.set_aspect("equal"); ax.axis("off")
    fig.text(*at, title, fontsize=15, fontweight="bold", color=INK); return ax

# ---------- 1 the red part alone, simple oblique projection
ax = panel([.03, .53, .60, .39], "1  The red part on its own", (.03, .935))
P = pose(DOWN); D = P["D"]
proj = lambda p, y: np.array([p[0]-D[0] + .62*y, p[1]-D[1] + .40*y])
near, far = 0, W
q = lambda k, y: proj(P[k], y)
def poly(pts, fc, ec=RED, lw=2, z=3, alpha=1, ls="-"):
    ax.add_patch(Polygon(pts, closed=True, fc=fc, ec=ec, lw=lw, zorder=z, alpha=alpha, ls=ls))
top = D + 90*pose(DOWN)["d"]
poly([q("D", far), q("F", far), q("G", far), proj(top, far)], "#f6c9c4", z=2)
poly([q("D", near), q("F", near), q("F", far), q("D", far)], "#f1aea7", z=3)
x = np.linspace(0, 1, 40)
E = P["E"]; ys = np.linspace(0, W, 25)
sag = lambda s, y: 16*np.sin(np.pi*y/W)*np.sin(np.pi*np.clip(s, .02, .98))**.4
grid = lambda s, y: proj(D+(E-D)*s, y) - np.array([0, sag(s, y)])
edge = [grid(0, y) for y in ys] + [grid(s, W) for s in x] + [grid(1, y) for y in ys[::-1]] + [grid(s, 0) for s in x[::-1]]
poly(edge, CLOTH, ec="#a8803a", lw=1.2, z=4)
for s in np.linspace(.1, .9, 9): ax.plot(*np.array([grid(s, y) for y in ys]).T, color="#b58b45", lw=.8, alpha=.7, zorder=5)
for y in (near, far):
    ax.plot(*zip(q("D", y), q("E", y)), color=RED, lw=6, solid_capstyle="round", zorder=6)
    for s in np.linspace(.08, .94, 9):
        ax.plot(*proj(D+(E-D)*s, y), "o", color="white", mec=INK, ms=4, zorder=7)
for k in "DE": ax.plot(*zip(q(k, near), q(k, far)), color=RED, lw=5, solid_capstyle="round", zorder=6)
poly([q("F", near), q("G", near), q("G", far), q("F", far)], "#e9857b", z=8, alpha=.8)
poly([q("D", near), q("F", near), q("G", near), proj(top, near)], RED, z=9, alpha=.3)
for y in (near, far): ax.plot(*q("D", y), "o", color="white", mec=INK, mew=2, ms=11, zorder=12)
note(ax, "Two red bars, 410 long\n(8 mm rod or tube)", proj(D+(E-D)*.62, 0), (-345, 120), RED)
note(ax, "帆布 canvas, clipped along both bars\nLeave about 15 slack so it makes a trough", grid(.55, 70), (35, 292), "#8a6420")
note(ax, "End rod keeps the\nbars apart", q("E", 40), (-370, 330), RED)
note(ax, "Back wall = canvas\n(moves)", grid(.13, 60), (-215, -5), "#8a6420")
note(ax, "Hinge rod, on the\nlower front arm pivot", q("D", near), (-110, -62), INK)
note(ax, "3 fixed walls:\nleft, right, front", proj((P["F"]+P["G"])/2, 45), (262, 125), RED)
note(ax, "Floor 118 long, slopes 15° down\nto the back so the object\nrests on the canvas", (q("D", near)+q("F", near))/2, (120, -62), RED)
ax.set_xlim(-450, 330); ax.set_ylim(-95, 385)

# ---------- 2 sleeve detail (cross-section of one bar)
ax = panel([.66, .55, .31, .37], "2  Slider at the top rear pivot (end view)", (.66, .935))
ax.add_patch(plt.Rectangle((-62, -34), 16, 68, fc=BLUE+"22", ec=BLUE, lw=1.6))
ax.add_patch(plt.Rectangle((-70, -6), 52, 12, fc="#c8ccd2", ec=INK, lw=1.4, zorder=2))
th = np.linspace(r(28), r(332), 80)
C2 = np.vstack([np.c_[22*np.cos(th), 22*np.sin(th)], np.c_[13.5*np.cos(th[::-1]), 13.5*np.sin(th[::-1])]])
ax.add_patch(Polygon(C2, closed=True, fc="#444", ec=INK, zorder=4))
ax.add_patch(Circle((0, 0), 11.5, fc=RED, ec=INK, zorder=5))
ax.plot([9, 26], [0, 0], color=INK, lw=4, zorder=6)
xx = np.linspace(26, 88, 40); ax.plot(xx, -14*np.sin((xx-26)/62*np.pi/2)**1.2, color="#b58b45", lw=5, zorder=5)
note(ax, "Upper pivot\npost", (-54, 30), (-54, 58), BLUE)
note(ax, "Pivot pin: lets the\nsleeve swing", (-34, -5), (-46, -54), INK)
note(ax, "C-shaped sleeve:\nbar slides through", (4, 21), (12, 58), INK)
note(ax, "Red bar", (3, -9), (10, -54), RED)
note(ax, "Canvas passes out\nthrough the slot", (55, -11), (62, -40), "#8a6420")
ax.set_xlim(-85, 95); ax.set_ylim(-72, 74)

# ---------- 3 arms down
ax = panel([.02, .03, .46, .48], "3  Arms down: drop the object in", (.03, .505))
P = side(ax, DOWN, False); D = P["D"]
R = 17; e, f = P["d"], u(TILT)                         # ball touching bar line and floor
half = np.arccos(e@f)/2; bis = (e+f)/np.linalg.norm(e+f); ball(ax, D + bis*(R+3)/np.sin(half))
note(ax, "Object waits against\nthe canvas", D+bis*(R+3)/np.sin(half), (150, -232))
note(ax, "Gripper swings back\nand lets go here", P["G"]+[-14, 20], (420, 28), BLUE)
note(ax, "Slider", A+[-8, 6], (-75, 215))
note(ax, "Hinge", D, (225, -248), RED)
note(ax, "Rear", (-95, 20), (-95, 20), GREY); note(ax, "Front", (470, -215), (470, -215), GREY)
note(ax, f"Bar from hinge to slider: {P['s']:.0f}", (A+D)/2, (240, 150), RED)
ax.set_xlim(-130, 520); ax.set_ylim(-275, 250)

# ---------- 4 arms up
ax = panel([.50, .03, .49, .48], "4  Arms up: the object slides to the rear bucket", (.52, .505))
P = side(ax, UP, True); D, d, E = P["D"], P["d"], P["E"]
nup = np.array([-d[1], d[0]]); nup = nup if nup[1] > 0 else -nup
for s, g in ((62, True), (190, True), (330, False)): ball(ax, D+d*s+nup*12, ghost=g)
ax.annotate("", xy=D+d*300+nup*48, xytext=D+d*95+nup*48, arrowprops=dict(arrowstyle="-|>", color=RED, lw=2.4), zorder=15)
hx, hy = E[0], E[1]
ax.plot([hx-75, hx-62, hx+62, hx+62], [hy-15, hy-110, hy-110, hy-32], color=GREY, lw=4, zorder=3)
ax.text(hx, hy-128, "Rear bucket (position assumed)", ha="center", color=GREY, fontsize=11)
sl = np.degrees(np.arctan2(D[1]-A[1], D[0]-A[0]))
note(ax, f"Slope {sl:.0f}°", D+d*90, (170, 125), RED)
note(ax, f"Bar has slid {BAR-P['s']:.0f} past\nthe slider", A+(E-A)*.5, (-150, 205), RED)
note(ax, "Hinge", D, (262, 175), RED)
ax.set_xlim(-285, 395); ax.set_ylim(-75, 400)

fig.text(.03, .972, "Canvas slide and front bucket: concept sketch", fontsize=20, fontweight="bold", color=INK)
fig.text(.03, .008, "All sizes in mm. Arm length 300 is the real robot's; the other sizes are scaled from your drawing (138 between the upper and lower pins). Red = new part, blue = arms and gripper.", fontsize=10.5, color="#555")
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "arm_slide_sketch.png", dpi=125)
