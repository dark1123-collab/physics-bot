"""Рисунки авторских вариантов nicholas_physics (questions/probnik_only/nicholas_2027_0N.py).
Имя: nv<вариант>_<номер>, с _s — к решению. Результат — tools/redraw/preview/."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import (ACCENT, FILL, FONT, INK, LW, MUTED, OIL, WATER, Arc, Circle, Polygon, Rectangle, arrow, battery, canvas, diode,  # noqa: E402
                 cap, coil, dim, dot, finish, force, hatch_line, lamp, meter, out, resistor, save, txt, wire)
from style import Plot, _arc_scale, barometer, hatch, spring  # noqa: E402

RED, GREEN = "#dc2626", "#15803d"


def rng(a, b, s):
    return [round(a + i * s, 6) for i in range(round((b - a) / s) + 1)]


def com(v):
    return f"{v:g}".replace(".", ",").replace("-", "−")


def plot(name, xl, yl, xr, yr, xs, ys, lines, size=(6.4, 4.4), xlab=None, ylab=None, arrows=False, extra=None, yneg=None):
    """Обычный график по клеткам: xr/yr — (от, до, шаг сетки), xs/ys — подписанные деления."""
    p = Plot((xr[0], xr[1]), (yr[0], yr[1]), size=size, grid_x=rng(*xr) if xr[2] else (), grid_y=rng(*yr) if yr[2] else (), aspect="auto")
    p.axes(xl, yl, yneg=yneg)
    p.xticks(xs, xlab or [com(v) for v in xs])
    p.yticks(ys, ylab or [com(v) for v in ys])
    for ln in lines:
        p.line(ln)
        if arrows:
            for a, b in zip(ln, ln[1:]):
                p.arrow_mid(a, b)
    if extra:
        extra(p)
    p.finish(out(name))


def arc(ax, cx, cy, r, a0, a1, color=INK, lw=1.3, n=60, **kw):
    t = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    ax.plot([cx + r * math.cos(v) for v in t], [cy + r * math.sin(v) for v in t], color=color, lw=lw, **kw)


def it(ax, x, y, s, **kw):
    txt(ax, x, y, s, style="italic", **kw)


# ═════════════ Вариант 1 ═════════════
plot("nv1_01", "t, с", "υₓ, м/с", (0, 10, 1), (-4, 8, 2), [2, 4, 6, 8, 10], [-4, -2, 2, 4, 6],
     [[(0, 6), (4, 6), (8, -2), (10, -2)]], yneg=-4)
plot("nv1_02", "Δx, см", "F, Н", (0, 6, 1), (0, 15, 2.5), [1, 2, 3, 4, 5], [5, 10], [[(0, 0), (5.6, 14)]])
plot("nv1_08", "Q, кДж", "T", (0, 90, 10), (0, 5, 1), [10, 20, 30, 40, 50, 60, 70, 80], [],
     [[(0, 1), (20, 3), (70, 3), (88, 4.6)]])
plot("nv1_09", "τ, мин", "t, °C", (0, 10, 1), (0, 120, 20), rng(1, 9, 1), rng(20, 100, 20),
     [[(0, 20), (2, 80), (7, 80), (9, 110)]])


def beaker(ax, x, level):
    w, h = 1.3, 6.0
    ax.add_patch(Rectangle((x, 0), w, h * level / 100, fc="#bfdbfe", ec="none", zorder=1))
    wire(ax, (x - 0.12, h + 0.35), (x, h + 0.2), (x, 0), (x + w, 0), (x + w, h + 0.35), lw=2.2)
    wire(ax, (x - 0.3, 0), (x + w + 0.3, 0), lw=3.2)
    wire(ax, (x, h * level / 100), (x + w, h * level / 100), color=ACCENT, lw=2.2, z=3)
    for v in range(0, 101, 5):
        y = h * v / 100
        L = 0.55 if v % 20 == 0 else 0.3
        wire(ax, (x + w - L, y), (x + w, y), lw=1.3 if v % 20 == 0 else 1.0, z=4)
        if v % 20 == 0 and v:
            txt(ax, x + w + 0.12, y, str(v), ha="left", size=-1)
    txt(ax, x + w + 0.12, h + 0.45, "мл", ha="left", size=-1)


fig, ax = canvas((5.6, 6.6))
beaker(ax, 0, 50)
beaker(ax, 3.3, 85)
cx, cy = 3.72, 0.62
ax.add_patch(Polygon([(cx - 0.3, cy - 0.45), (cx + 0.25, cy - 0.5), (cx + 0.42, cy), (cx + 0.15, cy + 0.5), (cx - 0.25, cy + 0.42), (cx - 0.38, cy)],
                     fc="#94a3b8", ec=INK, lw=1.5, zorder=5))
wire(ax, (cx, cy + 0.46), (cx, 7.1), lw=1.3, z=5)
finish(fig, ax, "nv1_19")


fig, ax = canvas((7.2, 4.4))
wire(ax, (0, 0), (0, 1.41))
battery(ax, 0, 1.5, vertical=True, plus="top")
wire(ax, (0, 1.59), (0, 3), (5.6, 3))
it(ax, -0.5, 1.5, "$\\mathcal{E},\\ r$", ha="right")
wire(ax, (0, 0), (5.6, 0))
wire(ax, (1.3, 0), (1.3, 3))
meter(ax, 1.3, 1.5, "V")
meter(ax, 2.5, 3, "A")
wire(ax, (3.8, 0), (3.8, 3))
resistor(ax, 3.8, 1.5, vertical=True)
it(ax, 3.45, 1.5, "$R_1$", ha="right")
wire(ax, (5.6, 0), (5.6, 3))
diode(ax, 5.6, 2.25, "up")
resistor(ax, 5.6, 0.95, vertical=True)
it(ax, 5.95, 0.95, "$R_2$", ha="left")
for p in ((1.3, 0), (1.3, 3), (3.8, 0), (3.8, 3)):
    dot(ax, *p)
finish(fig, ax, "nv1_21_diode")

fig, ax = canvas((6.6, 3.6))
for y in (0, 2.4):
    wire(ax, (0, y), (6.4, y), lw=3)
wire(ax, (0, 0), (0, 2.4))
resistor(ax, 0, 1.2, vertical=True)
it(ax, -0.5, 1.2, "R")
wire(ax, (3.9, -0.12), (3.9, 2.52), lw=5, color=ACCENT, z=4)
for x in (1.2, 2.5, 5.5):
    for y in (0.55, 1.95):
        for s in (1, -1):
            ax.plot([x - 0.11, x + 0.11], [y - s * 0.11, y + s * 0.11], color=MUTED, lw=1.8)
txt(ax, 1.62, 1.95, "$\\vec{B}$", size=3)
force(ax, 3.9, 1.2, 1.2, 0, "$\\vec{F}$", lx=-0.45, ly=0.36, color=RED)
dim(ax, (6.0, 0.06), (6.0, 2.34), "l", off=(0.2, 0), ha="left", va="center")
finish(fig, ax, "nv1_25")

fig, ax = canvas((7.6, 4.0))
ax.add_patch(Rectangle((0, 2.05), 5.2, 0.2, fc="#d6a56c", ec=INK, lw=LW))
for x in (0.35, 4.65):
    ax.add_patch(Rectangle((x, 0), 0.2, 2.05, fc="#d6a56c", ec=INK, lw=1.4))
hatch_line(ax, -0.3, 0, 8.2, 0, side=-1)
ax.add_patch(Rectangle((2.1, 2.25), 0.8, 0.55, fc=FILL, ec=INK, lw=LW))
ax.add_patch(Polygon([(0.75, 2.46), (1.0, 2.46), (1.16, 2.52), (1.0, 2.58), (0.75, 2.58)], fc="#b45309", ec=INK, lw=1.0))
arrow(ax, (0.85, 2.85), (1.75, 2.85), color=RED, lw=2.2)
txt(ax, 1.3, 3.18, "$\\vec{\\upsilon}_0$", size=1)
dim(ax, (2.5, 3.05), (5.2, 3.05), "L", off=(0, 0.1))
wire(ax, (5.2, 2.3), (5.2, 3.3), color=MUTED, lw=1, ls=(0, (4, 3)))
dim(ax, (-0.05, 0.05), (-0.05, 2.25), "h", off=(-0.15, 0), ha="right", va="center")
t = [i / 30 for i in range(31)]
ax.plot([5.45 + 2.2 * v for v in t], [2.5 - 2.25 * v * v for v in t], color=ACCENT, lw=1.6, ls=(0, (5, 4)))
wire(ax, (5.2, 0), (5.2, 0.5), color=MUTED, lw=1, ls=(0, (4, 3)))
dim(ax, (5.2, 0.38), (7.65, 0.38), "s", off=(-0.3, 0.06))
finish(fig, ax, "nv1_26")

fig, ax = canvas((6.0, 4.2))
hatch_line(ax, -2.4, 0, 3.2, 0, side=-1)
ax.add_patch(Rectangle((-0.8, 0), 1.6, 1.0, fc=FILL, ec=INK, lw=LW))
force(ax, 0.8, 0.5, 1.44, 1.08, "$\\vec{F}$", lx=0.05, ly=0.2, color=RED)
wire(ax, (0.8, 0.5), (2.5, 0.5), color=MUTED, lw=1.2, ls=(0, (4, 3)))
arc(ax, 0.8, 0.5, 0.75, 0, 36.87)
it(ax, 1.75, 0.76, "α")
force(ax, 0, 0.5, 0, -1.7, "$m\\vec{g}$", lx=0.12, ly=0.12)
force(ax, -0.25, 0.05, 0, 1.75, "$\\vec{N}$", lx=-0.12, ha="right", color=GREEN)
force(ax, -0.8, 0.06, -1.15, 0, "$\\vec{F}_{тр}$", lx=0.1, ly=0.36, ha="center", color=ACCENT)
arrow(ax, (-2.3, 1.6), (-1.5, 1.6), color=MUTED)
arrow(ax, (-2.3, 1.6), (-2.3, 2.4), color=MUTED)
it(ax, -1.4, 1.6, "x", ha="left", color=MUTED)
it(ax, -2.3, 2.55, "y", color=MUTED)
finish(fig, ax, "nv1_22_s")

# ═════════════ Вариант 2 ═════════════
plot("nv2_01", "t, с", "υ, м/с", (0, 9, 1), (0, 8, 1), rng(1, 8, 1), [2, 4, 6], [[(0, 0), (2, 6), (6, 6), (8, 0)]])

fig, ax = canvas((6.4, 3.4))
wire(ax, (-3.8, 0), (3.8, 0), lw=5, color="#64748b")
for x in range(-3, 4):
    wire(ax, (x * 1.1, -0.1), (x * 1.1, 0.14), lw=1.4, z=3)
ax.add_patch(Polygon([(0, -0.06), (-0.35, -0.9), (0.35, -0.9)], fc=FILL, ec=INK, lw=LW, zorder=3))
hatch_line(ax, -0.8, -0.9, 0.8, -0.9, side=-1)
for x, w, h, lab in ((-3.3, 0.7, 0.6, "0,6 кг"), (2.2, 0.8, 0.75, "?")):
    wire(ax, (x, 0), (x, -0.8), lw=1.4)
    ax.add_patch(Rectangle((x - w / 2, -0.8 - h), w, h, fc=ACCENT if x < 0 else OIL, ec=INK, lw=LW, zorder=3))
    txt(ax, x, -0.8 - h - 0.12 if x < 0 else -0.8 - h / 2, lab, va="top" if x < 0 else "center", size=0)
finish(fig, ax, "nv2_04")


def g(p):
    p.line([(0, 0), (100, 1.5)], dashed=True)
    p.point(200, 3)


plot("nv2_07", "T, К", "V, л", (0, 400, 100), (0, 6, 1), [100, 200, 300], [1, 2, 3, 4, 5], [[(100, 1.5), (300, 4.5)]], extra=g)


def g(p):
    for x, y, n, dx, dy, ha in ((1, 1, "1", -0.06, 0.1, "right"), (1, 3, "2", -0.06, 0.08, "right"), (2, 3, "3", 0.06, 0.06, "left"), (2, 1, "4", 0.06, 0.06, "left")):
        p.guide(x, y)
        p.point(x, y, n, dx=dx, dy=dy, ha=ha)


plot("nv2_09", "V", "p", (0, 2.6, 0), (0, 3.5, 0), [1, 2], [1, 3], [[(1, 1), (1, 3), (2, 3), (2, 1), (1, 1)]],
     size=(5.4, 4.8), xlab=["V₀", "2V₀"], ylab=["p₀", "3p₀"], arrows=True, extra=g)

fig, ax = canvas((6.0, 2.8))
wire(ax, (0, 0), (2.6, 0))
wire(ax, (4.6, 0), (5.4, 0))
wire(ax, (2.6, 0), (2.6, 0.8), (4.6, 0.8), (4.6, 0))
wire(ax, (2.6, 0), (2.6, -0.8), (4.6, -0.8), (4.6, 0))
for x, y, n in ((1.3, 0, "R₁"), (3.6, 0.8, "R₂"), (3.6, -0.8, "R₃")):
    resistor(ax, x, y)
    it(ax, x, y + 0.48, {"R₁": "$R_1$", "R₂": "$R_2$", "R₃": "$R_3$"}[n])
for x, n in ((0, "A"), (5.4, "B")):
    ax.add_patch(Circle((x, 0), 0.09, fc="white", ec=INK, lw=1.8, zorder=6))
    it(ax, x, 0.32, n)
for x in (2.6, 4.6):
    dot(ax, x, 0)
finish(fig, ax, "nv2_11")

plot("nv2_14", "t, с", "Φ, мВб", (0, 9, 1), (0, 10, 2), rng(1, 8, 1), [2, 4, 6, 8], [[(0, 0), (2, 8), (4, 8), (8, 0)]])

fig, ax = canvas((5.0, 4.4))
lv = [0, 1.75, 2.75, 3.4]
for i, y in enumerate(lv):
    wire(ax, (0, y), (4.2, y), lw=2)
    it(ax, 4.35, y, f"$E_{i}$", ha="left")
for x, a, b, c in ((0.6, 0, 1, ACCENT), (1.5, 0, 3, ACCENT), (2.5, 2, 0, RED), (3.5, 3, 1, RED)):
    arrow(ax, (x, lv[a]), (x, lv[b]), color=c, lw=2)
finish(fig, ax, "nv2_17")

fig, ax = canvas((6.0, 4.4))
cx, cy, R, a0, a1 = 0, -3.2, 5.0, 130, 50
_arc_scale(ax, cx, cy, R, a0, a1, 0, 2, 0.5, 10, fmt=com, label_r=R + 0.6)
t = math.radians(a0 + (a1 - a0) * 1.35 / 2)
ax.plot([cx + r * math.cos(t) for r in (2.2, R + 0.35)], [cy + r * math.sin(t) for r in (2.2, R + 0.35)], color=ACCENT, lw=2.6, zorder=5)
txt(ax, -2.9, 2.4, "A", size=8, fontweight="bold")
finish(fig, ax, "nv2_19")

fig, ax = canvas((6.4, 5.2))
wire(ax, (0, 0), (0, 3.2), (0.9, 3.2))                       # левая сторона и вход реостата
resistor(ax, 1.9, 3.2, w=2.0)
arrow(ax, (1.9, 4.0), (1.9, 3.42), lw=1.8)
wire(ax, (1.9, 4.0), (3.6, 4.0), (3.6, 3.2), (5.6, 3.2), (5.6, 0))
arrow(ax, (2.15, 4.3), (3.0, 4.3), color=RED, lw=2)
resistor(ax, 5.6, 1.6, vertical=True)
it(ax, 6.05, 1.6, "R")
meter(ax, 4.6, 3.2, "A")
wire(ax, (0, 0), (2.71, 0))
battery(ax, 2.8, 0)
wire(ax, (2.89, 0), (5.6, 0))
it(ax, 2.8, 0.62, "$\\mathcal{E},\\ r$")
wire(ax, (1.5, 0), (1.5, -1.1), (4.1, -1.1), (4.1, 0))
meter(ax, 2.8, -1.1, "V")
dot(ax, 1.5, 0)
dot(ax, 4.1, 0)
finish(fig, ax, "nv2_21")

fig, ax = canvas((6.8, 4.2))
wire(ax, (0, 0), (0, 0.95))
battery(ax, 0, 1.04, vertical=True, plus="top")
wire(ax, (0, 1.13), (0, 2.6), (0.7, 2.6))
it(ax, -0.5, 1.04, "$\\mathcal{E},\\ r$", ha="right")
dot(ax, 0.7, 2.6, r=0.08)
dot(ax, 1.4, 2.6, r=0.08)
wire(ax, (0.7, 2.6), (1.4, 2.6), lw=LW + 0.6)
it(ax, 1.05, 2.92, "К")
wire(ax, (1.4, 2.6), (5.6, 2.6), (5.6, 1.4))
resistor(ax, 2.5, 2.6)
it(ax, 2.5, 3.05, "R")
wire(ax, (0, 0), (5.6, 0), (5.6, 1.2))
wire(ax, (3.9, 0), (3.9, 0.66))
wire(ax, (3.9, 1.94), (3.9, 2.6))
for i in range(4):
    ax.add_patch(Arc((3.9, 0.82 + 0.32 * i), 0.48, 0.32, theta1=-90, theta2=90, color=INK, lw=LW))
it(ax, 3.65, 1.3, "L", ha="right")
cap(ax, 5.6, 1.3, vertical_plates=False)
it(ax, 6.1, 1.3, "C", ha="left")
dot(ax, 3.9, 0)
dot(ax, 3.9, 2.6)
finish(fig, ax, "nv2_25")


def incline(name, sol):
    fig, ax = canvas((7.6, 5.2))
    a = math.radians(30)
    L = 5.6
    top = (L * math.cos(a), L * math.sin(a))
    ax.add_patch(Polygon([(0, 0), (top[0], 0), top], fc="#e2e8f0", ec=INK, lw=LW))
    hatch_line(ax, -0.5, 0, top[0] + 1.9, 0, side=-1)
    arc(ax, 0, 0, 0.9, 0, 30)
    it(ax, 1.2, 0.3, "α")
    U = lambda s, n: (s * math.cos(a) - n * math.sin(a), s * math.sin(a) + n * math.cos(a))  # noqa: E731
    ax.add_patch(Polygon([U(2.0, 0), U(3.1, 0), U(3.1, 0.7), U(2.0, 0.7)], fc=FILL, ec=INK, lw=LW, zorder=3))
    r = 0.34
    pc = U(L + 0.35, 0.35 - r + 0.0)
    wire(ax, top, pc, lw=3, color="#64748b", z=2)
    ax.add_patch(Circle(pc, r, fc="white", ec=INK, lw=LW, zorder=4))
    dot(ax, *pc, r=0.05)
    wire(ax, U(3.1, 0.35), U(L + 0.35, 0.35), lw=1.6, z=5)
    arc(ax, pc[0], pc[1], r, 0, 120, lw=1.6, zorder=5)
    gx = pc[0] + r
    gy = 1.15
    wire(ax, (gx, pc[1]), (gx, gy + 0.9), lw=1.6, z=5)
    ax.add_patch(Rectangle((gx - 0.4, gy), 0.8, 0.9, fc=OIL, ec=INK, lw=LW, zorder=3))
    if not sol:
        c = U(2.55, 0.35)
        txt(ax, *c, "$m_1$", rotation=30)
        txt(ax, gx, gy + 0.45, "$m_2$")
    else:
        c = U(2.55, 0.35)
        d = lambda s, n: (s * math.cos(a) - n * math.sin(a), s * math.sin(a) + n * math.cos(a))  # noqa: E731
        force(ax, *c, 0, -1.3, "$m_1\\vec{g}$", lx=0.12, ly=0.12, color=INK)
        force(ax, *c, *d(0, 1.55), "$\\vec{N}$", lx=-0.1, ha="right", color=GREEN)
        force(ax, *U(3.1, 0.35), *d(1.25, 0), "$\\vec{T}$", lx=-0.25, ly=0.28, color=RED)
        force(ax, *U(2.0, 0.07), *d(-0.95, 0), "$\\vec{F}_{тр}$", lx=-0.15, ly=0.4, ha="center", color=ACCENT)
        force(ax, gx, gy + 0.9, 0, 1.0, "$\\vec{T}$", lx=0.12, color=RED)
        force(ax, gx, gy + 0.45, 0, -1.3, "$m_2\\vec{g}$", lx=0.12, ly=0.1)
        o = (0.1, 3.0)
        for s, n, lab in ((0.9, 0, "x"), (0, 0.9, "y")):
            e = d(s, n)
            arrow(ax, o, (o[0] + e[0], o[1] + e[1]), color=MUTED)
            it(ax, o[0] + e[0] * 1.22, o[1] + e[1] * 1.22, lab, color=MUTED)
    finish(fig, ax, name)


incline("nv2_26", False)
incline("nv2_26_s", True)

# ═════════════ Вариант 3 ═════════════
plot("nv3_01", "t, с", "x, м", (0, 9, 1), (0, 16, 2), rng(1, 8, 1), rng(2, 14, 2), [[(0, 14), (2, 14), (6, 2), (8, 2)]])

res = lambda v: 10 / math.sqrt((1 - (v / 2.5286) ** 2) ** 2 * 30 + (v / 2.5286) ** 2 * 1.35)  # noqa: E731
plot("nv3_04", "ν, Гц", "A, см", (0, 5, 0.5), (0, 10, 2), [0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5], [2, 4, 6, 8],
     [[(i / 40, res(i / 40)) for i in range(0, 193)]])
plot("nv3_05", "F, Н", "Fтр, Н", (0, 16, 2), (0, 10, 2), rng(2, 14, 2), [2, 4, 6, 8], [[(0, 0), (8, 8), (15.5, 8)]])


def g(p):
    p.line([(0, 0), (200, 1)], dashed=True, lw=1.4, color=MUTED)
    for x, y, n, dx, dy in ((200, 1, "1", 12, -0.12), (400, 2, "2", 8, 0.06), (200, 2, "3", -10, 0.08)):
        p.point(x, y, n, dx=dx, dy=dy)


plot("nv3_09", "T, К", "p, 10⁵ Па", (0, 500, 100), (0, 2.5, 0.5), [100, 200, 300, 400], [1, 2], [[(200, 1), (400, 2), (200, 2)]],
     arrows=True, extra=g)
plot("nv3_12", "t, с", "Φ, мВб", (0, 9, 1), (0, 14, 2), rng(1, 8, 1), rng(2, 12, 2), [[(0, 12), (2, 12), (6, 4), (8, 4)]])

fig, ax = canvas((6.4, 4.0))
wire(ax, (0, 0), (0, 2.6), (2.9, 2.6))
wire(ax, (2.9, 2.6), (5.4, 2.6), (5.4, 2.15))
wire(ax, (0, 0), (1.36, 0))
battery(ax, 1.45, 0)
wire(ax, (1.54, 0), (5.4, 0), (5.4, 1.55))
it(ax, 1.45, 0.6, "$\\mathcal{E}$")
resistor(ax, 1.5, 2.6)
it(ax, 1.5, 3.05, "$R_1$")
wire(ax, (3.6, 0), (3.6, 2.6))
resistor(ax, 3.6, 1.3, vertical=True)
it(ax, 3.2, 1.3, "$R_2$", ha="right")
resistor(ax, 5.4, 0.68, vertical=True)
it(ax, 5.8, 0.68, "$R_3$", ha="left")
wire(ax, (5.4, 1.55), (5.4, 2.15), lw=LW + 0.6, z=4)
for y in (1.55, 2.15):
    dot(ax, 5.4, y, r=0.08)
it(ax, 5.7, 1.85, "К", ha="left")
dot(ax, 3.6, 0)
dot(ax, 3.6, 2.6)
finish(fig, ax, "nv3_14")

plot("nv3_16", "t, сут", "N, 10²⁰", (0, 13, 1), (0, 9, 1), [2, 4, 6, 8, 10, 12], [2, 4, 6, 8],
     [[(i / 10, 8 * 2 ** (-i / 40)) for i in range(0, 126)]], size=(6.6, 4.6))

fig, ax = canvas((6.6, 4.2))
hatch_line(ax, -1.0, 3.6, 1.0, 3.6, side=1)
wire(ax, (0, 3.6), (0, 1.25), lw=1.5)
t = [2 * math.pi * i / 80 for i in range(81)]
for a, b, z in ((math.pi / 2, 3 * math.pi / 2, 1), (-math.pi / 2, math.pi / 2, 6)):       # дальняя и ближняя половины кольца
    u = [a + (b - a) * i / 50 for i in range(51)]
    ax.plot([0.38 * math.cos(v) for v in u], [1.25 * math.sin(v) for v in u], color="#b45309", lw=6, zorder=z, solid_capstyle="butt")
for x0, c, n in ((-0.9, "#60a5fa", "S"), (0.9, "#f87171", "N")):
    ax.add_patch(Rectangle((x0, -0.28), 1.8, 0.56, fc=c, ec=INK, lw=LW, zorder=4 if n == "S" else 4))
    txt(ax, x0 + (0.87 if n == "S" else 1.0), 0, n, size=1, fontweight="bold")
arrow(ax, (3.0, 0), (4.0, 0), color=RED, lw=2.4, ms=18)
txt(ax, 3.5, 0.38, "$\\vec{\\upsilon}$", size=1)
finish(fig, ax, "nv3_21")

fig, ax = canvas((6.6, 4.2))
wire(ax, (0, 0), (0, 0.95))
battery(ax, 0, 1.04, vertical=True, plus="top")
wire(ax, (0, 1.13), (0, 2.6), (0.7, 2.6))
it(ax, -0.5, 1.04, "$\\mathcal{E},\\ r$", ha="right")
dot(ax, 0.7, 2.6, r=0.08)
dot(ax, 1.4, 2.6, r=0.08)
wire(ax, (0.7, 2.6), (1.4, 2.6), lw=LW + 0.6)
it(ax, 1.05, 2.92, "К")
wire(ax, (1.4, 2.6), (5.6, 2.6), (5.6, 1.4))
resistor(ax, 2.5, 2.6)
it(ax, 2.5, 3.05, "$R_1$")
wire(ax, (0, 0), (5.6, 0), (5.6, 1.2))
wire(ax, (3.9, 0), (3.9, 2.6))
resistor(ax, 3.9, 1.3, vertical=True)
it(ax, 3.5, 1.3, "$R_2$", ha="right")
cap(ax, 5.6, 1.3, vertical_plates=False)
it(ax, 6.1, 1.3, "C", ha="left")
dot(ax, 3.9, 0)
dot(ax, 3.9, 2.6)
finish(fig, ax, "nv3_25")

fig, ax = canvas((6.0, 6.2))
X, Y_ = 3.0, 4.0
hatch_line(ax, -1.9, 0, X, 0, side=-1)
hatch_line(ax, X, 0, X, 5.0, side=-1)
wire(ax, (0, 0), (X, Y_), lw=6, color="#d6a56c", z=3)
P = lambda s: (X * s / 5, Y_ * s / 5)  # noqa: E731
force(ax, 0, 0, 0, 2.3, "$\\vec{N}_1$", lx=-0.1, ha="right", color=GREEN)
force(ax, 0, 0, 1.3, 0, "$\\vec{F}_{тр}$", lx=-0.1, ly=0.34, ha="center", color=ACCENT)
force(ax, X, Y_, -1.3, 0, "$\\vec{N}_2$", lx=0.1, ly=0.34, ha="center", color=GREEN)
force(ax, *P(2.5), 0, -1.0, "$M\\vec{g}$", lx=-0.1, ly=0.1, ha="right")
force(ax, *P(3.6), 0, -2.1, "$m\\vec{g}$", lx=0.1, ly=0.15, color=RED)
arc(ax, 0, 0, 0.55, 0, 53.13)
it(ax, 0.72, 0.36, "α")
arrow(ax, (-1.8, 3.3), (-1.0, 3.3), color=MUTED)
arrow(ax, (-1.8, 3.3), (-1.8, 4.1), color=MUTED)
txt(ax, -0.9, 3.3, "Ox", ha="left", size=-1, style="italic", color=MUTED)
txt(ax, -1.8, 4.28, "Oy", size=-1, style="italic", color=MUTED)
finish(fig, ax, "nv3_26_s")

# ═════════════ Вариант 4 ═════════════
fig, ax = canvas((5.6, 4.8))
for x in range(-2, 7):
    wire(ax, (x, -1), (x, 5), color="#cbd5e1", lw=1, z=0)
for y in range(-1, 6):
    wire(ax, (-2, y), (6, y), color="#cbd5e1", lw=1, z=0)
dot(ax, 0, 0, r=0.13)
for dx, dy, n, lx, ly in ((4, 1, 1, 0.1, 0.25), (0, 3, 2, 0.15, 0.2), (-1, 0, 3, -0.15, 0.45)):
    force(ax, 0, 0, dx, dy, f"$\\vec{{F}}_{n}$", lx=lx, ly=ly, color=(ACCENT, RED, GREEN)[n - 1], lw=2.6)
dim(ax, (4, 4), (5, 4), "1 Н", off=(0, 0.12))
finish(fig, ax, "nv4_02")

fig, ax = canvas((6.6, 4.0))
ax.add_patch(Rectangle((0, 0), 6, 2.9, fc="#dbeafe", ec="none", zorder=0))
wire(ax, (0, 2.9), (6, 2.9), color=ACCENT, lw=1.6)
wire(ax, (0, 3.7), (0, 0), (6, 0), (6, 3.7), lw=3, color="#64748b")
for x, y, c, n in ((0.7, 2.45, "#fcd34d", "A"), (2.55, 1.1, "#93c5fd", "B"), (4.4, 0.03, "#94a3b8", "C")):
    ax.add_patch(Rectangle((x, y), 0.9, 0.9, fc=c, ec=INK, lw=LW, zorder=3))
    it(ax, x + 0.45, y + 0.45 - (0.2 if n == "A" else 0), n)
finish(fig, ax, "nv4_05")


def two_graphs(name, fns, xmax, xt, xl, pts=()):
    fig, axs = __import__("matplotlib.pyplot", fromlist=["x"]).subplots(1, 2, figsize=(7.4, 3.4))
    for ax, lab, fn in zip(axs, "АБ", fns):
        ax.axis("off")
        ys = [fn(xmax * i / 300) for i in range(301)]
        ax.plot([xmax * i / 300 for i in range(301)], ys, color=ACCENT, lw=LW + 0.6)
        lo = -1.15 if min(ys) < -0.1 else 0
        for a, b in (((0, 0), (xmax * 1.14, 0)), ((0, lo), (0, 1.4))):
            ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=16, shrinkA=0, shrinkB=0))
        ax.text(xmax * 1.14, 0.1, xl, ha="center", va="bottom", fontsize=FONT, style="italic")
        ax.text(-0.05 * xmax, 0, "0", ha="right", va="center", fontsize=FONT - 1)
        for x, s in xt:
            up = lo and x >= 0.5                        # под осью там идёт сама кривая
            ax.plot([x, x], [-0.05, 0.05], color=INK, lw=1.4)
            ax.text(x + ((0.09 if x < 1 else 0) if up else 0), 0.1 if up else -0.1, s, ha="center", va="bottom" if up else "top", fontsize=FONT - 1, style="italic")
        ax.text(0.5 * xmax, 1.55, lab, ha="center", va="center", fontsize=FONT + 2, fontweight="bold")
        ax.set_xlim(-0.14 * xmax, 1.22 * xmax)
        ax.set_ylim(-1.3, 1.7)
    fig.subplots_adjust(wspace=0.08)
    save(fig, out(name))


two_graphs("nv4_06", (lambda t: 4 * t * (1 - t), lambda t: 1 - 2 * t), 1, [], "t")


def g(p):
    p.line([(1, 4)] + [(1 + 2.0 * i / 60, 4 / (1 + 2.0 * i / 60)) for i in range(1, 61)])
    p.arrow_mid((1.75, 4 / 1.75), (1.85, 4 / 1.85), frac=0)
    p.line([(3, 4 / 3), (3, 3.2)])
    p.arrow_mid((3, 4 / 3), (3, 3.2))
    for x, y, n, dx, dy in ((1, 4, "1", 0.08, 0.05), (3, 4 / 3, "2", 0.08, -0.2), (3, 3.2, "3", 0.08, 0.05)):
        p.point(x, y, n, dx=dx, dy=dy)


plot("nv4_10", "V", "p", (0, 3.8, 0), (0, 4.6, 0), [], [], [], size=(5.4, 4.6), extra=g)
two_graphs("nv4_15", (lambda t: math.sin(2 * math.pi * t) ** 2, lambda t: math.sin(2 * math.pi * t)), 1,
           [(0.25, "T/4"), (0.5, "T/2"), (1, "T")], "t")
fig, _ = barometer(748, "кПа")
save(fig, out("nv4_19"))

fig, ax = canvas((4.6, 5.6))
w, D, yb = 0.9, 2.6, 0.9          # ширина колена, расстояние между осями, уровень низа колен
L0, LO, RW = 2.0, 4.0, 3.6         # граница масла и воды, верх масла, уровень воды справа
ax.add_patch(Rectangle((-w / 2, yb), w, L0 - yb, fc="#bfdbfe", ec="none"))
ax.add_patch(Rectangle((-w / 2, L0), w, LO - L0, fc=OIL, ec="none"))
ax.add_patch(Rectangle((D - w / 2, yb), w, RW - yb, fc="#bfdbfe", ec="none"))
Ro, Ri = (D + w) / 2, (D - w) / 2
th = [math.pi + math.pi * i / 60 for i in range(61)]
ax.add_patch(Polygon([(D / 2 + Ro * math.cos(v), yb + Ro * 0.8 * math.sin(v)) for v in th] +
                     [(D / 2 + Ri * math.cos(v), yb + Ri * 0.8 * math.sin(v)) for v in reversed(th)], fc="#bfdbfe", ec="none"))
for r, xl, xr in ((Ro, -w / 2, D + w / 2), (Ri, w / 2, D - w / 2)):
    wire(ax, (xl, 5.0), (xl, yb), *[(D / 2 + r * math.cos(v), yb + r * 0.8 * math.sin(v)) for v in th], (xr, yb), (xr, 5.0), lw=2.4)
for x, y, c in ((0, L0, INK), (0, LO, INK), (D, RW, ACCENT)):
    wire(ax, (x - w / 2, y), (x + w / 2, y), color=c, lw=1.6, z=3)
wire(ax, (-1.0, L0), (D + 1.1, L0), color=MUTED, lw=1.1, ls=(0, (4, 3)))
dim(ax, (-0.8, L0), (-0.8, LO), "h", off=(-0.12, 0), ha="right", va="center")
dim(ax, (D + 0.8, L0), (D + 0.8, RW), "H", off=(0.12, 0), ha="left", va="center")
finish(fig, ax, "nv4_22")

fig, ax = canvas((7.6, 4.0))
hatch_line(ax, -4.4, 0, 3.6, 0, side=-1)
ax.add_patch(Rectangle((-4.4, 0), 0.22, 1.0, fc="#94a3b8", ec=INK, lw=LW))
spring(ax, -4.18, -2.4, 0.35, coils=8, amp=0.2)
ax.add_patch(Rectangle((-2.4, 0.02), 0.6, 0.6, fc=ACCENT, ec=INK, lw=LW, zorder=3))
ax.add_patch(Circle((1.3, 1.55), 1.55, fc="none", ec=INK, lw=3))
arrow(ax, (1.3, 1.55), (1.3 + 1.55 * math.cos(math.radians(25)), 1.55 + 1.55 * math.sin(math.radians(25))), color=MUTED, lw=1.4)
it(ax, 1.9, 2.15, "R", color=MUTED)
dot(ax, 1.3, 1.55, r=0.05)
it(ax, -2.1, 0.95, "m")
it(ax, -3.3, 0.85, "k")
finish(fig, ax, "nv4_26")

# ═════════════ Вариант 5 ═════════════
plot("nv5_02", "t, с", "υ, м/с", (0, 7, 1), (0, 6, 1), rng(1, 6, 1), rng(1, 5, 1), [[(0, 0), (2, 4), (5, 4), (6, 0)]])


def g(p):
    p.line([(0, -2), (3, -2), (3, 2)], color=RED)
    p.text(2.8, -0.22, "3", ha="center", va="top", fontsize=FONT - 1)
    p.text(0.25, 4.3, "1", ha="center", va="bottom", fontsize=FONT + 1, fontweight="bold")
    p.text(0.25, -1.8, "2", ha="center", va="bottom", fontsize=FONT + 1, fontweight="bold", color=RED)


plot("nv5_05", "t, с", "υₓ, м/с", (0, 7, 1), (-3, 6, 1), [1, 2, 4, 5, 6], [-2, 2, 4], [[(0, 4), (3, 4), (3, 2), (6.5, 2)]], extra=g, yneg=-3)


def g(p):
    p.guide(2, 1)
    p.guide(6, 3)
    p.point(2, 1, "1", dx=-0.1, dy=0.1, ha="right")
    p.point(6, 3, "2", dx=0.1, dy=0.08)


plot("nv5_08", "V, л", "p, 10⁵ Па", (0, 7, 1), (0, 4, 1), [1, 2, 3, 4, 5, 6], [1, 2, 3], [[(2, 1), (6, 3)]], arrows=True, extra=g)

fig, ax = canvas((6.4, 4.6))
wire(ax, (0, 0), (0, 3.6), (1.25, 3.6))
wire(ax, (4.1, 3.6), (5.4, 3.6), (5.4, 0), (3.29, 0))
for y in (3.6, 2.2):
    wire(ax, (1.0, y), (5.0, y))
wire(ax, (1.0, 3.6), (1.0, 2.2))
wire(ax, (5.0, 3.6), (5.0, 2.2))
lamp(ax, 1.9, 3.6)
lamp(ax, 1.9, 2.2)
txt(ax, 1.9, 4.08, "1")
txt(ax, 1.9, 2.68, "2")
resistor(ax, 3.7, 3.6)
it(ax, 3.7, 4.05, "R")
ax.add_patch(Rectangle((3.1, 2.1), 1.2, 0.2, fc="white", ec="none", zorder=2))
t = [i / 200 for i in range(201)]
for k in range(4):
    arc(ax, 3.1 + 0.3 * k + 0.15, 2.2, 0.15, 180, 0, lw=LW + 0.2, zorder=4)
it(ax, 3.7, 2.62, "L")
dot(ax, 1.0, 3.6)
dot(ax, 5.0, 3.6)
wire(ax, (0, 0), (1.0, 0))
dot(ax, 1.0, 0, r=0.08)
dot(ax, 1.75, 0, r=0.08)
wire(ax, (1.0, 0), (1.65, 0.38), lw=LW + 0.4)
it(ax, 1.3, 0.62, "К")
wire(ax, (1.75, 0), (3.11, 0))
battery(ax, 3.2, 0)
finish(fig, ax, "nv5_14")

fig, ax = canvas((5.0, 5.0))
l, a = 4.0, math.radians(60)
bx, by = l * math.sin(a), -l * math.cos(a)
hatch_line(ax, -0.9, 0, 0.9, 0, side=1)
wire(ax, (0, 0), (0, -3.1), color=MUTED, lw=1.2, ls=(0, (5, 4)))
wire(ax, (0, 0), (bx, by), lw=1.8)
arc(ax, 0, 0, 0.8, -90, -30)
it(ax, 0.55, -0.95, "α")
u = [2 * math.pi * i / 120 for i in range(121)]
ax.plot([bx * math.cos(v) for v in u], [by + 0.55 * math.sin(v) for v in u], color=MUTED, lw=1.3, ls=(0, (5, 4)))
ax.add_patch(Circle((bx, by), 0.2, fc=ACCENT, ec=INK, lw=LW, zorder=6))
force(ax, bx, by, 0, -1.3, "$m\\vec{g}$", lx=0.12, ly=0.1)
force(ax, bx, by, -2.6 * math.sin(a), 2.6 * math.cos(a), "$\\vec{T}$", lx=0.05, ly=0.34, color=RED)
it(ax, 2.95, -1.3, "l", ha="left")
arrow(ax, (bx, by), (bx - 1.5, by), color=MUTED, lw=1.8)
it(ax, bx - 1.5, by - 0.28, "x", color=MUTED)
arrow(ax, (bx, by), (bx, by + 1.3), color=MUTED, lw=1.8)
it(ax, bx + 0.2, by + 1.3, "y", ha="left", color=MUTED)
it(ax, 0.9, by + 0.2, "r", color=MUTED)
wire(ax, (0, by), (bx, by), color=MUTED, lw=1.1)
finish(fig, ax, "nv5_22_s")

fig, ax = canvas((5.4, 5.0))
l = 3.4
hatch_line(ax, -0.9, 0, 0.9, 0, side=1)
wire(ax, (0, 0), (0, -l), color=MUTED, lw=1.2, ls=(0, (5, 4)))
c = l * math.sqrt(0.5)
wire(ax, (0, 0), (c, -c), lw=1.8)
arc(ax, 0, 0, l, -90, -45, color=MUTED, lw=1.2, ls=(0, (5, 4)))
arc(ax, 0, 0, 0.8, -90, -45)
it(ax, 0.42, -1.05, "α")
ax.add_patch(Circle((0, -l), 0.18, fc="#cbd5e1", ec=MUTED, lw=1.4, zorder=5))
ax.add_patch(Circle((c, -c), 0.18, fc=ACCENT, ec=INK, lw=LW, zorder=6))
force(ax, c, -c, 1.2, 0, "$q\\vec{E}$", lx=-0.1, ly=0.32, ha="center", color=RED)
force(ax, c, -c, 0, -1.2, "$m\\vec{g}$", lx=-0.12, ly=0.1, ha="right")
force(ax, c, -c, -0.95, 0.95, "$\\vec{T}$", lx=0.15, ly=0.2, color=GREEN)
wire(ax, (c, -c), (c + 1.2, -c - 1.2), color=MUTED, lw=1.2, ls=(0, (4, 3)))
wire(ax, (c + 1.2, -c), (c + 1.2, -c - 1.2), (c, -c - 1.2), color=MUTED, lw=1, ls=(0, (4, 3)))
it(ax, 1.05, -0.75, "l", ha="left")
for y in (-0.35, ):
    arrow(ax, (2.6, y), (4.0, y), color=ACCENT, lw=1.8)
    txt(ax, 3.3, y + 0.3, "$\\vec{E}$", size=1)
finish(fig, ax, "nv5_25_s")

fig, ax = canvas((5.4, 4.6))
l, r1, r2 = 3.4, 0.24, 0.32
hatch_line(ax, -1.3, 0, 1.4, 0, side=1)
x1, x2 = -r1, r2
wire(ax, (x2, 0), (x2, -l), lw=1.6)
ax.add_patch(Circle((x2, -l), r2, fc=OIL, ec=INK, lw=LW, zorder=4))
wire(ax, (x1, 0), (x1, -l + r1), color=MUTED, lw=1.2, ls=(0, (5, 4)))
ax.add_patch(Circle((x1, -l), r1, fc="white", ec=MUTED, lw=1.4, ls="--", zorder=4))
p = (x1 - l * math.sin(math.radians(60)), -l * 0.5)
wire(ax, (x1, 0), p, lw=1.6)
ax.add_patch(Circle(p, r1, fc=ACCENT, ec=INK, lw=LW, zorder=4))
arc(ax, x1, 0, 0.85, -150, -90)
txt(ax, x1 - 0.62, -1.05, "60°", size=-1)
txt(ax, p[0], p[1] - 0.52, "$m_1$")
txt(ax, x2 + 0.5, -l, "$m_2$", ha="left")
finish(fig, ax, "nv5_26")
print("ok")

# ═════════════ №25 варианта 4 и №21 варианта 5 ═════════════
for sol in (False, True):
    fig, ax = canvas((7.2, 4.2))
    for y in (1.2, -1.32):
        ax.add_patch(Rectangle((0, y), 6, 0.12, fc="#94a3b8", ec=INK, lw=1.2, zorder=3))
    wire(ax, (-1.6, 0), (6.6, 0), color=MUTED, lw=1.1, ls=(0, (5, 4)))
    ax.add_patch(Circle((-1.2, 0), 0.14, fc=ACCENT, ec=INK, lw=1.2, zorder=6))
    it(ax, -1.2, -0.38, "e", ha="center")
    arrow(ax, (-1.06, 0), (-0.15, 0), color=RED, lw=2.2)
    it(ax, -0.65, 0.34, "$\\vec{\\upsilon}_0$")
    dim(ax, (0, -2.05), (6, -2.05), "L", off=(0, 0.1))
    dim(ax, (6.45, -1.2), (6.45, 1.2), "d", off=(0.12, 0.25), ha="left", va="center")
    if sol:
        txt(ax, 3, 1.55, "+", size=3)
        txt(ax, 3.4, -1.02, "−", size=3)
        ax.plot([6 * i / 50 for i in range(51)], [1.2 * (i / 50) ** 2 for i in range(51)], color=ACCENT, lw=2, zorder=4)
        arrow(ax, (1.6, 0), (1.6, 0.85), color=GREEN, lw=2)
        it(ax, 1.48, 0.62, "$\\vec{F}$", ha="right")
        arrow(ax, (-1.2, 0.9), (-0.4, 0.9), color=MUTED, lw=1.3)
        arrow(ax, (-1.2, 0.9), (-1.2, 1.7), color=MUTED, lw=1.3)
        it(ax, -0.25, 0.9, "x", color=MUTED)
        it(ax, -1.42, 1.65, "y", color=MUTED)
    finish(fig, ax, "nv4_25" + ("_s" if sol else ""))

    fig, ax = canvas((6.4, 4.4))
    for x in (0.5, 2, 3.5, 5):
        for y in (-1.3, 1.3):
            for k in (-1, 1):
                wire(ax, (x - 0.12, y - 0.12 * k), (x + 0.12, y + 0.12 * k), color=MUTED, lw=1.8)
    it(ax, 5.35, 1.3, "$\\vec{B}$", ha="left")
    for x in (1.25, 2.75, 4.25):
        arrow(ax, (x, 1.9), (x, -1.9), color=ACCENT, lw=1.3, z=1)
    it(ax, 4.42, -1.75, "$\\vec{E}$", ha="left", color=ACCENT)
    ax.add_patch(Circle((-0.4, 0), 0.15, fc="#fde68a", ec=INK, lw=1.4, zorder=6))
    it(ax, *((-0.72, 0) if sol else (-0.4, -0.4)), "e")
    arrow(ax, (-0.25, 0), (0.75, 0), color=RED, lw=2.4)
    it(ax, 0.3, 0.34, "$\\vec{\\upsilon}$")
    if sol:
        arrow(ax, (-0.4, 0.15), (-0.4, 1.0), color=GREEN, lw=2.2)
        it(ax, -0.55, 0.85, "$\\vec{F}_{э}$", ha="right")
        arrow(ax, (-0.4, -0.15), (-0.4, -1.55), color=INK, lw=2.2)
        it(ax, -0.55, -1.35, "$\\vec{F}_{Л}$", ha="right")
    finish(fig, ax, "nv5_21" + ("_s" if sol else ""))


# ═════════════ Замены по прогнозу ЕГЭ-2027 (2 января 2027) ═════════════
def dial(name, hi, major, minor, value, letter, fmt=com):
    fig, ax = canvas((6.0, 4.4))
    cx, cy, R, a0, a1 = 0, -3.2, 5.0, 130, 50
    _arc_scale(ax, cx, cy, R, a0, a1, 0, hi, major, minor, fmt=fmt, label_r=R + 0.6)
    t = math.radians(a0 + (a1 - a0) * value / hi)
    ax.plot([cx + r * math.cos(t) for r in (2.2, R + 0.35)], [cy + r * math.sin(t) for r in (2.2, R + 0.35)], color=ACCENT, lw=2.6, zorder=5)
    txt(ax, -2.9, 2.4, letter, size=8, fontweight="bold")
    finish(fig, ax, name)


dial("nv1_19_volt", 6, 1, 5, 4.4, "V")
dial("nv5_19", 250, 50, 5, 170, "кПа")

plot("nv4_01", "t, с", "υ, м/с", (0, 11, 1), (0, 12, 2), rng(1, 10, 1), [2, 4, 6, 8, 10], [[(0, 0), (2, 10), (5, 10), (10, 0)]])
plot("nv4_02_af", "F, Н", "a, м/с²", (0, 14, 2), (0, 4, 1), [2, 4, 6, 8, 10, 12], [1, 2, 3], [[(0, 0), (13.4, 3.35)]])
plot("nv4_11", "t, с", "q, Кл", (0, 11, 1), (0, 10, 1), rng(1, 10, 1), [3, 6, 9], [[(0, 0), (4, 6), (10, 9)]])
plot("nv4_14", "t, с", "I₁, А", (0, 7, 1), (0, 4, 1), rng(1, 6, 1), [1, 2, 3], [[(0, 0), (2, 3), (5, 3), (6, 0)]])
plot("nv5_01", "t, с", "υₓ, м/с", (0, 11, 1), (-6, 6, 2), [1, 3, 4, 5, 6, 7, 8, 10], [-6, -4, -2, 2, 4], [[(0, -6), (4, 4), (7, 4), (10, -2)]], yneg=-6)

# линза по клеткам: F = 2, источник в 3 клетках, изображение в 6 клетках за линзой
fig, ax = canvas((9.2, 5.4))
for x in range(-4, 8):
    wire(ax, (x, -3), (x, 3), color="#cbd5e1", lw=0.9, z=0)
for y in range(-3, 4):
    wire(ax, (-4, y), (7, y), color="#cbd5e1", lw=0.9, z=0)
wire(ax, (-4.2, 0), (7.2, 0), lw=1.5)
ax.annotate("", (0, 2.75), (0, -2.75), arrowprops=dict(arrowstyle="<|-|>", color=ACCENT, lw=2.4, mutation_scale=18, shrinkA=0, shrinkB=0), zorder=4)
for x in (-2, 2):
    wire(ax, (x, -0.13), (x, 0.13), lw=2)
    it(ax, x, -0.42, "F")
dot(ax, -3, 1, r=0.1, color=RED)
it(ax, -3.25, 1.32, "S")
for k, (x, y) in enumerate(((3, -1), (4, -2), (6, 2), (6, -2)), 1):
    dot(ax, x, y, r=0.1)
    txt(ax, x + 0.28, y + 0.32, str(k))
finish(fig, ax, "nv2_13")

fig, ax = canvas((7.6, 2.4))
wire(ax, (-0.8, 0), (7, 0), color=MUTED, lw=1.2, ls=(0, (5, 4)))
for x, s, fc in ((0, "+", "#fecaca"), (3, "−", "#bfdbfe")):
    ax.add_patch(Circle((x, 0), 0.28, fc=fc, ec=INK, lw=1.6, zorder=5))
    txt(ax, x, 0, s, zorder=6)
it(ax, 0, 0.62, "$q_1$")
it(ax, 3, 0.62, "$q_2$")
for x, s in ((1.5, "K"), (6, "M")):
    dot(ax, x, 0)
    it(ax, x, 0.42, s)
dim(ax, (0, -0.75), (3, -0.75), "a", off=(0, 0.08))
dim(ax, (3, -0.75), (6, -0.75), "a", off=(0, 0.08))
finish(fig, ax, "nv3_14_beads")

# стержень на двух нитях в вертикальном поле
fig, ax = canvas((6.4, 4.6))
hatch_line(ax, -0.4, 3.2, 5.4, 3.2, side=1)
wire(ax, (-0.4, 3.2), (5.4, 3.2), lw=2)
for x in (0.6, 4.4):
    wire(ax, (x, 3.2), (x, 0.5), lw=1.6)
wire(ax, (0.3, 0.5), (4.7, 0.5), lw=6, color="#64748b", z=3)
arrow(ax, (1.9, 0.12), (3.1, 0.12), color=RED, lw=2)
it(ax, 2.5, -0.2, "I")
for x in (1.55, 2.5, 3.45):
    arrow(ax, (x, 0.95), (x, 2.45), color=ACCENT, lw=1.8)
it(ax, 3.68, 2.25, "$\\vec{B}$", ha="left")
finish(fig, ax, "nv2_25_rod")

fig, ax = canvas((6.0, 5.6))
al = math.atan(0.75)
L = 3.6
px, py = L * math.sin(al), -L * math.cos(al)
hatch_line(ax, -1, 0, 1.6, 0, side=1)
wire(ax, (-1, 0), (1.6, 0), lw=2)
wire(ax, (0, 0), (0, -2.6), color=MUTED, lw=1.2, ls=(0, (5, 4)))
wire(ax, (0, 0), (px, py), lw=1.5)
arc(ax, 0, 0, 1.0, -90, -90 + math.degrees(al))
it(ax, 0.42, -1.28, "α")
ax.add_patch(Circle((px, py), 0.2, fc="#94a3b8", ec=INK, lw=1.6, zorder=6))
arrow(ax, (px, py), (px - 2.0 * math.sin(al), py + 2.0 * math.cos(al)), color=GREEN, lw=2.6)
it(ax, px - 0.75, py + 1.55, "$2\\vec{T}$", ha="left")
arrow(ax, (px, py), (px + 1.2, py), color=RED, lw=2.6)
it(ax, px + 1.05, py + 0.38, "$\\vec{F}_A$")
arrow(ax, (px, py), (px, py - 1.6), color=INK, lw=2.6)
it(ax, px + 0.18, py - 1.35, "$m\\vec{g}$", ha="left")
ox, oy = -1.0, -4.2
arrow(ax, (ox, oy), (ox + 1.0, oy), color=MUTED, lw=1.3)
arrow(ax, (ox, oy), (ox, oy + 1.0), color=MUTED, lw=1.3)
it(ax, ox + 1.15, oy, "x", color=MUTED)
it(ax, ox - 0.22, oy + 0.95, "y", color=MUTED)
finish(fig, ax, "nv2_25_rod_s")
