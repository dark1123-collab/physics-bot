"""Рисунки к прототипам из сборника Демидовой 2027 (ЕГЭ №2, 11, 14, 19). Результат — tools/redraw/preview/."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from matplotlib.patches import FancyBboxPatch  # noqa: E402
from kit import (ACCENT, FONT, INK, LW, MUTED, Arc, Circle, Polygon, Rectangle,  # noqa: E402
                 arrow, canvas, dot, finish, out, wire)
from style import Plot, _arc_scale, dynamometer  # noqa: E402


def rng(a, b, s):
    n = round((b - a) / s)
    return [round(a + i * s, 6) for i in range(n + 1)]


# ═════════════ ЕГЭ №2: график a(F) ═════════════
p = Plot((0, 7), (0, 0.3), size=(6.4, 4.4), grid_x=rng(0, 7, 1), grid_y=rng(0, 0.3, 0.05), aspect="auto")
p.axes("F, Н", "a, м/с²")
p.xticks([2, 4, 6])
p.yticks([0.1, 0.2], ["0,1", "0,2"])
p.line([(0, 0), (6.8, 6.8 / 24)])
p.finish(out("t02_a_of_F"))

# ═════════════ ЕГЭ №11: график q(t) ═════════════
p = Plot((0, 5), (0, 1.0), size=(6.0, 4.4), grid_x=rng(0, 5, 1), grid_y=rng(0, 1.0, 0.2), aspect="auto")
p.axes("t, с", "q, Кл")
p.xticks([1, 2, 3, 4])
p.yticks([0.2, 0.4, 0.6, 0.8], ["0,2", "0,4", "0,6", "0,8"])
p.line([(0, 0), (4.5, 0.9)])
p.finish(out("t11_q_of_t"))

# ═════════════ ЕГЭ №14 ═════════════

# Бусинки: A (+2q) — C (середина) — B (+q)
fig, ax = canvas((5.2, 1.6))
wire(ax, (0, 0), (4.4, 0), lw=1.3, ls=(0, (5, 4)))
ax.add_patch(Circle((0, 0), 0.14, fc=ACCENT, ec=INK, lw=1.4, zorder=4))
ax.add_patch(Circle((4.4, 0), 0.14, fc=ACCENT, ec=INK, lw=1.4, zorder=4))
dot(ax, 2.2, 0)
ax.text(0, 0.3, "$+2q$", ha="center", va="bottom", fontsize=FONT + 1)
ax.text(4.4, 0.3, "$+q$", ha="center", va="bottom", fontsize=FONT + 1)
for x, nm in ((0, "A"), (2.2, "C"), (4.4, "B")):
    ax.text(x, -0.3, nm, ha="center", va="top", fontsize=FONT + 1, style="italic")
finish(fig, ax, "t14_beads_2q_q")

# Пластина внизу, линии напряжённости вверх; A и B на одной высоте, C над B
fig, ax = canvas((4.2, 4.4))
ax.add_patch(Rectangle((-1.9, -0.18), 3.8, 0.18, fc=MUTED, ec=INK, lw=1.4))
for x in (-1.2, -0.4, 0.4, 1.2):
    wire(ax, (x, 0), (x, 3.2), color=ACCENT, lw=1.8)
    arrow(ax, (x, 2.6), (x, 2.7), color=ACCENT, lw=0, ms=18)
ax.text(1.4, 3.05, "$\\vec{E}$", ha="left", va="center", fontsize=FONT + 3)
A_, B_, C_ = (-1.2, 0.9), (1.2, 0.9), (1.2, 2.1)
wire(ax, A_, B_, lw=1.2, ls=(0, (4, 3)))
wire(ax, A_, C_, lw=1.2, ls=(0, (4, 3)))
wire(ax, (1.2 - 0.18, 0.9), (1.2 - 0.18, 0.9 + 0.18), (1.2, 0.9 + 0.18), lw=1.0)
for q in (A_, B_, C_):
    dot(ax, *q, r=0.07)
for (x, y), nm, ha in ((A_, "A", "right"), (B_, "B", "left"), (C_, "C", "left")):
    ax.text(x + (-0.14 if ha == "right" else 0.14), y, nm, ha=ha, va="center", fontsize=FONT + 1, style="italic",
            bbox=dict(fc="white", ec="none", pad=0.5))
finish(fig, ax, "t14_plate_field_up")

# Незаряженное металлическое тело в однородном поле (линии вправо)
fig, ax = canvas((5.4, 3.0))
for y in (1.15, -1.15):
    wire(ax, (-2.6, y), (2.6, y), color=ACCENT, lw=1.8)
    arrow(ax, (2.3, y), (2.6, y), color=ACCENT, lw=0, ms=18)
ax.text(2.55, 1.3, "$\\vec{E}$", ha="right", va="bottom", fontsize=FONT + 3)
ax.add_patch(FancyBboxPatch((-1.6, -0.45), 3.2, 0.9, boxstyle="round,pad=0,rounding_size=0.45",
                            fc="#e5e7eb", ec=INK, lw=LW))
dot(ax, 0, 0.45)
dot(ax, -1.6, 0)
dot(ax, 1.6, 0)
dot(ax, 0, 0)
ax.text(0, 0.58, "A", ha="center", va="bottom", fontsize=FONT + 1, style="italic")
ax.text(-1.75, 0, "B", ha="right", va="center", fontsize=FONT + 1, style="italic")
ax.text(1.75, 0, "C", ha="left", va="center", fontsize=FONT + 1, style="italic")
ax.text(0.12, 0, "D", ha="left", va="center", fontsize=FONT + 1, style="italic")
finish(fig, ax, "t14_metal_body")

# ═════════════ ЕГЭ №19 ═════════════

# Комнатный термометр 0–50 °C, цена деления 1 °C, показание 19 °C
fig, ax = canvas((2.8, 7.6))
sy = 7.0 / 50
Y = lambda v: v * sy  # noqa: E731
ax.add_patch(FancyBboxPatch((-1.25, -1.45), 2.6, 9.55, boxstyle="round,pad=0,rounding_size=0.3",
                            fc="#f8fafc", ec=INK, lw=LW))
ax.add_patch(Circle((0, -0.85), 0.32, fc=ACCENT, ec=INK, lw=1.4, zorder=3))
ax.add_patch(Rectangle((-0.08, -0.6), 0.16, Y(19) + 0.6, fc=ACCENT, ec="none", zorder=3))
ax.add_patch(Rectangle((-0.08, -0.6), 0.16, Y(50) + 0.9, fc="none", ec=INK, lw=1.0, zorder=3))
for v in range(51):
    L = 0.42 if v % 10 == 0 else (0.3 if v % 5 == 0 else 0.18)
    ax.plot([0.18, 0.18 + L], [Y(v), Y(v)], color=INK, lw=1.4 if v % 10 == 0 else 0.8)
    if v % 10 == 0:
        ax.text(-0.25, Y(v), str(v), ha="right", va="center", fontsize=FONT - 1)
ax.text(-0.25, Y(50) + 0.6, "°C", ha="right", va="center", fontsize=FONT - 1)
finish(fig, ax, "t19_thermometer_19")

# Фрагмент шкалы амперметра 0,8…1 А (цена деления 0,01 А), стрелка — 0,88 А
fig, ax = canvas((6.0, 4.4))
cx, cy, R = 0, -3.2, 5.0
a0, a1 = 125, 55
_arc_scale(ax, cx, cy, R, a0, a1, 0.8, 1.0, 0.1, 10, fmt=lambda v: f"{v:.1f}".replace(".", ",").replace(",0", ""),
           label_r=R + 0.6)
t = math.radians(a0 + (a1 - a0) * (0.88 - 0.8) / 0.2)
ax.plot([cx + 2.2 * math.cos(t), cx + (R + 0.35) * math.cos(t)], [cy + 2.2 * math.sin(t), cy + (R + 0.35) * math.sin(t)],
        color=ACCENT, lw=2.6, solid_capstyle="round", zorder=5)
ax.text(-2.6, 2.4, "A", ha="center", va="center", fontsize=FONT + 8, fontweight="bold")
finish(fig, ax, "t19_ammeter_088")

# Динамометр 0–4 Н, цена деления 0,1 Н, показание 2,7 Н (с увеличенным фрагментом шкалы)
fig, ax = canvas((6.4, 8.2))
dynamometer(ax, 0, 8.0, 4, 1, 10, 6.0, "Н", value=2.7)
yv = 6.7 - 2.7 / 4 * 6.0
cx, cy, rr = 3.4, yv, 1.6
clip = Circle((cx, cy), rr, fc="white", ec=INK, lw=LW, zorder=6)
ax.add_patch(clip)
zoom = 4.0
for k in range(15, 40):
    v = k / 10
    y = cy - (v - 2.7) * 3.0
    L = 0.75 if k % 10 == 0 else (0.5 if k % 5 == 0 else 0.3)
    ln, = ax.plot([cx + 0.05, cx + 0.05 + L], [y, y], color=INK, lw=2.0 if k % 10 == 0 else 1.2, zorder=7)
    ln.set_clip_path(clip)
    if k % 10 == 0 and abs(y - cy) < rr - 0.2:
        tx = ax.text(cx + 0.9, y, str(k // 10), ha="left", va="center", fontsize=FONT + 3, fontweight="bold",
                     zorder=7)
        tx.set_clip_path(clip)
ln, = ax.plot([cx - 0.6, cx - 0.6], [cy - 2, cy + 2], color=INK, lw=1.6, zorder=7)
ln.set_clip_path(clip)
pt = Polygon([(cx - 1.3, cy + 0.12), (cx + 0.3, cy + 0.12), (cx + 0.3, cy - 0.12), (cx - 1.3, cy - 0.12)],
             fc=ACCENT, ec=INK, lw=1.0, zorder=8)
ax.add_patch(pt)
pt.set_clip_path(clip)
ax.add_patch(Circle((-0.1, yv), 0.42, fc="none", ec=INK, lw=1.4, zorder=6))
wire(ax, (0.32, yv), (cx - rr, cy), lw=1.2)
finish(fig, ax, "t19_dynamometer_27")

# Проволока, плотно намотанная на карандаш (20 витков), и линейка в миллиметрах: намотка от 10 до 25 мм
fig, ax = canvas((7.6, 2.8))
s = 0.25                                  # единиц рисунка на 1 мм
ax.add_patch(Rectangle((-0.4, 0.55), 36 * s + 0.4, 0.7, fc="#fde68a", ec=INK, lw=1.4))      # карандаш
ax.add_patch(Polygon([(36 * s, 0.55), (36 * s + 0.9, 0.9), (36 * s, 1.25)], fc="#f5deb3", ec=INK, lw=1.4))
ax.add_patch(Polygon([(36 * s + 0.6, 0.79), (36 * s + 0.9, 0.9), (36 * s + 0.6, 1.01)], fc=INK, ec=INK))
x1, x2, n = 10 * s, 25 * s, 20
w = (x2 - x1) / n
for i in range(n):
    xa = x1 + i * w
    ax.add_patch(Rectangle((xa, 0.47), w, 0.86, fc="#b45309", ec=INK, lw=0.8, zorder=3))
ax.add_patch(Rectangle((-0.4, -0.75), 36 * s + 0.4, 1.05, fc="#f8fafc", ec=INK, lw=1.4))     # линейка
for mm in range(0, 36):
    x = mm * s
    L = 0.42 if mm % 10 == 0 else (0.3 if mm % 5 == 0 else 0.18)
    ax.plot([x, x], [0.3, 0.3 - L], color=INK, lw=1.3 if mm % 10 == 0 else 0.8)
    if mm % 10 == 0:
        ax.text(x, -0.25, str(mm // 10), ha="center", va="top", fontsize=FONT - 1)
ax.text(35 * s, -0.25, "см", ha="center", va="top", fontsize=FONT - 2, color=MUTED)
finish(fig, ax, "t19_wire_turns")
print("ok")
