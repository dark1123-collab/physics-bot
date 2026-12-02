"""Блок 5: ЕГЭ №21–22 (условия и рисунки к решениям). Результат — tools/redraw/preview/."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib.pyplot as plt  # noqa: E402
from kit import (ACCENT, FONT, INK, LW, METAL, MUTED, OIL, WATER, Arc, Circle, Ellipse, Polygon,  # noqa: E402
                 Rectangle, arrow, battery, canvas, cap, coil, dim, diode, dot, electrometer, finish, force,
                 hatch_line, lamp, meter, out, resistor, save, slider, term, txt, vessel, wire)
from style import Plot, block  # noqa: E402

GREEN = "#16a34a"


def rng(a, b, s):
    n = round((b - a) / s)
    return [round(a + i * s, 6) for i in range(n + 1)]


# ═════════════ ЕГЭ №21 ═════════════

# Источник, вольтметр на его зажимах, амперметр; R₁ ∥ реостат R₂ (левый конец + ползунок снизу)
fig, ax = canvas((6.0, 3.6))
battery(ax, 0, 1.25, vertical=True, plus="top")
wire(ax, (0, 1.34), (0, 2.5), (1.7, 2.5))
meter(ax, 2.0, 2.5, "A")
wire(ax, (2.3, 2.5), (3.4, 2.5))
resistor(ax, 4.0, 2.5, w=1.1)
wire(ax, (4.55, 2.5), (5.2, 2.5), (5.2, 0), (0, 0), (0, 1.16))
txt(ax, 4.0, 2.82, "$R_1$", va="bottom", size=1)
wire(ax, (2.8, 2.5), (2.8, 1.5), (3.45, 1.5))
resistor(ax, 4.0, 1.5, w=1.1)
txt(ax, 4.75, 1.62, "$R_2$", ha="left", va="bottom", size=1)
wire(ax, (4.1, 0.85), (5.2, 0.85))
slider(ax, 4.1, 0.85, 1.29)
wire(ax, (1.0, 2.5), (1.0, 1.55))
meter(ax, 1.0, 1.25, "V")
wire(ax, (1.0, 0.95), (1.0, 0))
for p in ((1.0, 2.5), (1.0, 0), (2.8, 2.5), (5.2, 0.85)):
    dot(ax, *p)
finish(fig, ax, "t21_ammeter_voltmeter_rheostat")

# I(U): от 8 А при U = 0 до 0 при 40 В
p = Plot((0, 40), (0, 8), size=(5.6, 4.4), grid_x=rng(0, 40, 5), grid_y=rng(0, 8, 1))
p.axes("U, В", "I, А")
p.xticks([10, 20, 30, 40])
p.yticks([2, 4, 6, 8])
p.line([(0, 8), (40, 0)])
p.finish(out("t21_battery_graph"))

# Электрометр: нижняя пластина на стержне (+), верхняя соединена с заземлённым корпусом (−), вдвигают стекло
fig, ax = canvas((5.6, 5.4))
electrometer(ax, 0, 0, angle=28)
P0 = 0.35
ax.add_patch(Ellipse((0, 1.55 + P0), 2.4, 0.36, fc=METAL, ec=INK, lw=1.8, zorder=5))
wire(ax, (0, 1.05), (0, 1.4 + P0), lw=2.4, z=4)
ax.add_patch(Ellipse((0, 2.55 + P0), 2.4, 0.36, fc=METAL, ec=INK, lw=1.8, zorder=5))
wire(ax, (0, 2.7 + P0), (0, 3.6 + P0), lw=4, color="#94a3b8", z=4)
txt(ax, 0.2, 3.45 + P0, "изолирующая ручка", ha="left", size=-4, color=MUTED)
for i in range(5):
    txt(ax, -0.8 + i * 0.4, 1.55 + P0, "+", size=-1)
    txt(ax, -0.8 + i * 0.4, 2.55 + P0, "−", size=-1)
wire(ax, (1.2, 2.55 + P0), (1.8, 2.55 + P0), (1.8, -0.3), (0.72, -0.3), lw=1.6)
dot(ax, 0.72, -0.3)
wire(ax, (1.8, -0.3), (1.8, -1.5), lw=1.6)
for k, w in enumerate((0.5, 0.33, 0.16)):
    wire(ax, (1.8 - w, -1.5 - k * 0.12), (1.8 + w, -1.5 - k * 0.12), lw=1.8)
ax.add_patch(Rectangle((-2.75, 1.83 + P0), 1.45, 0.42, fc="#e0f2fe", ec=INK, lw=1.4, zorder=5))
txt(ax, -2.025, 2.04 + P0, "стекло", size=-3)
arrow(ax, (-3.75, 2.04 + P0), (-2.85, 2.04 + P0), color=ACCENT, lw=2.0, ms=16)
finish(fig, ax, "t21_capacitor_glass")

# Кольцо на нитях у торца катушки; катушка — через реостат к источнику
fig, ax = canvas((6.4, 4.6))
wire(ax, (-0.9, 3.9), (0.5, 3.9), lw=3)
wire(ax, (-0.55, 3.9), (0, 2.75), lw=1.0)
wire(ax, (0.15, 3.9), (0, 2.75), lw=1.0)
ax.add_patch(Ellipse((0, 2.0), 0.38, 1.5, fc="none", ec=INK, lw=LW + 1.6, zorder=4))
wire(ax, (-0.8, 2.0), (5.0, 2.0), color=MUTED, lw=1.0, ls=(0, (5, 4)))
for i in range(8):
    ax.add_patch(Ellipse((1.2 + i * 0.32, 2.0), 0.36, 1.3, fc="none", ec=INK, lw=1.6, zorder=3))
wire(ax, (1.2, 1.35), (1.2, 0), (1.55, 0))
resistor(ax, 2.2, 0, w=1.3)
txt(ax, 2.2, -0.32, "R", va="top", size=1, style="italic")
wire(ax, (2.4, 0.7), (3.2, 0.7), (3.2, 0), (3.41, 0))
slider(ax, 2.4, 0.7, 0.21)
battery(ax, 3.5, 0, plus="left")
txt(ax, 3.5, -0.45, "ℰ, r", va="top", size=1)
wire(ax, (3.59, 0), (3.9, 0), (3.9, 1.35), (3.44, 1.35))
finish(fig, ax, "t21_coil_ring")


def heater_vessel(ax, x1, x2, y0, top, level):
    ax.add_patch(Rectangle((x1, y0), x2 - x1, level - y0, fc=WATER, ec="none", zorder=0))
    wire(ax, (x1, top), (x1, y0), (x2, y0), (x2, top), lw=5, color="#94a3b8", z=0)


# Нагреватель: R₂ и R₁ в воде; середина — к клемме U; ключ К подключает R₂ параллельно R₁
fig, ax = canvas((6.4, 4.6))
heater_vessel(ax, 0, 6.0, 0, 3.0, 2.0)
wire(ax, (0.7, 0.6), (1.25, 0.6))
resistor(ax, 1.8, 0.6)
txt(ax, 1.8, 0.92, "$R_2$", va="bottom", size=1)
wire(ax, (2.35, 0.6), (3.85, 0.6))
resistor(ax, 4.4, 0.6)
txt(ax, 4.4, 0.92, "$R_1$", va="bottom", size=1)
wire(ax, (4.95, 0.6), (5.3, 0.6), (5.3, 4.0), (0.7, 4.0), (0.7, 2.55))
dot(ax, 0.7, 2.55)
wire(ax, (0.7, 0.6), (0.7, 1.75))
dot(ax, 0.7, 1.75)
wire(ax, (0.7, 1.75), (0.42, 2.45))
txt(ax, 0.3, 2.1, "К", ha="right", size=0)
dot(ax, 3.1, 0.6)
wire(ax, (3.1, 0.6), (3.1, 3.3), (3.6, 3.3))
term(ax, 3.7, 3.3)
term(ax, 4.3, 3.3)
txt(ax, 4.0, 3.5, "U", va="bottom", size=2, style="italic")
wire(ax, (4.39, 3.3), (5.3, 3.3))
dot(ax, 5.3, 3.3)
finish(fig, ax, "t21_heater_key_closed")


def u_loop(name, parts, width=2.6):
    """Клеммы U сверху, снизу — параллельные ветви (parts — список списков подписей резисторов)."""
    fig, ax = canvas((3.6, 1.6 + 1.1 * len(parts)))
    term(ax, width / 2 - 0.3, 0)
    term(ax, width / 2 + 0.3, 0)
    txt(ax, width / 2, 0.2, "U", va="bottom", size=2, style="italic")
    wire(ax, (width / 2 - 0.39, 0), (0, 0), (0, -1.1 * len(parts)))
    wire(ax, (width / 2 + 0.39, 0), (width, 0), (width, -1.1 * len(parts)))
    for i, row in enumerate(parts):
        y = -1.1 * (i + 1)
        n = len(row)
        seg = width / n
        wire(ax, (0, y), (width, y))
        for j, lb in enumerate(row):
            xc = seg * (j + 0.5)
            resistor(ax, xc, y, w=min(0.9, seg * 0.75))
            txt(ax, xc, y + 0.3, lb, va="bottom", size=1)
        if len(parts) > 1 and i < len(parts) - 1:
            dot(ax, 0, y)
            dot(ax, width, y)
    finish(fig, ax, name)


u_loop("t21_heater_key_closed_s0", [["$R_1$"], ["$R_2$"]])
u_loop("t21_heater_key_closed_s1", [["$R_1$"]])
u_loop("t21_heater_key_positions_s0", [["$R_1$", "$R_2$"]])
u_loop("t21_heater_key_positions_s1", [["$R_1$"]])

# Ключ К: 1 — R₁ и R₂ последовательно (рис. а), 2 — R₂ замкнута накоротко (рис. б)
fig, ax = canvas((9.2, 4.0))
for x0, pos, cap_ in ((0, 1, "Рис. а"), (5.0, 2, "Рис. б")):
    heater_vessel(ax, x0, x0 + 4.0, 0, 2.1, 1.6)
    wire(ax, (x0 + 0.45, 0.8), (x0 + 0.62, 0.8))
    resistor(ax, x0 + 1.15, 0.8, w=1.05)
    txt(ax, x0 + 1.15, 1.08, "$R_1$", va="bottom", size=1)
    wire(ax, (x0 + 1.68, 0.8), (x0 + 2.32, 0.8))
    resistor(ax, x0 + 2.85, 0.8, w=1.05)
    txt(ax, x0 + 2.85, 1.08, "$R_2$", va="bottom", size=1)
    wire(ax, (x0 + 3.38, 0.8), (x0 + 3.55, 0.8), (x0 + 3.55, 2.5), (x0 + 4.3, 2.5), (x0 + 4.3, 3.2), (x0 + 2.75, 3.2))
    wire(ax, (x0 + 0.45, 0.8), (x0 + 0.45, 2.5), (x0 - 0.3, 2.5), (x0 - 0.3, 3.2), (x0 + 0.71, 3.2))
    term(ax, x0 + 0.8, 3.2)
    term(ax, x0 + 1.4, 3.2)
    txt(ax, x0 + 1.1, 3.4, "U", va="bottom", size=2, style="italic")
    wire(ax, (x0 + 1.49, 3.2), (x0 + 2.0, 3.2))
    dot(ax, x0 + 2.0, 3.2)
    dot(ax, x0 + 2.75, 3.2)
    dot(ax, x0 + 2.0, 2.55)
    wire(ax, (x0 + 2.0, 2.55), (x0 + 2.0, 0.8))
    dot(ax, x0 + 2.0, 0.8)
    txt(ax, x0 + 2.75, 3.4, "1", va="bottom", size=0)
    txt(ax, x0 + 1.82, 2.55, "2", ha="right", size=0)
    if pos == 1:
        wire(ax, (x0 + 2.0, 3.2), (x0 + 2.72, 3.32))
    else:
        wire(ax, (x0 + 2.0, 3.2), (x0 + 2.12, 2.6))
    txt(ax, x0 + 2.25, 2.85, "К", ha="left", size=-1)
    txt(ax, x0 + 2.0, -0.3, cap_, va="top", size=0)
finish(fig, ax, "t21_heater_key_positions")

# Два одинаковых источника, ключ К; лампа с R ∥ диод (проводит сверху вниз); снизу R
fig, ax = canvas((5.2, 6.4))
wire(ax, (1.0, 3.2), (1.0, 5.0), (2.11, 5.0))
battery(ax, 2.2, 5.0, plus="right")
txt(ax, 2.0, 5.42, "−", size=1)
txt(ax, 2.42, 5.42, "+", size=1)
wire(ax, (2.29, 5.0), (3.0, 5.0), (3.0, 4.3))
dot(ax, 3.0, 4.3)
txt(ax, 3.2, 4.3, "2", ha="left", size=0)
dot(ax, 1.0, 3.8)
wire(ax, (1.0, 3.8), (1.81, 3.8))
battery(ax, 1.9, 3.8, plus="left")
txt(ax, 1.7, 4.22, "+", size=1)
txt(ax, 2.12, 4.22, "−", size=1)
wire(ax, (1.99, 3.8), (2.55, 3.8))
dot(ax, 2.55, 3.8)
txt(ax, 2.55, 3.55, "1", va="top", size=0)
dot(ax, 3.0, 3.8)
wire(ax, (3.0, 3.8), (2.6, 3.8))
ax.add_patch(Arc((3.0, 3.8), 0.9, 0.9, theta1=95, theta2=170, color=INK, lw=1.2))
arrow(ax, (2.66, 4.07), (2.98, 4.25), lw=1.2, ms=12)
txt(ax, 3.2, 3.8, "К", ha="left", size=0)
wire(ax, (3.0, 3.8), (3.0, 0), (2.55, 0))
resistor(ax, 2.0, 0)
txt(ax, 2.0, 0.3, "R", va="bottom", size=1, style="italic")
wire(ax, (1.45, 0), (1.0, 0), (1.0, 0.6))
dot(ax, 1.0, 3.2)
dot(ax, 1.0, 0.6)
wire(ax, (0.4, 3.2), (1.6, 3.2))
wire(ax, (0.4, 0.6), (1.6, 0.6))
wire(ax, (0.4, 3.2), (0.4, 2.85))
lamp(ax, 0.4, 2.55)
wire(ax, (0.4, 2.25), (0.4, 1.85))
resistor(ax, 0.4, 1.35, vertical=True, w=1.0)
txt(ax, 0.1, 1.35, "R", ha="right", size=1, style="italic")
wire(ax, (0.4, 0.85), (0.4, 0.6))
wire(ax, (1.6, 3.2), (1.6, 0.6))
diode(ax, 1.6, 1.9, "down")
finish(fig, ax, "t21_lamp_diode_key")

# Решение: положение 1 — источник и R; положение 2 — источник, лампа R и два R
fig, ax = canvas((3.6, 2.4))
wire(ax, (0, 0), (0, 1.4), (1.21, 1.4))
battery(ax, 1.3, 1.4, plus="left")
txt(ax, 1.1, 1.82, "+", size=1)
txt(ax, 1.52, 1.82, "−", size=1)
txt(ax, 1.3, 0.95, "ℰ", va="top", size=1)
wire(ax, (1.39, 1.4), (2.6, 1.4), (2.6, 0), (1.85, 0))
resistor(ax, 1.3, 0)
txt(ax, 1.3, -0.3, "R", va="top", size=1, style="italic")
wire(ax, (0.75, 0), (0, 0))
finish(fig, ax, "t21_lamp_diode_key_s0")

fig, ax = canvas((4.4, 2.6))
wire(ax, (0, 1.0), (0, 1.6), (1.71, 1.6))
battery(ax, 1.8, 1.6, plus="right")
txt(ax, 1.6, 2.02, "−", size=1)
txt(ax, 2.02, 2.02, "+", size=1)
txt(ax, 2.05, 1.2, "ℰ", ha="left", size=1)
wire(ax, (1.89, 1.6), (3.6, 1.6), (3.6, 0), (3.25, 0))
resistor(ax, 2.7, 0)
txt(ax, 2.7, -0.3, "R", va="top", size=1, style="italic")
wire(ax, (2.15, 0), (1.65, 0))
resistor(ax, 1.1, 0)
txt(ax, 1.1, -0.3, "R", va="top", size=1, style="italic")
wire(ax, (0.55, 0), (0, 0), (0, 0.4))
lamp(ax, 0, 0.7)
txt(ax, -0.4, 0.7, "R", ha="right", size=1, style="italic")
finish(fig, ax, "t21_lamp_diode_key_s1")


def axes_small(ax, x0, y0, w, h, xl="t", yl=None, zero=True):
    arrow(ax, (x0, y0), (x0 + w, y0), lw=1.4, ms=13)
    arrow(ax, (x0, y0), (x0, y0 + h), lw=1.4, ms=13)
    txt(ax, x0 + w, y0 - 0.12, xl, va="top", size=0, style="italic")
    if yl:
        txt(ax, x0 + 0.1, y0 + h, yl, ha="left", va="center", size=0)
    if zero:
        txt(ax, x0 - 0.1, y0 - 0.1, "0", ha="right", va="top", size=-1)


# Рис. а — лампа ∥ катушка; рис. б — I(t): растёт до t₀, затем постоянный; ниже — пустые оси «Яркость»
fig, ax = canvas((8.4, 6.0))
wire(ax, (-0.5, 0), (4.0, 0))
dot(ax, 0.2, 0)
dot(ax, 3.4, 0)
arrow(ax, (0.45, 0), (0.85, 0), lw=1.6, ms=14)
txt(ax, 0.6, 0.2, "I", va="bottom", size=1, style="italic")
coil(ax, 1.15, 2.45, 0)
wire(ax, (0.2, 0), (1.15, 0))
wire(ax, (2.45, 0), (3.4, 0))
txt(ax, 1.8, 0.62, "L", va="bottom", size=1, style="italic")
wire(ax, (0.2, 0), (0.2, 1.4), (1.5, 1.4))
lamp(ax, 1.8, 1.4)
wire(ax, (2.1, 1.4), (3.4, 1.4), (3.4, 0))
txt(ax, 1.8, 1.8, "Л", va="bottom", size=0)
txt(ax, 1.8, -0.6, "а)", va="top", size=0)
axes_small(ax, 5.2, -0.2, 3.0, 2.2, yl="I")
wire(ax, (5.2, 0.6), (6.5, 1.4), (7.9, 1.4), color=ACCENT, lw=LW + 0.4, z=4)
wire(ax, (6.5, -0.2), (6.5, 1.8), color=MUTED, lw=1.1, ls=(0, (4, 3)))
txt(ax, 6.5, -0.32, "$t_0$", va="top", size=0)
txt(ax, 6.6, -0.9, "б)", va="top", size=0)
axes_small(ax, 2.0, -4.0, 3.2, 2.2, yl="Яркость")
wire(ax, (3.3, -4.0), (3.3, -2.0), color=MUTED, lw=1.1, ls=(0, (4, 3)))
txt(ax, 3.3, -4.12, "$t_0$", va="top", size=0)
finish(fig, ax, "t21_lamp_parallel_coil")

fig, ax = canvas((4.2, 2.8))
axes_small(ax, 0, 0, 3.4, 2.2, yl="Яркость", zero=False)
wire(ax, (0, 1.5), (1.3, 1.5), color=ACCENT, lw=LW + 0.4, z=4)
wire(ax, (1.3, 0), (3.1, 0), color=ACCENT, lw=LW + 0.6, z=4)
wire(ax, (1.3, 0), (1.3, 1.5), color=MUTED, lw=1.1, ls=(0, (4, 3)))
for p in ((0, 1.5), (1.3, 1.5), (1.3, 0)):
    dot(ax, *p, color=ACCENT)
txt(ax, 1.3, -0.15, "$t_0$", va="top", size=0)
txt(ax, -0.1, -0.1, "0", ha="right", va="top", size=-1)
finish(fig, ax, "t21_lamp_parallel_coil_s0")


def plates_circuit(ax, sol=False):
    """Пластины ∥ R; реостат (левый конец + ползунок сверху) и источник («+» снизу) последовательно."""
    wire(ax, (0, 1.9), (0, 2.6), (2.0, 2.6))
    wire(ax, (-0.45, 1.9), (0.45, 1.9), lw=LW + 0.6)
    wire(ax, (-0.45, 0.7), (0.45, 0.7), lw=LW + 0.6)
    wire(ax, (0, 0.7), (0, 0), (3.8, 0), (3.8, 1.21))
    dot(ax, 0, 1.3, r=0.09)
    resistor(ax, 2.6, 2.6, w=1.1, fc="white")
    wire(ax, (1.3, 2.6), (1.3, 1.85))
    resistor(ax, 1.3, 1.3, vertical=True)
    txt(ax, 1.55, 1.3, "R", ha="left", size=1, style="italic")
    wire(ax, (1.3, 0.75), (1.3, 0))
    dot(ax, 1.3, 2.6)
    dot(ax, 1.3, 0)
    wire(ax, (2.7, 3.3), (3.8, 3.3), (3.8, 1.39))
    slider(ax, 2.7, 3.3, 2.81)
    battery(ax, 3.8, 1.3, vertical=True, plus="bottom")
    txt(ax, 4.25, 1.2, "ℰ, r", ha="left", size=1)
    if not sol:
        txt(ax, -0.6, 1.3, "m, q", ha="right", size=1, style="italic")
    else:
        txt(ax, -0.65, 2.05, "−", size=2, color=ACCENT)
        txt(ax, -0.65, 0.55, "+", size=2, color="#dc2626")
        arrow(ax, (-1.4, 0.85), (-1.4, 1.75), lw=1.8, ms=16)
        txt(ax, -1.6, 1.3, "$\\vec{E}$", ha="right", size=2)
        force(ax, 0, 1.3, 0, 0.45, "$\\vec{F}$", lx=0.15, ly=-0.1, lw=1.8)
        force(ax, 0, 1.3, 0, -0.45, "$m\\vec{g}$", lx=0.15, ly=0.1, lw=1.8)
        arrow(ax, (3.1, 3.6), (2.3, 3.6), lw=1.8, ms=16)


fig, ax = canvas((5.4, 4.0))
plates_circuit(ax)
finish(fig, ax, "t21_plates_rheostat")
fig, ax = canvas((5.8, 4.2))
plates_circuit(ax, sol=True)
finish(fig, ax, "t21_plates_rheostat_s0")


def crossed_fields(name, sol=False):
    fig, ax = canvas((4.8, 3.8))
    for y in (0, 1.5, 3.0):
        arrow(ax, (0, y), (3.4, y), lw=1.6, ms=16)
    txt(ax, 3.3, 3.15, "$\\vec{E}$", va="bottom", size=3)
    for x, y in ((0.5, 2.25), (2.6, 2.25), (0.5, 0.75), (2.6, 0.75)):
        ax.add_patch(Circle((x, y), 0.22, fc="white", ec=INK, lw=1.6, zorder=3))
        d = 0.155
        ax.plot([x - d, x + d], [y - d, y + d], color=INK, lw=1.4, zorder=4)
        ax.plot([x - d, x + d], [y + d, y - d], color=INK, lw=1.4, zorder=4)
    txt(ax, 0.15, 2.25, "$\\vec{B}$", ha="right", size=3)
    wire(ax, (1.55, -0.3), (1.55, 3.3), color=MUTED, lw=1.0, ls=(0, (4, 4)))
    force(ax, 1.55, 0.75, 0, 1.1, "$\\vec{v}$", lx=0.12, ly=-0.1, color=ACCENT)
    dot(ax, 1.55, 0.75, r=0.1, color=ACCENT)
    txt(ax, 1.72, 0.6, "p", ha="left", va="top", size=1, style="italic")
    if sol:
        force(ax, 1.55, 0.75, -0.75, 0, "$\\vec{F}_л$", lx=0.22, ly=0.3, ha="center", lw=2.0)
        force(ax, 1.55, 0.75, 0.75, 0, "$\\vec{F}_э$", lx=-0.22, ly=0.3, ha="center", lw=2.0)
    finish(fig, ax, name)


crossed_fields("t21_proton_crossed_fields")
crossed_fields("t21_proton_crossed_fields_s0", sol=True)


def sphere_cavity(name, sol=False):
    fig, ax = canvas((4.6, 4.6))
    ax.add_patch(Circle((0, 0), 2.0, fc=METAL, ec=INK, lw=LW, zorder=1))
    cy = -0.8
    ax.add_patch(Circle((0, cy), 0.95, fc="white", ec=INK, lw=LW, zorder=2))
    dot(ax, 0, cy, r=0.07)
    if not sol:
        txt(ax, 0.12, cy - 0.05, "q", ha="left", va="top", size=1, style="italic")
        finish(fig, ax, name)
        return
    for k in range(8):
        a = math.radians(k * 45)
        arrow(ax, (0.12 * math.cos(a), cy + 0.12 * math.sin(a)), (0.82 * math.cos(a), cy + 0.82 * math.sin(a)),
              lw=1.4, ms=12)
        arrow(ax, (2.0 * math.cos(a), 2.0 * math.sin(a)), (2.8 * math.cos(a), 2.8 * math.sin(a)), lw=1.4, ms=12)
    txt(ax, 0, 1.25, "E = 0", size=1)
    finish(fig, ax, name)


sphere_cavity("t21_sphere_cavity_field")
sphere_cavity("t21_sphere_cavity_field_s0", sol=True)

# Два контура: клеммы U, резистор R к контакту 2, ключ К (1 — к источнику), конденсатор C₁ (d больше) / C₂
fig, ax = canvas((7.8, 3.8))
for x0, gap, lb in ((0, 0.6, "$C_1$"), (4.2, 0.2, "$C_2$")):
    wire(ax, (x0 + 0.9, 3.0), (x0, 3.0), (x0, 0), (x0 + 1.2 - gap / 2, 0))
    term(ax, x0 + 1.0, 3.0)
    term(ax, x0 + 1.6, 3.0)
    txt(ax, x0 + 1.3, 3.2, "U", va="bottom", size=2, style="italic")
    wire(ax, (x0 + 1.69, 3.0), (x0 + 2.6, 3.0), (x0 + 2.6, 2.0))
    dot(ax, x0 + 2.6, 2.0)
    txt(ax, x0 + 2.8, 2.05, "1", ha="left", size=0)
    dot(ax, x0, 1.4)
    wire(ax, (x0, 1.4), (x0 + 0.55, 1.4))
    resistor(ax, x0 + 1.1, 1.4)
    txt(ax, x0 + 1.1, 1.7, "R", va="bottom", size=1, style="italic")
    wire(ax, (x0 + 1.65, 1.4), (x0 + 2.15, 1.4))
    dot(ax, x0 + 2.15, 1.4)
    txt(ax, x0 + 2.15, 1.15, "2", va="top", size=0)
    dot(ax, x0 + 2.6, 1.4)
    wire(ax, (x0 + 2.6, 1.4), (x0 + 2.6, 1.95))
    ax.add_patch(Arc((x0 + 2.6, 1.4), 0.9, 0.9, theta1=100, theta2=170, color=INK, lw=1.2))
    arrow(ax, (x0 + 2.46, 1.84), (x0 + 2.18, 1.58), lw=1.2, ms=12)
    txt(ax, x0 + 2.85, 1.55, "К", ha="left", size=0)
    wire(ax, (x0 + 2.6, 1.4), (x0 + 2.6, 0), (x0 + 1.2 + gap / 2, 0))
    cap(ax, x0 + 1.2, 0, gap=gap, h=0.8)
    txt(ax, x0 + 0.55, 0.45, lb, ha="right", size=1)
finish(fig, ax, "t21_two_capacitors_heat")


def electrometers(name, sign, caps):
    fig, ax = canvas((8.6, 4.4))
    for i, (x0, cap_) in enumerate(zip((0, 4.8), caps)):
        deflect = 0 if i == 0 else 30
        electrometer(ax, x0, 0, angle=deflect, num="1")
        electrometer(ax, x0 + 2.0, 0, angle=deflect, num="2")
        wire(ax, (x0 - 0.1, 1.5), (x0 + 2.1, 1.5), lw=2.6, z=5)
        ax.add_patch(Rectangle((x0 + 0.92, 1.42), 0.16, 0.55, fc="#94a3b8", ec=INK, lw=1.0, zorder=6))
        txt(ax, x0 + 1.0, -1.95, cap_, va="top", size=0)
        if i == 1:
            sx, sy, a = x0 - 1.1, 1.6, math.radians(50)
            L, W = 1.5, 0.22
            ux, uy, nx, ny = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
            pts = [(sx + nx * W / 2, sy + ny * W / 2), (sx + ux * L + nx * W / 2, sy + uy * L + ny * W / 2),
                   (sx + ux * L - nx * W / 2, sy + uy * L - ny * W / 2), (sx - nx * W / 2, sy - ny * W / 2)]
            ax.add_patch(Polygon(pts, fc="#f8fafc", ec=INK, lw=1.6, zorder=6))
            for k in range(3):
                t = 0.3 + k * 0.35
                txt(ax, sx + ux * L * t * 1.0 - nx * 0.33, sy + uy * L * t - ny * 0.33, sign, size=0)
    finish(fig, ax, name)


electrometers("t21_two_electrometers_neg", "−", ("Рис. а", "Рис. б"))
electrometers("t21_two_electrometers_pos", "+", ("Рис. 1", "Рис. 2"))


def lamp_branch(ax, x, top, bot, d_dir, d_lab, l_lab, lab_side=-1):
    wire(ax, (x, top), (x, bot))
    diode(ax, x, top - 0.6, d_dir)
    lamp(ax, x, bot + 1.2)
    ha = "right" if lab_side < 0 else "left"
    txt(ax, x + lab_side * 0.4, top - 0.6, d_lab, ha=ha, size=0)
    txt(ax, x + lab_side * 0.45, bot + 1.2, l_lab, ha=ha, size=0)


# Два источника, R, лампы Л1/Л2 с диодами Д1/Д2, ключ К
fig, ax = canvas((6.0, 4.8))
wire(ax, (0, 4.0), (4.0, 4.0))
wire(ax, (0, 0), (4.0, 0))
lamp_branch(ax, 0, 4.0, 0, "down", "Д2", "Л2", -1)
lamp_branch(ax, 4.0, 4.0, 0, "up", "Д1", "Л1", 1)
for x in (1.3, 2.4):
    dot(ax, x, 4.0)
wire(ax, (1.3, 4.0), (1.3, 3.75))
resistor(ax, 1.3, 3.25, vertical=True, w=0.9)
txt(ax, 1.55, 3.3, "R", ha="left", size=1, style="italic")
wire(ax, (1.3, 2.8), (1.3, 2.59))
battery(ax, 1.3, 2.5, vertical=True, plus="top")
txt(ax, 0.9, 2.4, "ℰ, r", ha="right", size=0)
wire(ax, (1.3, 2.41), (1.3, 1.6))
dot(ax, 1.3, 1.6)
txt(ax, 1.1, 1.6, "1", ha="right", size=0)
wire(ax, (2.4, 4.0), (2.4, 3.09))
battery(ax, 2.4, 3.0, vertical=True, plus="bottom")
txt(ax, 2.8, 3.05, "ℰ, r", ha="left", size=0)
wire(ax, (2.4, 2.91), (2.4, 1.6))
dot(ax, 2.4, 1.6)
txt(ax, 2.6, 1.6, "2", ha="left", size=0)
dot(ax, 1.85, 1.05)
wire(ax, (1.85, 1.05), (1.34, 1.56))
txt(ax, 2.05, 1.05, "К", ha="left", size=0)
wire(ax, (1.85, 1.05), (1.85, 0))
dot(ax, 1.85, 0)
finish(fig, ax, "t21_two_sources_lamps")

# Решение: как работает диод
fig, ax = canvas((7.0, 1.6))
wire(ax, (0, 0), (2.4, 0))
diode(ax, 1.2, 0, "right", s=0.45)
arrow(ax, (0.2, 0), (0.65, 0), lw=1.8, ms=16)
arrow(ax, (1.65, 0), (2.1, 0), lw=1.8, ms=16)
txt(ax, 0.42, -0.2, "I", va="top", size=1, style="italic")
txt(ax, 1.88, -0.2, "I", va="top", size=1, style="italic")
txt(ax, 1.2, 0.55, "ток проходит", va="bottom", size=-2, color=MUTED)
wire(ax, (3.8, 0), (6.2, 0))
diode(ax, 5.0, 0, "right", s=0.45)
for x in (4.3, 5.7):
    ax.plot([x - 0.12, x + 0.12], [-0.12, 0.12], color="#dc2626", lw=2)
    ax.plot([x - 0.12, x + 0.12], [0.12, -0.12], color="#dc2626", lw=2)
arrow(ax, (5.45, -0.45), (4.55, -0.45), lw=1.8, ms=16)
txt(ax, 5.0, -0.6, "I", va="top", size=1, style="italic")
txt(ax, 5.0, 0.55, "ток не проходит", va="bottom", size=-2, color=MUTED)
finish(fig, ax, "t21_two_sources_lamps_s0")


def cur(ax, p1, p2, lab, lx=0.0, ly=0.0, ha="center", va="center"):
    m = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2)
    e = (m[0] + (p2[0] - p1[0]) * 0.02, m[1] + (p2[1] - p1[1]) * 0.02)
    arrow(ax, m, e, color=GREEN, lw=0, ms=18)
    txt(ax, m[0] + lx, m[1] + ly, lab, ha=ha, va=va, size=1, color=GREEN)


# Положение 1: ток I₁ через R, Д2, Л2
fig, ax = canvas((4.4, 4.6))
wire(ax, (0, 4.0), (1.8, 4.0), (1.8, 3.75))
resistor(ax, 1.8, 3.25, vertical=True, w=0.9)
txt(ax, 2.05, 3.3, "R", ha="left", size=1, style="italic")
wire(ax, (1.8, 2.8), (1.8, 2.59))
battery(ax, 1.8, 2.5, vertical=True, plus="top")
txt(ax, 2.25, 2.45, "ℰ, r", ha="left", size=0)
wire(ax, (1.8, 2.41), (1.8, 1.6), (2.5, 1.6))
dot(ax, 2.5, 1.6)
txt(ax, 2.5, 1.8, "1", va="bottom", size=0)
wire(ax, (2.5, 1.6), (2.9, 1.3), (2.9, 0), (0, 0))
lamp_branch(ax, 0, 4.0, 0, "down", "Д2", "Л2", 1)
cur(ax, (1.8, 4.0), (0, 4.0), "$I_1$", ly=0.28)
cur(ax, (0, 0.9), (0, 0), "$I_1$", lx=-0.3)
cur(ax, (0, 0), (2.9, 0), "$I_1$", ly=-0.3)
finish(fig, ax, "t21_two_sources_lamps_s1")

# Положение 2: ток I₂ через Л1, Д1
fig, ax = canvas((4.4, 4.6))
wire(ax, (0.6, 4.0), (3.0, 4.0))
wire(ax, (0.6, 4.0), (0.6, 2.59))
battery(ax, 0.6, 2.5, vertical=True, plus="bottom")
txt(ax, 1.0, 2.6, "ℰ, r", ha="left", size=0)
wire(ax, (0.6, 2.41), (0.6, 1.6), (0.0, 1.6))
dot(ax, 0.0, 1.6)
txt(ax, 0.0, 1.8, "2", va="bottom", size=0)
wire(ax, (0.0, 1.6), (-0.4, 1.3), (-0.4, 0), (3.0, 0))
lamp_branch(ax, 3.0, 4.0, 0, "up", "Д1", "Л1", 1)
cur(ax, (0.6, 3.4), (0.6, 3.0), "$I_2$", lx=-0.3)
cur(ax, (0.6, 1.6), (0.0, 1.6), "$I_2$", ly=-0.28)
cur(ax, (-0.4, 0), (3.0, 0), "$I_2$", ly=-0.3)
cur(ax, (3.0, 3.0), (3.0, 3.3), "$I_2$", lx=-0.32)
finish(fig, ax, "t21_two_sources_lamps_s2")

# Вольтметр ∥ C; C через ключ К ∥ R; R ∥ источник
fig, ax = canvas((3.8, 4.4))
wire(ax, (0, 0.3), (0, 3.2), (0.7, 3.2))
meter(ax, 1.0, 3.2, "V")
wire(ax, (1.3, 3.2), (2.0, 3.2), (2.0, 2.4))
dot(ax, 0, 2.4)
dot(ax, 2.0, 2.4)
wire(ax, (0, 2.4), (0.9, 2.4))
cap(ax, 1.0, 2.4)
txt(ax, 0.75, 2.6, "C", ha="right", va="bottom", size=1, style="italic")
wire(ax, (1.1, 2.4), (2.0, 2.4), (2.0, 2.15))
dot(ax, 2.0, 2.15)
dot(ax, 2.0, 1.75)
wire(ax, (2.0, 1.75), (2.25, 2.1))
txt(ax, 2.35, 1.95, "К", ha="left", size=0)
wire(ax, (2.0, 1.75), (2.0, 1.4))
dot(ax, 0, 1.4)
dot(ax, 2.0, 1.4)
wire(ax, (0, 1.4), (0.45, 1.4))
resistor(ax, 1.0, 1.4)
txt(ax, 1.0, 1.7, "R", va="bottom", size=1, style="italic")
wire(ax, (1.55, 1.4), (2.0, 1.4), (2.0, 0.3), (1.09, 0.3))
battery(ax, 1.0, 0.3, plus="left")
txt(ax, 1.25, -0.1, "ℰ, r", ha="left", va="top", size=0)
wire(ax, (0.91, 0.3), (0, 0.3))
finish(fig, ax, "t21_voltmeter_capacitor_key")


def volt_rheo(name, sol=False):
    fig, ax = canvas((4.6, 3.6))
    wire(ax, (0, 0), (0, 1.41))
    battery(ax, 0, 1.5, vertical=True, plus="bottom")
    txt(ax, 0.35, 1.15, "+", ha="left", size=1)
    txt(ax, -0.5, 1.5, "ℰ, r = 0", ha="right", size=1)
    wire(ax, (0, 1.59), (0, 3.0), (1.4, 3.0))
    if sol:
        wire(ax, (1.4, 3.0), (1.4, 0), (0, 0))
        resistor(ax, 1.4, 1.5, vertical=True, w=1.2)
        txt(ax, 1.68, 1.5, "R", ha="left", size=1, style="italic")
        finish(fig, ax, name)
        return
    wire(ax, (1.4, 3.0), (3.0, 3.0), (3.0, 2.3))
    wire(ax, (1.4, 3.0), (1.4, 0), (0, 0))
    resistor(ax, 1.4, 1.5, vertical=True, w=1.2)
    txt(ax, 1.15, 1.5, "R", ha="right", size=1, style="italic")
    resistor(ax, 3.0, 1.7, vertical=True, w=1.2)
    txt(ax, 3.28, 1.7, "R", ha="left", size=1, style="italic")
    wire(ax, (2.4, 1.0), (2.4, 1.75))
    arrow(ax, (2.4, 1.75), (2.79, 1.75), lw=1.6, ms=15)
    meter(ax, 2.4, 0.7, "V")
    wire(ax, (2.4, 0.4), (2.4, 0), (1.4, 0))
    dot(ax, 1.4, 3.0)
    dot(ax, 1.4, 0)
    finish(fig, ax, name)


volt_rheo("t21_voltmeter_rheostat")
volt_rheo("t21_voltmeter_rheostat_s0", sol=True)


# ═════════════ ЕГЭ №22 ═════════════

# Шар на нити у дна → после перерезания плавает, уровень опустился на h
fig, ax = canvas((7.4, 4.0))
for x0 in (0, 3.6):
    lev = 2.6 if x0 == 0 else 2.2
    vessel(ax, x0, x0 + 2.6, 0, 3.2, lev)
    wire(ax, (x0, lev), (x0 + 2.6, lev), color=ACCENT, lw=1.2)
ax.add_patch(Circle((1.3, 1.3), 0.42, fc="#d6d3d1", ec=INK, lw=1.8, zorder=3))
wire(ax, (1.3, 0.88), (1.3, 0), lw=1.2)
force(ax, 1.3, 1.3, 0, 0.9, "$\\vec{F}_{A1}$", lw=1.8)
force(ax, 1.18, 1.3, 0, -0.85, "$m\\vec{g}$", lx=-0.1, ha="right", lw=1.8)
force(ax, 1.42, 0.94, 0, -0.55, "$\\vec{T}$", lx=0.1, ly=0.1, lw=1.8)
txt(ax, 0.75, 1.3, "$V_1$", ha="right", size=1)
xb = 4.9
ax.add_patch(Circle((xb, 2.2), 0.42, fc="#d6d3d1", ec=INK, lw=1.8, zorder=3))
ax.add_patch(Polygon([(xb + 0.42 * math.cos(t), 2.2 - 0.42 * math.sin(t)) for t in [k * math.pi / 30 for k in range(31)]],
                     fc=ACCENT, ec="none", alpha=0.35, zorder=4))
txt(ax, xb + 0.55, 1.75, "$V_2$", ha="left", size=1)
wire(ax, (2.6, 2.6), (3.6, 2.6), color=MUTED, lw=1.0, ls=(0, (4, 3)))
dim(ax, (3.1, 2.2), (3.1, 2.6), "h", off=(0.12, 0), ha="left", va="center")
finish(fig, ax, "t22_ball_thread_bottom_s0")

# Шар в воде и керосине: в воде — четверть объёма (сегмент высотой ≈ 0,653R)
fig, ax = canvas((3.4, 4.2))
R = 0.8
yi = 1.6
vessel(ax, 0, 2.6, 0, 3.6, yi, fc=WATER)
ax.add_patch(Rectangle((0, yi), 2.6, 1.4, fc=OIL, ec="none", zorder=0))
ax.add_patch(Circle((1.3, yi + 0.347 * R), R, fc="#e5e7eb", ec=INK, lw=LW, zorder=3))
txt(ax, 0.15, 2.85, "керосин", ha="left", size=-3)
txt(ax, 0.15, 0.25, "вода", ha="left", size=-3)
finish(fig, ax, "t22_ball_water_kerosene")


def croquet(name, sol=False):
    fig, ax = canvas((5.4, 3.4))
    pit = [(-2.8, 2.0), (-1.5, 2.0), (-0.85, 0), (0.85, 0), (1.5, 2.0), (2.8, 2.0)]
    for a, b in zip(pit, pit[1:]):
        hatch_line(ax, a[0], a[1], b[0], b[1], side=-1, step=0.2, trim=True)
    r = 0.6
    w = 0.85 + r * (0.65 / 2.0)
    ax.add_patch(Polygon([(-0.85, 0), (0.85, 0), (w, r), (-w, r)], fc=WATER, ec="none", zorder=0))
    ax.add_patch(Circle((0, r), r, fc="#d6b98c", ec=INK, lw=LW, zorder=3))
    if sol:
        force(ax, -0.2, r, 0, 1.3, "$\\vec{F}_A$", lx=-0.1, ha="right")
        force(ax, 0.2, r, 0, 0.95, "$\\vec{N}$")
        force(ax, 0, r, 0, -1.2, "$m\\vec{g}$")
        dot(ax, 0, r, r=0.05)
    finish(fig, ax, name)


croquet("t22_croquet_ball")
croquet("t22_croquet_ball_s0", sol=True)


def friction_block(name, sol=False):
    fig, ax = canvas((5.4, 3.6))
    hatch_line(ax, -2.2, 0, 2.6, 0, side=-1)
    block(ax, -1.0, 0, 2.0, 0.8)
    c = (0, 0.4)
    a = math.radians(30)
    force(ax, *c, 1.4 * math.cos(a), -1.4 * math.sin(a), "$\\vec{F}$", lx=0.05, ly=-0.15, ha="left")
    force(ax, 1.0, 0.4, 0.9, 0, "$\\vec{v}$", lx=-0.3, ly=0.28, color=ACCENT)
    ax.add_patch(Arc(c, 1.4, 1.4, theta1=-30, theta2=0, color=INK, lw=1.2, zorder=6))
    wire(ax, c, (0.9, 0.4), color=MUTED, lw=1.0, ls=(0, (3, 3)), z=6)
    txt(ax, 0.42, 0.29, "α", ha="left", size=-2)
    dot(ax, *c, r=0.05)
    if sol:
        force(ax, *c, 0, 1.3, "$\\vec{N}$")
        force(ax, *c, 0, -1.3, "$m\\vec{g}$", lx=-0.1, ha="right")
        force(ax, -1.0, 0.1, -0.9, 0, "$\\vec{F}_{тр}$", lx=0, ly=0.3, ha="center")
    finish(fig, ax, name)


friction_block("t22_force_angle_friction")
friction_block("t22_force_angle_friction_s0", sol=True)

# Льдина: над водой h, площадь S, силы
fig, ax = canvas((5.2, 3.6))
ax.add_patch(Rectangle((-2.4, -1.6), 4.8, 1.6, fc=WATER, ec="none", zorder=0))
wire(ax, (-2.4, 0), (2.4, 0), color=ACCENT, lw=1.4)
ax.add_patch(Rectangle((-1.3, -0.9), 2.6, 1.3, fc="#f1f5f9", ec=INK, lw=LW, zorder=2, alpha=0.9))
wire(ax, (-2.0, 0.4), (-1.3, 0.4), color=MUTED, lw=1.0, ls=(0, (4, 3)))
dim(ax, (-1.7, 0), (-1.7, 0.4), "h", off=(-0.12, 0), ha="right", va="center")
txt(ax, -0.8, 0.5, "S", va="bottom", size=1, style="italic")
force(ax, 0, -0.25, 0, 1.4, "$\\vec{F}_A$")
force(ax, 0, -0.25, 0, -1.2, "$m\\vec{g}$")
dot(ax, 0, -0.25, r=0.05)
finish(fig, ax, "t22_ice_floe_s0")


def incline_collision(name):
    fig, ax = canvas((8.6, 3.2))
    hatch_line(ax, -0.2, 0, 9.2, 0, side=-1)
    h, L = 2.0, 4.6
    wire(ax, (0, h), (L, 0), lw=1.8)
    a = math.degrees(math.atan2(h, L))
    block(ax, 0.25, h - 0.25 * h / L - 0.02, 0.6, 0.4, angle=-a)
    txt(ax, 0.3, h + 0.55, "$m_1$", va="bottom", size=0)
    dim(ax, (0, 0), (0, h), "h", off=(-0.12, 0), ha="right", va="center")
    ax.add_patch(Arc((L, 0), 1.2, 1.2, theta1=180 - a, theta2=180, color=INK, lw=1.2))
    txt(ax, L - 0.75, 0.15, "α", ha="right", size=0)
    for x, w, lb, dashed in ((4.9, 0.6, "$m_1$", True), (6.2, 0.6, "$m_2$", False), (7.4, 1.1, "$m_1+m_2$", True)):
        ax.add_patch(Rectangle((x, 0), w, 0.45, fc=WATER if dashed else ACCENT, ec=INK, lw=1.6,
                               ls=(0, (4, 3)) if dashed else "-", zorder=3))
        txt(ax, x + w / 2, 0.55, lb, va="bottom", size=-1)
    force(ax, 5.5, 0.22, 0.45, 0, "$\\vec{v}_1$", lx=-0.15, ly=0.3, lw=1.6)
    force(ax, 8.5, 0.22, 0.45, 0, "$\\vec{v}$", lx=-0.15, ly=0.3, lw=1.6)
    finish(fig, ax, name)


incline_collision("t22_incline_collision_s0")
incline_collision("t22_incline_collision_s1")


def lever(name, sol=False):
    fig, ax = canvas((5.8, 3.6))
    hatch_line(ax, -1.6, -0.45, 0.4, -0.45, side=1)
    hatch_line(ax, 0.4, -0.45, 0.4, -2.6, side=-1)
    ax.add_patch(Polygon([(0, 0), (-0.32, -0.45), (0.32, -0.45)], fc="white", ec=INK, lw=1.6, zorder=2))
    ax.add_patch(Rectangle((0, -0.07), 4.0, 0.14, fc=ACCENT, ec=INK, lw=1.2, zorder=3))
    ax.add_patch(Circle((0, 0), 0.12, fc="white", ec=INK, lw=1.6, zorder=4))
    wire(ax, (1.6, -0.07), (1.6, -1.1), lw=1.2)
    block(ax, 1.3, -1.7, 0.6, 0.6, "M" if not sol else None)
    force(ax, 4.0, 0, 0, 1.0, "$\\vec{F}$")
    dim(ax, (0, 1.2), (4.0, 1.2), "L")
    dim(ax, (0, 0.65), (1.6, 0.65), "b")
    for x in (0, 1.6, 4.0):
        wire(ax, (x, 0.1), (x, 1.3), color=MUTED, lw=0.9, ls=(0, (3, 3)))
    if sol:
        force(ax, 0, 0, 0, 0.9, "$\\vec{N}$", lx=-0.1, ha="right")
        force(ax, 2.0, 0, 0, -0.9, "$m\\vec{g}$")
        force(ax, 1.6, -1.4, 0, -1.0, "$M\\vec{g}$")
        dim(ax, (2.0, 0.3), (4.0, 0.3), "L/2", off=(0, 0.05))
        wire(ax, (2.0, 0.1), (2.0, 0.4), color=MUTED, lw=0.9, ls=(0, (3, 3)))
    finish(fig, ax, name)


lever("t22_lever_lift")
lever("t22_lever_lift_s0", sol=True)

# Пластилин и свинцовый брусок: до и после удара
fig, ax = canvas((8.6, 2.6))
for x0, title in ((0, "до соударения"), (4.6, "после соударения")):
    arrow(ax, (x0, 0), (x0 + 3.8, 0), color=MUTED, lw=1.2, ms=12)
    txt(ax, x0, -0.15, "0", va="top", size=-1, color=MUTED)
    txt(ax, x0 + 3.8, -0.15, "x", va="top", size=0, style="italic", color=MUTED)
    txt(ax, x0 + 1.9, 2.1, title, va="bottom", size=0, fontweight="bold")
block(ax, 0.4, 0.3, 0.9, 0.9)
txt(ax, 0.6, 1.3, "M", va="bottom", size=1, style="italic")
force(ax, 1.3, 0.75, 0.6, 0, "$\\vec{v}_1$", lx=-0.2, ly=0.3)
ax.add_patch(Circle((3.0, 0.6), 0.3, fc="#86efac", ec=INK, lw=LW, zorder=3))
txt(ax, 3.35, 1.0, "m", ha="left", size=1, style="italic")
force(ax, 2.7, 0.6, -0.6, 0, "$\\vec{v}_2$", lx=0.2, ly=0.3)
block(ax, 5.0, 0.3, 0.9, 0.9)
ax.add_patch(Circle((6.2, 0.6), 0.3, fc="#86efac", ec=INK, lw=LW, zorder=3))
txt(ax, 5.6, 1.3, "M + m", va="bottom", size=1, style="italic")
force(ax, 6.5, 0.6, 0.6, 0, "$\\vec{v}$", lx=-0.2, ly=0.3)
finish(fig, ax, "t22_plasticine_lead_s0")


def pulley(name, sol=False):
    fig, ax = canvas((4.0, 4.6))
    wire(ax, (0, 4.2), (0, 3.4), lw=1.4)
    ax.add_patch(Circle((0, 3.0), 0.4, fc="white", ec=INK, lw=LW, zorder=3))
    dot(ax, 0, 3.0, r=0.05)
    wire(ax, (-0.4, 3.0), (-0.4, 1.3), lw=1.2)
    wire(ax, (0.4, 3.0), (0.4, 1.9), lw=1.2)
    block(ax, -0.62, 0.5, 0.44, 0.8, None)
    block(ax, 0.2, 1.5, 0.4, 0.4, None)
    txt(ax, -0.75, 0.6, "M", ha="right", size=1, style="italic")
    txt(ax, 0.75, 1.55, "m", ha="left", size=1, style="italic")
    if sol:
        force(ax, -0.4, 1.3, 0, 0.8, "$\\vec{T}_1$", lx=-0.1, ha="right", lw=1.8)
        force(ax, 0.4, 1.9, 0, 0.8, "$\\vec{T}_2$", lw=1.8)
        force(ax, -0.4, 0.9, 0, -0.9, "$M\\vec{g}$", lx=-0.1, ha="right", lw=1.8)
        force(ax, 0.4, 1.7, 0, -0.8, "$m\\vec{g}$", lw=1.8)
        force(ax, -1.5, 1.6, 0, -0.8, "$\\vec{a}_1$", lx=-0.1, ha="right", color=ACCENT, lw=1.8)
        force(ax, 1.4, 1.6, 0, 0.8, "$\\vec{a}_2$", color=ACCENT, lw=1.8)
        arrow(ax, (2.2, 3.8), (2.2, 0.2), color=MUTED, lw=1.2, ms=12)
        txt(ax, 2.3, 0.2, "x", ha="left", size=0, style="italic", color=MUTED)
    finish(fig, ax, name)


pulley("t22_pulley_tension")
pulley("t22_pulley_tension_s0", sol=True)


def ruler(ax, x0, over, lab_over, m_lab, n_lab, sol):
    L = 4.0
    edge = x0 + L * (1 - over)
    wire(ax, (x0 - 0.6, 0), (edge, 0), lw=LW)
    wire(ax, (edge, 0), (edge, -1.4), lw=LW)
    ax.add_patch(Rectangle((x0, 0), L, 0.1, fc=INK, ec=INK, zorder=3))
    ax.add_patch(Rectangle((x0 + L - 0.35, 0.1), 0.35, 0.35, fc="#9ca3af", ec=INK, lw=1.4, zorder=3))
    if not sol:
        dim(ax, (x0, 0.85), (x0 + L, 0.85), "l", color=INK)
        for x in (x0, x0 + L):
            wire(ax, (x, 0.12), (x, 0.95), lw=0.9)
        dim(ax, (edge, -0.6), (x0 + L, -0.6), lab_over, off=(0, -0.12), va="top", color=INK)
        wire(ax, (x0 + L, 0), (x0 + L, -0.7), lw=0.9)
        return
    c = x0 + L / 2
    dot(ax, edge, 0.05, r=0.09)
    txt(ax, edge + 0.12, -0.12, "O", ha="left", va="top", size=0, style="italic")
    force(ax, edge, 0.05, 0, 0.9, n_lab, lx=-0.08, ha="right")
    force(ax, c, 0, 0, -0.8, "$M\\vec{g}$", lx=-0.08, ly=-0.1, ha="right")
    force(ax, x0 + L - 0.17, 0.1, 0, -0.85, m_lab, lx=0.1)
    dim(ax, (x0, 1.25), (c, 1.25), "l/2", color=INK)
    dim(ax, (c, 1.25), (x0 + L, 1.25), "l/2", color=INK)
    for x in (x0, c, x0 + L):
        wire(ax, (x, 0.12), (x, 1.35), lw=0.9)
    dim(ax, (edge, -1.1), (x0 + L, -1.1), lab_over, off=(0, -0.12), va="top", color=INK)


fig, ax = canvas((5.4, 2.8))
ruler(ax, 0, 0.25, "l/4", None, None, False)
finish(fig, ax, "t22_ruler_table")
fig, ax = canvas((10.4, 3.2))
ruler(ax, 0, 0.25, "l/4", "$m_1\\vec{g}$", "$\\vec{N}$", True)
ruler(ax, 5.8, 1 / 3, "$l_2 = l/3$", "$m_2\\vec{g}$", "$\\vec{N}_1$", True)
finish(fig, ax, "t22_ruler_table_s0")

# Импульсы при разрыве снаряда: p = p₁ + p₂, p₁ ⟂ p, угол α
fig, ax = canvas((4.0, 4.4))
k = 0.008
arrow(ax, (-0.5, 0), (2.4, 0), color=MUTED, lw=1.2, ms=12)
arrow(ax, (0, -3.0), (0, 3.6), color=MUTED, lw=1.2, ms=12)
txt(ax, 2.4, -0.15, "x", va="top", size=0, style="italic", color=MUTED)
txt(ax, 0.12, 3.6, "y", ha="left", size=0, style="italic", color=MUTED)
p, p1 = 200 * k, 346 * k
force(ax, 0, 0, p, 0, "$\\vec{p}$", lx=-0.3, ly=-0.25, color=ACCENT)
force(ax, 0, 0, 0, p1, "$\\vec{p}_1$", lx=0.1, ly=-0.2, color=ACCENT)
force(ax, 0, 0, p, -p1, "$\\vec{p}_2$", lx=0.1, color=ACCENT)
wire(ax, (0, p1), (p, 0), color=MUTED, lw=1.0, ls=(0, (4, 3)))
wire(ax, (p, 0), (p, -p1), color=MUTED, lw=1.0, ls=(0, (4, 3)))
ax.add_patch(Arc((0, 0), 1.0, 1.0, theta1=-60, theta2=0, color=INK, lw=1.2))
txt(ax, 0.6, -0.3, "α", ha="left", size=0)
finish(fig, ax, "t22_shell_angle_s0")


def sled(ax, x, y, s=0.5):
    """Санки: брусок с полозом."""
    ax.add_patch(Rectangle((x - s / 2, y + 0.06), s, 0.22, fc=ACCENT, ec=INK, lw=1.2, zorder=4))
    wire(ax, (x - s / 2 - 0.08, y + 0.02), (x + s / 2, y + 0.02), lw=1.6, z=4)


def sled_fig(name, sol):
    fig, ax = canvas((6.8, 3.6))
    hatch_line(ax, 0, 0, 7.0, 0, side=-1)
    wire(ax, (0, 0), (0, 3.0), (3.0, 0), lw=1.4)
    sled(ax, 0.3, 2.62)
    for x, y, n, va in ((0, 3.0, "1", "bottom"), (3.0, 0, "2", "top"), (6.0, 0, "3", "top")):
        dot(ax, x, y, r=0.06)
        txt(ax, x + (0.15 if n == "1" else 0), y + (0.12 if va == "bottom" else -0.15), n, va=va, size=1)
    dim(ax, (-0.4, 0), (-0.4, 3.0), "h", off=(-0.12, 0), ha="right", va="center", color=INK)
    sled(ax, 4.6, 0)
    if not sol:
        force(ax, 4.3, 0.2, -0.9, 0, "$\\vec{F}_{тр}$", lx=0.3, ly=0.32, ha="center")
        arrow(ax, (3.0, -0.55), (6.0, -0.55), lw=1.4, ms=14)
        txt(ax, 4.5, -0.65, "$\\vec{S}$", va="top", size=1)
    else:
        force(ax, 4.3, 0.2, -0.9, 0, "$\\vec{F}_{тр}$", lx=0.3, ly=0.32, ha="center")
        force(ax, 4.6, 0.3, 0, 1.0, "$\\vec{N}$")
        force(ax, 4.6, 0.15, 0, -0.9, "$m\\vec{g}$")
        force(ax, 6.4, 1.7, -0.8, 0, "$\\vec{a}$", lx=0.3, ly=0.3, ha="center", color=ACCENT)
        arrow(ax, (4.2, 2.2), (5.0, 2.2), color=MUTED, lw=1.2, ms=12)
        arrow(ax, (4.2, 2.2), (4.2, 3.0), color=MUTED, lw=1.2, ms=12)
        txt(ax, 5.0, 2.05, "x", va="top", size=0, style="italic", color=MUTED)
        txt(ax, 4.05, 3.0, "y", ha="right", size=0, style="italic", color=MUTED)
    finish(fig, ax, name)


sled_fig("t22_sled_distance_s0", False)
sled_fig("t22_sled_distance_s1", True)


def spring_cart(name, sol):
    fig, ax = canvas((5.6, 2.4))
    hatch_line(ax, 0, 0, 0, 1.6, side=1)
    hatch_line(ax, 0, 0, 4.8, 0, side=-1)
    from style import spring as spr
    spr(ax, 0, 2.1 if sol else 1.7, 0.75, coils=6, amp=0.2)
    xc = 2.1 if sol else 1.7
    ax.add_patch(Rectangle((xc, 0.5), 1.3, 0.6, fc=ACCENT, ec=INK, lw=LW, zorder=3))
    for wx in (xc + 0.3, xc + 1.0):
        ax.add_patch(Circle((wx, 0.25), 0.22, fc="white", ec=INK, lw=1.6, zorder=3))
        dot(ax, wx, 0.25, r=0.05)
    if sol:
        force(ax, xc, 1.05, -0.75, 0, "$\\vec{F}$", lx=0.3, ly=0.3, ha="center")
        arrow(ax, (0, 0), (5.2, 0), color=MUTED, lw=1.2, ms=12)
        txt(ax, 5.2, -0.15, "X", va="top", size=0, style="italic", color=MUTED)
        for x, lb in ((1.55, "0"), (xc, "x")):
            wire(ax, (x, 0.45), (x, -0.4), color=INK, lw=1.0, ls=(0, (3, 3)), z=4)
            txt(ax, x, -0.5, lb, va="top", size=0, style="italic" if lb == "x" else "normal")
    finish(fig, ax, name)


spring_cart("t22_spring_max_force", False)
spring_cart("t22_spring_max_force_s0", True)

# Камень: подъём до верхней точки, v_y = 0
fig, ax = canvas((6.0, 3.4))
arrow(ax, (-0.4, 0), (5.4, 0), color=MUTED, lw=1.2, ms=12)
arrow(ax, (0, 0), (0, 3.0), color=MUTED, lw=1.2, ms=12)
txt(ax, 5.4, -0.15, "x", va="top", size=0, style="italic", color=MUTED)
txt(ax, 0.12, 3.0, "y", ha="left", size=0, style="italic", color=MUTED)
xs = [i / 100 * 4.6 for i in range(101)]
ax.plot(xs, [2.2 * (1 - ((x - 2.3) / 2.3) ** 2) for x in xs], color=MUTED, lw=1.3, ls=(0, (5, 4)))
force(ax, 0, 0, 0.55, 0.95, "$\\vec{v}_0$", lx=0.05, ly=0.1, color=ACCENT, lw=1.8)
force(ax, 0, 0, 0, 0.95, "$v_{0y}$", lx=-0.1, ha="right", color=ACCENT, lw=1.8)
force(ax, 0, 0, 0.55, 0, "$v_{0x}$", lx=0.0, ly=-0.25, ha="center", va="top", color=ACCENT, lw=1.8)
dot(ax, 2.3, 2.2, color=ACCENT)
force(ax, 2.3, 2.2, 0.7, 0, None, color=ACCENT, lw=1.8)
txt(ax, 2.6, 2.4, "$v_y = 0$", va="bottom", size=0)
dim(ax, (2.3, 0), (2.3, 2.2), "h", off=(0.12, 0), ha="left", va="center")
dot(ax, 4.6, 0, color=ACCENT)
finish(fig, ax, "t22_stone_top_time_s0")


def table_pulley(name, sol):
    fig, ax = canvas((5.4, 4.2))
    hatch_line(ax, -2.6, 0, 0, 0, side=-1)
    hatch_line(ax, 0, 0, 0, -2.6, side=1)
    ax.add_patch(Circle((0.15, 0.15), 0.2, fc="white", ec=INK, lw=1.6, zorder=3))
    dot(ax, 0.15, 0.15, r=0.04)
    block(ax, -1.9, 0, 0.8, 0.7)
    wire(ax, (-1.1, 0.35), (0.15, 0.35), lw=1.2)
    wire(ax, (0.35, 0.15), (0.35, -1.4), lw=1.2)
    block(ax, 0.2, -2.2, 0.3, 0.8)
    force(ax, -1.9, 0.35, -0.8, 0, "$\\vec{F}$", lx=0.3, ly=0.3, ha="center")
    if not sol:
        force(ax, 0.9, -1.2, 0, -0.8, "$\\vec{a}$", color=ACCENT)
    else:
        c = (-1.5, 0.35)
        force(ax, *c, 0, 0.9, "$\\vec{N}$")
        force(ax, *c, 0, -1.0, "$M\\vec{g}$")
        force(ax, -1.1, 0.35, 0.7, 0, "$\\vec{T}_1$", lx=-0.35, ly=0.38, ha="center")
        force(ax, -1.9, 0.06, -0.7, 0, "$\\vec{F}_{тр}$", lx=-0.1, ly=-0.08, ha="right")
        force(ax, -0.9, 1.3, 0.7, 0, "$\\vec{a}_1$", lx=-0.35, ly=0.28, ha="center", color=ACCENT)
        force(ax, 0.35, -1.4, 0, 0.7, "$\\vec{T}_2$")
        force(ax, 0.35, -1.8, 0, -0.9, "$m\\vec{g}$")
        force(ax, 1.0, -1.0, 0, -0.8, "$\\vec{a}_2$", color=ACCENT)
    finish(fig, ax, name)


table_pulley("t22_table_pulley_mass", False)
table_pulley("t22_table_pulley_mass_s0", True)


def thread_fig(name, sol):
    fig, ax = canvas((6.4, 3.0))
    hatch_line(ax, -0.4, 0, 6.0, 0, side=-1)
    block(ax, 0.3, 0, 1.0, 0.6, "$M_2$")
    block(ax, 2.6, 0, 1.4, 0.6, "$M_1$")
    wire(ax, (1.3, 0.3), (2.6, 0.3), lw=1.4)
    force(ax, 4.0, 0.3, 1.0, 0, "$\\vec{F}$", lx=-0.3, ly=0.32, ha="center")
    if sol:
        force(ax, 0.42, 0.3, 0, 0.9, "$\\vec{N}_2$")
        force(ax, 0.42, 0.3, 0, -0.9, "$M_2\\vec{g}$")
        force(ax, 1.3, 0.3, 0.55, 0, "$\\vec{T}_2$", lx=-0.3, ly=0.3, ha="center", lw=1.8)
        force(ax, 2.6, 0.3, -0.55, 0, "$\\vec{T}_1$", lx=0.3, ly=0.3, ha="center", lw=1.8)
        force(ax, 2.8, 0.3, 0, 0.9, "$\\vec{N}_1$")
        force(ax, 2.8, 0.3, 0, -0.9, "$M_1\\vec{g}$")
        force(ax, 0.5, 1.7, 0.7, 0, "$\\vec{a}_1$", lx=-0.35, ly=0.25, ha="center", color=ACCENT)
        force(ax, 2.9, 1.7, 0.7, 0, "$\\vec{a}_2$", lx=-0.35, ly=0.25, ha="center", color=ACCENT)
    finish(fig, ax, name)


thread_fig("t22_thread_breaks", False)
thread_fig("t22_thread_breaks_s0", True)

# Грузовик на горке: точки А и Б, перепад высот h
fig, ax = canvas((5.6, 3.2))
hatch_line(ax, 0, 0, 5.0, 0, side=-1)
a = math.radians(28)
wire(ax, (0, 0), (5.0, 5.0 * math.tan(a)), lw=1.8)
block(ax, 0.75, 0.75 * math.tan(a), 1.1, 0.42, angle=28)
for d, lb in ((2.6, "А"), (4.1, "Б")):
    x, y = d * math.cos(a), d * math.sin(a)
    dot(ax, x, y, color=ACCENT)
    txt(ax, x - 0.12, y + 0.15, lb, ha="right", va="bottom", size=0, color=ACCENT, fontweight="bold")
xa, ya = 2.6 * math.cos(a), 2.6 * math.sin(a)
xb, yb = 4.1 * math.cos(a), 4.1 * math.sin(a)
wire(ax, (xa, ya), (xb + 0.5, ya), color=MUTED, lw=1.0, ls=(0, (4, 3)))
wire(ax, (xb, ya), (xb, 0), color=MUTED, lw=1.0, ls=(0, (4, 3)))
dim(ax, (xb, ya), (xb, yb), "h", off=(0.12, 0), ha="left", va="center", color=ACCENT)
finish(fig, ax, "t22_truck_hill_s0")

print("ok")
