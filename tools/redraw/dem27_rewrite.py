"""Рисунки к задачам «По мотивам: Демидова 2027» (ЕГЭ №2, 11, 14, 19, 24). Числа и рисунки свои."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from matplotlib.patches import FancyBboxPatch  # noqa: E402
from kit import (ACCENT, FONT, INK, LW, MUTED, Circle, Polygon, Rectangle, arrow, canvas, dot, finish, out,  # noqa: E402
                 txt, wire)
from style import Plot, _arc_scale, dynamometer  # noqa: E402


def rng(a, b, s):
    return [round(a + i * s, 6) for i in range(round((b - a) / s) + 1)]


def com(v):
    return f"{v:g}".replace(".", ",").replace("-", "−")


p = Plot((0, 12), (0, 0.6), size=(6.4, 4.4), grid_x=rng(0, 12, 2), grid_y=rng(0, 0.6, 0.1), aspect="auto")
p.axes("F, Н", "a, м/с²")
p.xticks([2, 4, 6, 8, 10])
p.yticks(rng(0.1, 0.5, 0.1), [com(v) for v in rng(0.1, 0.5, 0.1)])
p.line([(0, 0), (11.6, 0.58)])
p.finish(out("t02_cart_aF"))

p = Plot((0, 6), (0, 1.8), size=(6.0, 4.6), grid_x=rng(0, 6, 1), grid_y=rng(0, 1.8, 0.3), aspect="auto")
p.axes("t, с", "q, Кл")
p.xticks([1, 2, 3, 4, 5])
p.yticks(rng(0.3, 1.5, 0.3), [com(v) for v in rng(0.3, 1.5, 0.3)])
p.line([(0, 0), (5.7, 1.71)])
p.finish(out("t11_heater_qt"))

fig, ax = canvas((5.4, 1.7))
wire(ax, (0, 0), (4.8, 0), lw=1.3, ls=(0, (5, 4)))
for x, nm, q, c in ((0, "K", "$+3q$", "#dc2626"), (4.8, "L", "$-q$", ACCENT)):
    ax.add_patch(Circle((x, 0), 0.2, fc=c, ec=INK, lw=1.4, zorder=4))
    txt(ax, x, 0.4, q, va="bottom", size=1)
    txt(ax, x, -0.4, nm, va="top", size=1, style="italic")
dot(ax, 2.4, 0)
txt(ax, 2.4, -0.4, "M", va="top", size=1, style="italic")
finish(fig, ax, "t14_balls_3q")

fig, ax = canvas((5.4, 4.0))
ax.add_patch(Rectangle((3.6, -0.3), 0.22, 3.6, fc=MUTED, ec=INK, lw=1.4))
for y in (0.3, 1.1, 1.9, 2.7):
    wire(ax, (-0.4, y), (3.6, y), color=ACCENT, lw=1.8)
    arrow(ax, (1.55, y), (1.75, y), color=ACCENT, lw=0, ms=18)
txt(ax, -0.35, 2.95, "$\\vec{E}$", va="bottom", size=3)
for x, y, nm in ((0.6, 1.9, "K"), (2.7, 1.9, "L"), (2.7, 0.3, "N")):
    dot(ax, x, y)
    txt(ax, x + 0.1, y + 0.13, nm, ha="left", va="bottom", size=1, style="italic")
finish(fig, ax, "t14_plate_vert")

fig, ax = canvas((5.0, 3.8))
for y in (1.55, -1.55):
    wire(ax, (-2.5, y), (2.5, y), color=ACCENT, lw=1.8)
    arrow(ax, (-2.2, y), (-2.5, y), color=ACCENT, lw=0, ms=18)
txt(ax, -2.45, 1.7, "$\\vec{E}$", ha="left", va="bottom", size=3)
ax.add_patch(Circle((0, 0), 1.05, fc="#e5e7eb", ec=INK, lw=LW))
for x, nm, dx, ha in ((-1.05, "K", -0.16, "right"), (1.05, "L", 0.16, "left"), (0, "O", 0.13, "left")):
    dot(ax, x, 0)
    txt(ax, x + dx, 0, nm, ha=ha, size=1, style="italic")
finish(fig, ax, "t14_sphere_field")

fig, ax = canvas((2.8, 7.6))
sy = 7.0 / 50
Y = lambda v: (v + 20) * sy  # noqa: E731
ax.add_patch(FancyBboxPatch((-1.25, -1.45), 2.6, 9.55, boxstyle="round,pad=0,rounding_size=0.3", fc="#f8fafc", ec=INK, lw=LW))
ax.add_patch(Circle((0, -0.85), 0.32, fc=ACCENT, ec=INK, lw=1.4, zorder=3))
ax.add_patch(Rectangle((-0.08, -0.6), 0.16, Y(-6) + 0.6, fc=ACCENT, ec="none", zorder=3))
ax.add_patch(Rectangle((-0.08, -0.6), 0.16, Y(30) + 0.9, fc="none", ec=INK, lw=1.0, zorder=3))
for v in range(-20, 31):
    L = 0.42 if v % 10 == 0 else (0.3 if v % 5 == 0 else 0.18)
    ax.plot([0.18, 0.18 + L], [Y(v)] * 2, color=INK, lw=1.4 if v % 10 == 0 else 0.8)
    if v % 10 == 0:
        txt(ax, -0.25, Y(v), com(v), ha="right", size=-1)
txt(ax, -0.25, Y(30) + 0.6, "°C", ha="right", size=-1)
finish(fig, ax, "t19_thermo_minus6")

fig, ax = canvas((6.0, 4.4))
cx, cy, R, a0, a1 = 0, -3.2, 5.0, 125, 55
_arc_scale(ax, cx, cy, R, a0, a1, 3, 5, 1, 10, fmt=lambda v: f"{v:.0f}", label_r=R + 0.6)
t = math.radians(a0 + (a1 - a0) * (4.3 - 3) / 2)
ax.plot([cx + r * math.cos(t) for r in (2.2, R + 0.35)], [cy + r * math.sin(t) for r in (2.2, R + 0.35)],
        color=ACCENT, lw=2.6, solid_capstyle="round", zorder=5)
txt(ax, -2.6, 2.4, "V", size=8, fontweight="bold")
finish(fig, ax, "t19_volt_43")

fig, ax = canvas((6.4, 8.2))
VAL = 3.4
dynamometer(ax, 0, 8.0, 5, 1, 5, 6.0, "Н", value=VAL)
yv = 6.7 - VAL / 5 * 6.0
cx, cy, rr = 3.6, yv, 1.95
clip = Circle((cx, cy), rr, fc="white", ec=INK, lw=LW, zorder=6)
ax.add_patch(clip)
for k in range(13, 23):
    v = k / 5
    y = cy - (v - VAL) * 2.1
    L = 0.75 if k % 5 == 0 else 0.4
    ln, = ax.plot([cx + 0.05, cx + 0.05 + L], [y, y], color=INK, lw=2.0 if k % 5 == 0 else 1.2, zorder=7)
    ln.set_clip_path(clip)
    if k % 5 == 0:
        ax.text(
            cx + 0.95, y, str(k // 5), ha="left", va="center", fontsize=FONT + 3, fontweight="bold", zorder=7)
ln, = ax.plot([cx - 0.6] * 2, [cy - 2, cy + 2], color=INK, lw=1.6, zorder=7)
ln.set_clip_path(clip)
pt = Polygon([(cx - 1.3, cy + 0.1), (cx + 0.3, cy + 0.1), (cx + 0.3, cy - 0.1), (cx - 1.3, cy - 0.1)], fc=ACCENT, ec=INK, lw=1.0, zorder=8)
ax.add_patch(pt)
pt.set_clip_path(clip)
ax.add_patch(Circle((-0.1, yv), 0.42, fc="none", ec=INK, lw=1.4, zorder=6))
wire(ax, (0.32, yv), (cx - rr, cy), lw=1.2)
finish(fig, ax, "t19_dyn_34")

fig, ax = canvas((9.0, 2.2))
s = 0.125
for i in range(20):
    ax.add_patch(Circle(((10 + 2.5 * (i + 0.5)) * s, 0.3 + 1.25 * s), 1.25 * s, fc="#cbd5e1", ec=INK, lw=1.2, zorder=3))
ax.add_patch(Rectangle((-0.3, -0.75), 76 * s + 0.3, 1.05, fc="#f8fafc", ec=INK, lw=1.4))
for mm in range(0, 71):
    L = 0.42 if mm % 10 == 0 else (0.3 if mm % 5 == 0 else 0.18)
    ax.plot([mm * s] * 2, [0.3, 0.3 - L], color=INK, lw=1.3 if mm % 10 == 0 else 0.7)
    if mm % 10 == 0:
        txt(ax, mm * s, -0.18, str(mm // 10) + (" см" if mm == 70 else ""), va="top", size=-2)
finish(fig, ax, "t19_balls_row")

p = Plot((0, 2.5), (0, 3.5), size=(5.6, 5.0), aspect="auto")
p.axes("V", "p")
p.xticks([1, 2], ["V₀", "2V₀"])
p.yticks([1, 3], ["p₀", "3p₀"])
for a, b in (((1, 1), (2, 3)), ((2, 3), (2, 1)), ((2, 1), (1, 1))):
    p.line([a, b])
    p.arrow_mid(a, b)
p.guide(1, 1)
p.guide(2, 3)
p.guide(2, 1, to_y=False)
p.point(1, 1, "1", dx=-0.06, dy=0.1, ha="right")
p.point(2, 3, "2", dx=0.07, dy=0.05)
p.point(2, 1, "3", dx=0.07, dy=0.05)
p.finish(out("t24_cycle_up"))
print("ok")
