"""Рисунки к прототипам второй части (ЕГЭ №21, 22, 25, 26) по мотивам сборника Демидовой 2027.
Условия, числа и рисунки свои. Результат — tools/redraw/preview/, файлы *_s — к решениям."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import (ACCENT, FILL, INK, LW, MUTED, WATER, Circle, Polygon, Rectangle, arrow, battery, canvas,  # noqa: E402
                 dim, diode, dot, finish, force, hatch_line, meter, out, resistor, term, txt, vessel, wire)
from style import ball, block, hatch, hatch_v  # noqa: E402

RED = "#dc2626"
GREEN = "#15803d"


def current(ax, x, y, toward, r=0.2):
    """Ток перпендикулярно рисунку: к нам — точка, от нас — крестик."""
    ax.add_patch(Circle((x, y), r, fc="white", ec=INK, lw=LW, zorder=6))
    if toward:
        ax.add_patch(Circle((x, y), r * 0.28, fc=INK, ec=INK, zorder=7))
    else:
        d = r * 0.707
        for s in (1, -1):
            ax.plot([x - d, x + d], [y - s * d, y + s * d], color=INK, lw=1.8, zorder=7)


def arc(ax, cx, cy, r, a0, a1, color=INK, lw=1.3, n=40):
    t = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    ax.plot([cx + r * math.cos(v) for v in t], [cy + r * math.sin(v) for v in t], color=color, lw=lw, zorder=4)


# ═════════════ №21: три провода, вид вдоль проводов ═════════════
def wires3(name, sol):
    fig, ax = canvas((4.8, 5.4) if sol else (4.6, 3.9))
    a, h = 3.0, 3.0 * math.sqrt(3) / 2
    P1, P2, P3 = (0, h), (a / 2, 0), (-a / 2, 0)
    for p, q in ((P1, P2), (P2, P3), (P3, P1)):
        wire(ax, p, q, color=MUTED, lw=1.3, ls=(0, (5, 4)))
    txt(ax, a / 4 + 0.28, h / 2, "a", style="italic")
    txt(ax, -a / 4 - 0.28, h / 2, "a", style="italic")
    txt(ax, 0, -0.3, "a", style="italic")
    current(ax, *P1, False)
    current(ax, *P2, True)
    current(ax, *P3, True)
    txt(ax, P2[0] + 0.45, -0.1, "2")
    txt(ax, P3[0] - 0.45, -0.1, "3")
    if sol:
        L = 1.25
        c, s = math.cos(math.radians(30)), 0.5
        force(ax, 0, h, -L * c, L * s, "$\\vec{B}_3$", lx=-0.1, ly=0.2, ha="right", color=ACCENT)
        force(ax, 0, h, -L * c, -L * s, "$\\vec{B}_2$", lx=-0.1, ly=-0.2, ha="right", color=ACCENT)
        force(ax, 0, h, -2 * L * c, 0, "$\\vec{B}$", lx=-0.12, ha="right", color=GREEN)
        wire(ax, (-L * c, h + L * s), (-2 * L * c, h), (-L * c, h - L * s), color=MUTED, lw=1, ls=(0, (3, 3)))
        force(ax, 0, h, 0, 1.5, "$\\vec{F}$", lx=0.15, color=RED)
        txt(ax, 0.45, h, "1")
    else:
        txt(ax, 0.45, h + 0.1, "1")
    finish(fig, ax, name)


wires3("t21_three_wires", False)
wires3("t21_three_wires_s", True)


# ═════════════ №21: маятник над заряженной пластиной ═════════════
def pend(name, sol):
    fig, ax = canvas((4.4, 4.2))
    hatch(ax, -0.8, 0.8, 3.3, down=False)
    wire(ax, (0, 3.3), (0, 1.5), lw=1.6)
    ball(ax, 0, 1.35, 0.17)
    ax.add_patch(Rectangle((-2.3, -0.5), 4.6, 0.36, fc=FILL, ec=INK, lw=LW, zorder=2))
    for i in range(8):
        txt(ax, -2.0 + i * 4 / 7, -0.33, "+", size=1)
    if sol:
        force(ax, 0, 1.35, 0, -1.15, "$m\\vec{g}$", lx=0.12, ly=0.12, color=INK)
        force(ax, 0.3, 1.35, 0, 0.6, "$\\vec{F}_{э}$", lx=0.14, ly=-0.05, color=RED)
        wire(ax, (0, 1.35), (0.3, 1.35), color=RED, lw=1.2, ls=(0, (2, 2)), z=2)
        force(ax, 0, 1.52, 0, 0.75, "$\\vec{T}$", lx=-0.16, ly=-0.05, ha="right", color=ACCENT)
        for x in (-1.7, 1.7):
            force(ax, x, 0.1, 0, 1.0, color=GREEN)
        txt(ax, 2.0, 0.75, "$\\vec{E}$", size=1)
    else:
        txt(ax, 0.38, 1.35, "q", style="italic", size=1)
    finish(fig, ax, name)


pend("t21_pendulum_plate", False)
pend("t21_pendulum_plate_s", True)


# ═════════════ №21: рамка с током у магнита, вид вдоль оси ═════════════
def frame(name, sol):
    fig, ax = canvas((6.6, 3.9 if sol else 2.9))
    ax.add_patch(Rectangle((-5.0, -0.5), 1.1, 1.0, fc="#93c5fd", ec=INK, lw=LW, zorder=3))
    ax.add_patch(Rectangle((-3.9, -0.5), 1.1, 1.0, fc="#fca5a5", ec=INK, lw=LW, zorder=3))
    txt(ax, -4.45, 0, "S", size=3)
    txt(ax, -3.35, 0, "N", size=3)
    wire(ax, (-1.3, 0), (1.3, 0), lw=3)
    current(ax, -1.3, 0, True)
    current(ax, 1.3, 0, False)
    dot(ax, 0, 0, r=0.1)
    if sol:
        force(ax, -1.3, 0.2, 0, 1.0, "$\\vec{F}_1$", lx=-0.12, ha="right", color=RED)
        force(ax, 1.3, -0.2, 0, -1.0, "$\\vec{F}_2$", lx=0.12, color=RED)
        for y in (1.75, -1.75):
            force(ax, -2.4, y, 1.1, 0, color=GREEN, lw=1.8)
        txt(ax, -1.0, 1.75, "$\\vec{B}$", size=1)
        txt(ax, -1.0, -1.75, "$\\vec{B}$", size=1)
        arc(ax, 0, 0, 0.75, 155, 110, lw=1.6)
        t = math.radians(110)
        arrow(ax, (0.75 * math.cos(t) - 0.06, 0.75 * math.sin(t) - 0.02), (0.75 * math.cos(t) + 0.14, 0.75 * math.sin(t) + 0.045))
        txt(ax, 0.1, -0.35, "O", style="italic")
        wire(ax, (3.6, 1.1), (3.6, -1.1), lw=3)
        current(ax, 3.6, 1.1, True)
        current(ax, 3.6, -1.1, False)
        dot(ax, 3.6, 0, r=0.1)
        txt(ax, 3.9, 0, "O", style="italic")
        force(ax, 3.6, 1.3, 0, 0.75, "$\\vec{F}_1$", lx=0.12, color=RED)
        force(ax, 3.6, -1.3, 0, -0.75, "$\\vec{F}_2$", lx=0.12, color=RED)
        arrow(ax, (2.0, 0), (2.9, 0), color=MUTED, lw=2)
    else:
        txt(ax, 0, 0.35, "O", style="italic")
        txt(ax, -1.3, 0.5, "1")
        txt(ax, 1.3, 0.5, "2")
    finish(fig, ax, name)


frame("t21_frame_magnet", False)
frame("t21_frame_magnet_s", True)


# ═════════════ №21: линза и плоскопараллельная пластина ═════════════
def lens(name, sol):
    fig, ax = canvas((7.6, 4.3))
    F, x1, x2, k, n = 3.0, -2.1, -1.1, 0.36, 1.5
    wire(ax, (-4.3, 0), (3.9, 0), lw=1.3)
    arrow(ax, (0, 0), (0, 2.1), lw=2, ms=18)
    arrow(ax, (0, 0), (0, -2.1), lw=2, ms=18)
    for x in (-F, F):
        dot(ax, x, 0, r=0.06)
        txt(ax, x, -0.28, "F", style="italic")
    ax.add_patch(Rectangle((x1, -1.9), x2 - x1, 3.8, fc="#bae6fd", ec=INK, lw=1.4, ls="-" if sol else (0, (5, 3)), alpha=0.75, zorder=1))
    txt(ax, (x1 + x2) / 2, 1.62, "n", style="italic", size=1)
    k2 = math.tan(math.asin(math.sin(math.atan(k)) / n))
    S = (F, k * F)
    for c in (0.0, -1.05) if not sol else (0.0, -1.15):
        x0 = -4.1
        if not sol:
            wire(ax, (x0, c + k * x0), (0, c), color=ACCENT, lw=2)
            arrow(ax, (-0.95, c - 0.95 * k), (-0.6, c - 0.6 * k), color=ACCENT, lw=2)
            continue
        ya = c + k * x1
        yb = ya + k2 * (x2 - x1)
        y0 = yb - k * x2
        wire(ax, (x0, c + k * x0), (x1, ya), (x2, yb), (0, y0), S, color=ACCENT, lw=2, z=3)
        wire(ax, (x1, ya), (0, c), S, color=RED, lw=1.5, ls=(0, (5, 4)), z=2)
        arrow(ax, (-3.2, c - 3.2 * k), (-2.9, c - 2.9 * k), color=ACCENT, lw=2)
    if sol:
        wire(ax, (F, -1.7), (F, 1.9), color=MUTED, lw=1.2, ls=(0, (4, 3)))
        dot(ax, *S, r=0.08)
        txt(ax, S[0] + 0.32, S[1] + 0.08, "S′", size=1)
    finish(fig, ax, name)


lens("t21_lens_plate", False)
lens("t21_lens_plate_s", True)


# ═════════════ №21: три диода, три резистора, амперметр ═════════════
def dterm(ax, x, name, side, sign):
    term(ax, x, 0)
    txt(ax, x, -0.42, name, style="italic")
    txt(ax, x, 0.38, sign, size=2)


fig, ax = canvas((7.4, 3.5))
T, D = 1.1, -1.1
wire(ax, (-3.9, 0), (-3.0, 0), (-3.0, T), (3.0, T), (3.0, 0), (3.9, 0))
wire(ax, (-3.0, 0), (-3.0, D), (3.0, D), (3.0, 0))
wire(ax, (0, T), (0, D))
diode(ax, -1.6, T, "right", s=0.42)
diode(ax, 0.75, T, "right", s=0.42)
resistor(ax, 2.0, T, w=1.0)
diode(ax, 0, 0, "down", s=0.42)
resistor(ax, -1.6, D, w=1.0)
resistor(ax, 1.0, D, w=1.0)
meter(ax, 2.3, D, "A")
for p in ((-3.0, 0), (3.0, 0), (0, T), (0, D)):
    dot(ax, *p)
dterm(ax, -3.9, "B", -1, "–")
dterm(ax, 3.9, "C", 1, "+")
finish(fig, ax, "t21_three_diodes")

fig, ax = canvas((7.4, 4.3))
y = 1.3
wire(ax, (-3.9, y), (3.9, y))
resistor(ax, -1.6, y, w=1.0)
resistor(ax, 0.9, y, w=1.0)
meter(ax, 2.3, y, "A")
for x, nm, s in ((-3.9, "B", "–"), (3.9, "C", "+")):
    term(ax, x, y)
    txt(ax, x, y - 0.4, nm, style="italic")
    txt(ax, x, y + 0.38, s, size=2)
txt(ax, -5.0, y, "а)")
y = -1.3
wire(ax, (-3.9, y), (-1.6, y), (-1.6, y + 0.65), (3.0, y + 0.65), (3.0, y), (3.9, y))
wire(ax, (-1.6, y), (-1.6, y - 0.65), (3.0, y - 0.65), (3.0, y))
resistor(ax, 0.7, y + 0.65, w=1.0)
resistor(ax, 0.2, y - 0.65, w=1.0)
meter(ax, 1.7, y - 0.65, "A")
dot(ax, -1.6, y)
dot(ax, 3.0, y)
for x, nm, s in ((-3.9, "B", "+"), (3.9, "C", "–")):
    term(ax, x, y)
    txt(ax, x, y - 0.4, nm, style="italic")
    txt(ax, x, y + 0.38, s, size=2)
txt(ax, -5.0, y, "б)")
finish(fig, ax, "t21_three_diodes_s")


# ═════════════ №22: груз, блок и пружина в жидкости ═════════════
fig, ax = canvas((3.6, 5.2))
vessel(ax, -1.5, 1.5, 0, 5.0, 4.5)
ax.add_patch(Rectangle((-0.45, 4.05), 0.9, 0.14, fc=MUTED, ec=INK, lw=1.4, zorder=3))
wire(ax, (0, 4.05), (0, 3.45), lw=2)
ax.add_patch(Circle((0, 3.45), 0.55, fc="white", ec=INK, lw=LW, zorder=4))
dot(ax, 0, 3.45, r=0.06)
wire(ax, (-0.55, 3.45), (-0.55, 2.3), lw=1.6, z=5)
block(ax, -0.85, 1.5, 0.6, 0.8, "m")
wire(ax, (0.55, 3.45), (0.55, 2.1), lw=1.6, z=5)
pts = [(0.55, 2.1), (0.55, 1.95)]
for i in range(14):
    pts.append((0.55 + (0.2 if i % 2 == 0 else -0.2), 1.95 - 1.75 * (i + 0.5) / 14))
pts += [(0.55, 0.2), (0.55, 0)]
wire(ax, *pts, lw=1.7, z=4)
txt(ax, 0.98, 1.1, "k", style="italic", size=1)
finish(fig, ax, "t22_pulley_spring_liquid")


# ═════════════ №25: стержень с током на наклонной, вид сбоку ═════════════
def incl(name, sol):
    fig, ax = canvas((5.8, 4.2 if not sol else 5.0))
    al = math.atan2(0.6, 0.8)
    c, s = math.cos(al), math.sin(al)
    X = 4.8
    ax.add_patch(Polygon([(0, 0), (X, 0), (X, X * s / c)], fc="#f1f5f9", ec=INK, lw=LW, zorder=1, joinstyle="round"))
    arc(ax, 0, 0, 0.9, 0, math.degrees(al))
    txt(ax, 1.2, 0.38, "α", style="italic")
    px, py = 2.5 * c, 2.5 * s
    w = 0.56
    block(ax, px, py, w, w, angle=math.degrees(al))
    cx, cy = px + w / 2 * c - w / 2 * s, py + w / 2 * s + w / 2 * c
    current(ax, cx, cy, False, r=0.17)
    force(ax, 0.3, 1.9, 0, 1.2, "$\\vec{B}$", lx=0.12, ly=-0.1, color=GREEN)
    if sol:
        force(ax, cx, cy, 1.7, 0, "$\\vec{F}_A$", lx=0.1, color=RED)
        force(ax, cx, cy, 0, -1.55, "$m\\vec{g}$", lx=0.12, ly=0.05, color=INK)
        force(ax, cx, cy, -1.7 * s, 1.7 * c, "$\\vec{N}$", lx=-0.12, ha="right", color=ACCENT)
        ox, oy = 3.6, 3.7
        arrow(ax, (ox, oy), (ox + 1.0 * c, oy + 1.0 * s), color=MUTED)
        arrow(ax, (ox, oy), (ox - 1.0 * s, oy + 1.0 * c), color=MUTED)
        txt(ax, ox + 1.0 * c + 0.2, oy + 1.0 * s, "x", style="italic")
        txt(ax, ox - 1.0 * s - 0.2, oy + 1.0 * c + 0.05, "y", style="italic")
    else:
        sx, sy = cx - 0.75 * s, cy + 0.75 * c
        force(ax, sx, sy, 1.1 * c, 1.1 * s, "$\\vec{a}$", lx=0.1, ly=0.1)
    finish(fig, ax, name)


incl("t25_rod_incline_current", False)
incl("t25_rod_incline_current_s", True)

# ═════════════ №25: заряженный шарик на нити в горизонтальном поле ═════════════
fig, ax = canvas((4.8, 4.4))
hatch(ax, -0.9, 0.9, 0, down=False)
L, al = 3.0, math.radians(60)
wire(ax, (0, 0), (0, -L), lw=1.4, ls=(0, (5, 4)), color=MUTED)
ax.add_patch(Circle((0, -L), 0.16, fc="white", ec=MUTED, lw=1.5, ls=(0, (3, 2)), zorder=3))
bx, by = L * math.sin(al), -L * math.cos(al)
wire(ax, (0, 0), (bx, by), lw=1.7)
ball(ax, bx, by, 0.17)
arc(ax, 0, 0, 0.8, -90, -30)
txt(ax, 0.55, -0.95, "α", style="italic")
txt(ax, 1.5, -0.55, "l", style="italic", size=1)
txt(ax, bx + 0.25, by - 0.42, "q, m", style="italic")
force(ax, 1.5, -2.9, 1.3, 0, "$\\vec{E}$", lx=0.1, color=GREEN)
force(ax, -1.2, -1.0, 0, -1.0, "$\\vec{g}$", lx=-0.12, ha="right", color=INK)
finish(fig, ax, "t25_ball_thread_E")

# ═════════════ №25: заряд на нити в магнитном поле ═════════════
fig, ax = canvas((4.6, 4.8))
for x in (-1.1, 1.1):
    for y in (1.0, 0.0, -1.0):
        d = 0.1
        for s in (1, -1):
            ax.plot([x - d, x + d], [y - s * d, y + s * d], color=GREEN, lw=1.8, zorder=2)
txt(ax, 1.5, 0.95, "$\\vec{B}$", size=1)
t = [2 * math.pi * i / 120 for i in range(121)]
ax.plot([2.0 * math.sin(v) for v in t], [2.0 * math.cos(v) for v in t], color=MUTED, lw=1.2, ls=(0, (5, 4)), zorder=1)
dot(ax, 0, 0)
txt(ax, -0.25, 0.15, "O", style="italic")
wire(ax, (0, 0), (0, -2.0), lw=1.7)
txt(ax, -0.25, -0.95, "L", style="italic")
ball(ax, 0, -2.0, 0.17)
txt(ax, -0.45, -2.3, "m, q", style="italic", ha="right")
force(ax, 0.17, -2.0, 1.2, 0, "$\\vec{v}_0$", lx=0.1)
finish(fig, ax, "t25_charge_thread_B")

# ═════════════ №25: источник, ключ, вольтметр, амперметр, 4 резистора ═════════════
fig, ax = canvas((6.6, 5.0))
xl, xr, yt = -3.0, 3.0, 2.0
wire(ax, (xl, -1.0), (xl, yt), (-1.3 - 0.09, yt))
wire(ax, (-1.3 + 0.09, yt), (0.9, yt))
battery(ax, -1.3, yt, plus="right")
txt(ax, -1.3, yt + 0.62, "$\\mathcal{E}, r$")
wire(ax, (0.9, yt), (1.75, yt + 0.5), lw=LW)
wire(ax, (1.9, yt), (xr, yt), (xr, 0.0))
dot(ax, 0.9, yt)
dot(ax, 1.9, yt)
txt(ax, 1.45, yt - 0.33, "К")
wire(ax, (-2.3, yt), (-2.3, 1.0), (-0.3, 1.0), (-0.3, yt))
meter(ax, -1.3, 1.0, "V")
dot(ax, -2.3, yt)
dot(ax, -0.3, yt)
wire(ax, (xl, 0), (0.6, 0), (0.6, -1.0), (xl, -1.0))
wire(ax, (0.6, 0), (xr, 0), (xr, -1.0), (1.2, -1.0), (1.2, 0))
for p in ((xl, 0), (0.6, 0), (1.2, 0), (xr, 0)):
    dot(ax, *p)
resistor(ax, -2.0, 0, w=1.2, h=0.46)
meter(ax, -0.5, 0, "A")
resistor(ax, -1.3, -1.0, w=1.2, h=0.46)
resistor(ax, 2.1, 0, w=1.2, h=0.46)
resistor(ax, 2.1, -1.0, w=1.2, h=0.46)
for x, y, s in ((-2.0, 0, "6 Ом"), (-1.3, -1.0, "3 Ом"), (2.1, 0, "4 Ом"), (2.1, -1.0, "12 Ом")):
    txt(ax, x, y, s, size=-3)
finish(fig, ax, "t25_VA_four_resistors")

# ═════════════ №25: два стержня на рельсах, вид сверху ═════════════
fig, ax = canvas((6.4, 3.4))
for y in (0, 2.0):
    wire(ax, (0, y), (5.2, y), lw=2.6)
for x, n in ((1.4, "2"), (3.6, "1")):
    ax.add_patch(Rectangle((x - 0.1, -0.25), 0.2, 2.5, fc=FILL, ec=INK, lw=1.6, zorder=4))
    txt(ax, x, 2.55, n)
for x in (0.5, 2.5, 4.7):
    for y in (0.5, 1.5):
        ax.add_patch(Circle((x, y), 0.13, fc="white", ec=GREEN, lw=1.5, zorder=2))
        ax.add_patch(Circle((x, y), 0.035, fc=GREEN, ec=GREEN, zorder=3))
txt(ax, 2.85, 1.02, "$\\vec{B}$", size=1)
force(ax, 3.7, 1.0, 1.7, 0, "$\\vec{F}$", lx=0.1, color=RED)
dim(ax, (-0.35, 0), (-0.35, 2.0), "l", off=(-0.2, 0), ha="right", va="center")
finish(fig, ax, "t25_two_rods_rails")


# ═════════════ №26: тележка, нить, груз ═════════════
def cart(ax, oy, sol=None):
    hatch(ax, 0, 5.2, oy, down=True)
    wire(ax, (5.2, oy), (5.2, oy - 0.5))
    cy = oy + 0.62
    for x in (1.75, 2.65):
        ax.add_patch(Circle((x, oy + 0.17), 0.17, fc="white", ec=INK, lw=LW, zorder=4))
    block(ax, 1.4, oy + 0.34, 1.6, 0.56, "M")
    R = 0.28
    px, py = 5.55, cy - R
    wire(ax, (5.2, oy), (px, py), lw=3, color=MUTED)
    wire(ax, (3.0, cy), (px, cy), lw=1.6)
    ax.add_patch(Circle((px, py), R, fc="white", ec=INK, lw=LW, zorder=4))
    dot(ax, px, py, r=0.05)
    gy = oy - 1.6
    wire(ax, (px + R, py), (px + R, gy), lw=1.6, z=5)
    block(ax, px + R - 0.28, gy - 0.5, 0.56, 0.5, "m")
    return cy, px + R, gy


fig, ax = canvas((6.4, 3.4))
cart(ax, 0)
finish(fig, ax, "t26_cart_push")

fig, ax = canvas((6.6, 8.2))
for k, oy in enumerate((0, -5.0)):
    cy, gx, gy = cart(ax, oy)
    txt(ax, -0.5, oy + 2.0, "а)" if k == 0 else "б)")
    force(ax, 2.2, oy + 0.9, 0, 0.75, "$\\vec{N}$", lx=0.12, color=ACCENT)
    force(ax, 2.2, oy + 0.34, 0, -1.25, "$M\\vec{g}$", lx=0.12, color=INK)
    force(ax, 3.0, cy, 0.95, 0, color=ACCENT)
    txt(ax, 3.75, cy + 0.3, "$\\vec{T}_1$", size=1)
    if k == 0:
        force(ax, 3.0, oy + 0.42, 0.75, 0, "$\\vec{F}_c$", lx=0.08, ly=-0.1, color=RED)
        force(ax, 0.6, oy + 1.6, -0.9, 0, color=GREEN, lw=1.8)
        txt(ax, 0.9, oy + 1.6, "$\\vec{v}$", size=1)
        force(ax, 3.6, oy + 1.6, 0.9, 0, "$\\vec{a}$", lx=0.1, color=GREEN, lw=1.8)
    else:
        force(ax, 1.4, oy + 0.42, -0.95, 0, "$\\vec{F}_c$", lx=-0.08, ha="right", color=RED)
        force(ax, 3.3, oy + 1.6, 0.9, 0, "$\\vec{v}$", lx=0.1, color=GREEN, lw=1.8)
        txt(ax, 5.4, oy + 1.6, "$a = 0$")
    force(ax, gx, gy, 0, 0.9, "$\\vec{T}_2$", lx=0.12, color=ACCENT)
    force(ax, gx, gy - 0.5, 0, -0.9, "$m\\vec{g}$", lx=0.12, color=INK)
finish(fig, ax, "t26_cart_push_s")


# ═════════════ №26: стержень на двух опорах ═════════════
def rod(name, sol):
    fig, ax = canvas((7.4, 2.5 if not sol else 4.2))
    k = 5.5                                       # 1 м = 5,5 единиц
    L, ac, ad = 1.2 * k, 0.3 * k, 0.9 * k
    ax.add_patch(Rectangle((0, 0), L, 0.14, fc="#e2e8f0", ec=INK, lw=1.6, zorder=3))
    ax.add_patch(Circle((0, 0.07), 0.24, fc=MUTED, ec=INK, lw=LW, zorder=4))
    ax.add_patch(Circle((L, 0.07), 0.3, fc=MUTED, ec=INK, lw=LW, zorder=4))
    for x, n in ((ac, "C"), (ad, "D")):
        ax.add_patch(Polygon([(x, 0), (x - 0.28, -0.8), (x + 0.28, -0.8)], fc="white", ec=INK, lw=LW, zorder=2, joinstyle="round"))
        txt(ax, x + 0.45, -0.4, n, style="italic")
    hatch(ax, -0.4, L + 0.4, -0.8)
    if sol:
        force(ax, ac, 0, 0, 0.9, "$\\vec{N}_1$", lx=0.12, color=ACCENT)
        force(ax, ad, 0, 0, 2.1, "$\\vec{N}_2$", lx=0.12, color=ACCENT)
        force(ax, 0, 0.07, 0, -1.6, "$m_1\\vec{g}$", lx=0.12, color=RED)
        force(ax, L, 0.07, 0, -2.1, "$m_2\\vec{g}$", lx=-0.12, ha="right", color=RED)
        txt(ax, -0.1, 0.6, "A", style="italic")
        txt(ax, L + 0.1, 0.62, "B", style="italic")
    else:
        txt(ax, 0, 0.62, "A", style="italic")
        txt(ax, L, 0.68, "B", style="italic")
        txt(ax, -0.62, 0.07, "$m_1$")
        txt(ax, L + 0.68, 0.07, "$m_2$")
    finish(fig, ax, name)


rod("t26_rod_two_supports", False)
rod("t26_rod_two_supports_s", True)


# ═════════════ №26: брусок на доске, нить через блок на стене, тянут брусок ═════════════
fig, ax = canvas((6.4, 2.9))
hatch_v(ax, 0, 0, 2.3)
hatch(ax, 0, 6.2, 0)
ax.add_patch(Rectangle((2.3, 0), 3.0, 0.7, fc="#e2e8f0", ec=INK, lw=LW, zorder=3))
txt(ax, 3.9, 0.35, "M", style="italic", size=1)
block(ax, 2.3, 0.7, 0.75, 0.62, "m")
R = 0.33
ym = (0.35 + 1.01) / 2
wire(ax, (0, ym), (0.75, ym), lw=3, color=MUTED)
ax.add_patch(Circle((0.75, ym), R, fc="white", ec=INK, lw=LW, zorder=4))
dot(ax, 0.75, ym, r=0.05)
wire(ax, (0.75, ym + R), (2.3, ym + R), lw=1.6)
wire(ax, (0.75, ym - R), (2.3, ym - R), lw=1.6)
force(ax, 3.05, 1.01, 1.3, 0, "$\\vec{F}$", lx=0.1, color=RED)
dim(ax, (2.3, -0.5), (5.3, -0.5), "L", off=(0, -0.12), va="top")
finish(fig, ax, "t26_pull_block_board")

fig, ax = canvas((6.6, 5.4))
ox = 1.6
# брусок
block(ax, ox, 2.6, 1.2, 0.8, "m")
force(ax, ox + 1.2, 3.1, 1.9, 0, "$\\vec{F}$", lx=0.1, color=RED)
force(ax, ox, 3.1, -1.0, 0, "$\\vec{T}_1$", lx=-0.1, ha="right", color=ACCENT)
force(ax, ox, 2.7, -0.6, 0, "$\\vec{F}_1$", lx=-0.1, ly=-0.05, ha="right", color=GREEN)
force(ax, ox + 0.6, 3.4, 0, 0.8, "$\\vec{N}_1$", lx=0.12, color=ACCENT)
force(ax, ox + 0.6, 2.6, 0, -0.8, "$m\\vec{g}$", lx=0.12, color=INK)
force(ax, 5.1, 3.9, 0.8, 0, "$\\vec{a}_1$", lx=0.1, color=MUTED, lw=1.8)
# доска
ax.add_patch(Rectangle((ox, -0.4), 3.2, 0.7, fc="#e2e8f0", ec=INK, lw=LW, zorder=3))
txt(ax, ox + 2.3, -0.05, "M", style="italic", size=1)
force(ax, ox, -0.05, -1.0, 0, "$\\vec{T}_2$", lx=-0.1, ha="right", color=ACCENT)
force(ax, ox + 3.2, 0.2, 0.6, 0, "$\\vec{F}_2$", lx=0.1, color=GREEN)
force(ax, ox + 2.9, 0.3, 0, 1.15, "$\\vec{N}_2$", lx=0.12, color=ACCENT)
force(ax, ox + 1.6, -0.4, 0, -1.1, "$M\\vec{g}$", lx=0.12, color=INK)
force(ax, ox + 0.5, 1.0, 0, -0.7, "$\\vec{P}$", lx=0.12, ly=0.5, color=INK)
force(ax, 0.9, -1.1, -0.8, 0, "$\\vec{a}_2$", lx=-0.1, ha="right", color=MUTED, lw=1.8)
finish(fig, ax, "t26_pull_block_board_s")
