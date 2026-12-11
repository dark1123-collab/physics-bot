"""Блок 4: ЕГЭ №13–20. Результат — tools/redraw/preview/ (имена как в images/)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Arc, Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle  # noqa: E402
from style import (ACCENT, FILL, FONT, GRID, INK, LW, MUTED, Circuit, Plot, _arc_scale, _num, badge,  # noqa: E402
                   block, canvas, dial_meter, dynamometer, hatch, save, vec)
import devices as dv  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "preview")
OIL = "#fde68a"      # масло / керосин
SOUTH = "#fecaca"    # южный полюс магнита


def out(name):
    return os.path.join(OUT, name + ".png")


def rng(a, b, s):
    n = round((b - a) / s)
    return [round(a + i * s, 6) for i in range(n + 1)]


def circ_on(ax):
    """Circuit поверх готовых осей (для составных рисунков)."""
    c = Circuit.__new__(Circuit)
    c.ax, c.fig = ax, ax.figure
    ax.set_aspect("equal")
    ax.axis("off")
    return c


def wire(ax, *pts, color=INK, lw=LW, ls="-"):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, lw=lw, ls=ls, solid_capstyle="round", zorder=1)


def dot(ax, x, y, r=0.07, color=INK):
    ax.add_patch(Circle((x, y), r, fc=color, ec=color, zorder=5))


def arrow(ax, p1, p2, color=INK, lw=1.6, ms=16, style="-|>"):
    ax.annotate("", xy=p2, xytext=p1, arrowprops=dict(arrowstyle=style, color=color, lw=lw, mutation_scale=ms,
                                                      shrinkA=0, shrinkB=0), zorder=5)


def ray(ax, p1, p2, frac=0.55, end_arrow=False):
    """Луч света: линия со стрелкой посередине (или на конце)."""
    wire(ax, p1, p2, color=ACCENT, lw=LW + 0.4)
    if end_arrow:
        arrow(ax, p1, p2, color=ACCENT, lw=0, ms=22)
    else:
        m = (p1[0] + (p2[0] - p1[0]) * frac, p1[1] + (p2[1] - p1[1]) * frac)
        e = (m[0] + (p2[0] - p1[0]) * 0.01, m[1] + (p2[1] - p1[1]) * 0.01)
        arrow(ax, m, e, color=ACCENT, lw=0, ms=22)


def coil_h(ax, x1, x2, y, n=5):
    w = (x2 - x1) / n
    for i in range(n):
        ax.add_patch(Arc((x1 + w * (i + 0.5), y), w, w * 1.5, theta1=0, theta2=180, color=INK, lw=LW))


def coil_v(ax, x, y1, y2, n=5):
    h = (y2 - y1) / n
    for i in range(n):
        ax.add_patch(Arc((x, y1 + h * (i + 0.5)), h * 1.5, h, theta1=90, theta2=270, color=INK, lw=LW))


def cap_h(ax, x, y, h=0.7, gap=0.18, label=None, dy=0.45):
    """Конденсатор в горизонтальном проводе (пластины вертикальны). Провод подводить к x ± gap/2."""
    for dx in (-gap / 2, gap / 2):
        ax.plot([x + dx] * 2, [y - h / 2, y + h / 2], color=INK, lw=LW + 0.8, zorder=3)
    if label:
        ax.text(x + 0.12, y + dy, label, ha="left", va="bottom", fontsize=FONT + 1, style="italic")


def cap_v(ax, x, y, w=0.7, gap=0.18, label=None):
    """Конденсатор в вертикальном проводе (пластины горизонтальны). Провод подводить к y ± gap/2."""
    for dy in (-gap / 2, gap / 2):
        ax.plot([x - w / 2, x + w / 2], [y + dy] * 2, color=INK, lw=LW + 0.8, zorder=3)
    if label:
        ax.text(x + w / 2 + 0.1, y + 0.05, label, ha="left", va="bottom", fontsize=FONT + 1, style="italic")


def rheo_arrow(ax, x, y_from, y_to):
    """Ползунок реостата — стрелка к корпусу."""
    arrow(ax, (x, y_from), (x, y_to), lw=1.6, ms=16)


def finish(fig, ax, name, xlim=None, ylim=None):
    if xlim:
        ax.set_xlim(*xlim)
    if ylim:
        ax.set_ylim(*ylim)
    save(fig, out(name))


# ═════════════ ЕГЭ №13 ═════════════

# Ток в катушке: I = 5 sin(2πt/4) мА, нули в 0, 2, 4, 6 мкс
p = Plot((0, 6.5), (-7.5, 7.5), size=(7.4, 4.4), grid_x=rng(0, 6.5, 0.5), grid_y=rng(-7.5, 7.5, 2.5))
p.axes("t, мкс", "I, мА", yneg=-7.5)
p.xticks([1, 2, 3, 4, 5, 6])
p.yticks([-5, 5], ["−5", "5"])
p.curve(lambda t: 5 * math.sin(2 * math.pi * t / 4), 0, 6)
p.finish(out("t13_I_t"))

# Зеркало, угол между лучами 44°, γ — между падающим лучом и зеркалом
fig, ax = canvas((5.6, 4.6))
hatch(ax, -3.2, 3.2, 0)
wire(ax, (0, 0), (0, 4.3), color=MUTED, lw=1.3, ls=(0, (5, 4)))
L, a = 4.6, math.radians(22)
ray(ax, (-L * math.sin(a), L * math.cos(a)), (0, 0))
ray(ax, (0, 0), (L * math.sin(a), L * math.cos(a)), end_arrow=True)
ax.add_patch(Arc((0, 0), 4.4, 4.4, theta1=68, theta2=112, color=INK, lw=1.4))
ax.text(0.12, 2.42, "44°", ha="left", va="bottom", fontsize=FONT)
ax.add_patch(Arc((0, 0), 1.6, 1.6, theta1=112, theta2=180, color=INK, lw=1.4))
ax.text(-1.05 * math.cos(math.radians(36)), 1.05 * math.sin(math.radians(36)) + 0.02, "γ", ha="center",
        va="center", fontsize=FONT + 2)
finish(fig, ax, "t13_mirror_44", (-3.4, 3.4), (-0.4, 4.6))

# Поворот зеркала на 15° (по часовой стрелке), падение под 30°
fig, ax = canvas((6.2, 4.6))
hatch(ax, -3.0, 3.0, 0)
t = math.radians(-15)
wire(ax, (-3.6 * math.cos(t), -3.6 * math.sin(t)), (3.6 * math.cos(t), 3.6 * math.sin(t)), lw=1.4,
     ls=(0, (6, 4)))
ax.add_patch(Arc((0, 0), 6.4, 6.4, theta1=-15, theta2=0, color=INK, lw=1.4))
ax.text(3.35, -0.45, "15°", ha="left", va="center", fontsize=FONT)
wire(ax, (0, 0), (0, 4.4), color=MUTED, lw=1.3, ls=(0, (5, 4)))
L, a = 4.6, math.radians(30)
ray(ax, (-L * math.sin(a), L * math.cos(a)), (0, 0))
ray(ax, (0, 0), (L * math.sin(a), L * math.cos(a)), end_arrow=True)
ax.add_patch(Arc((0, 0), 4.6, 4.6, theta1=90, theta2=120, color=INK, lw=1.4))
ax.text(-0.62, 2.45, "30°", ha="center", va="bottom", fontsize=FONT)
ax.add_patch(Arc((0, 0), 2.2, 2.2, theta1=60, theta2=120, color=INK, lw=1.4))
ax.text(0.3, 1.2, "γ", ha="left", va="bottom", fontsize=FONT + 2)
finish(fig, ax, "t13_mirror_rotate", (-3.8, 4.4), (-1.3, 4.6))

# То же, падение под 25°, поворот зеркала на 10° (ЕГЭ 2026, основная волна, Дальний Восток)
fig, ax = canvas((6.2, 4.6))
hatch(ax, -3.0, 3.0, 0)
t = math.radians(-10)
wire(ax, (-3.6 * math.cos(t), -3.6 * math.sin(t)), (3.6 * math.cos(t), 3.6 * math.sin(t)), lw=1.4,
     ls=(0, (6, 4)))
ax.add_patch(Arc((0, 0), 6.4, 6.4, theta1=-10, theta2=0, color=INK, lw=1.4))
ax.text(3.35, -0.35, "10°", ha="left", va="center", fontsize=FONT)
wire(ax, (0, 0), (0, 4.4), color=MUTED, lw=1.3, ls=(0, (5, 4)))
L, a = 4.6, math.radians(25)
ray(ax, (-L * math.sin(a), L * math.cos(a)), (0, 0))
ray(ax, (0, 0), (L * math.sin(a), L * math.cos(a)), end_arrow=True)
ax.add_patch(Arc((0, 0), 4.6, 4.6, theta1=90, theta2=115, color=INK, lw=1.4))
ax.text(-0.55, 2.45, "25°", ha="center", va="bottom", fontsize=FONT)
ax.add_patch(Arc((0, 0), 2.2, 2.2, theta1=65, theta2=115, color=INK, lw=1.4))
ax.text(0.25, 1.2, "γ", ha="left", va="bottom", fontsize=FONT + 2)
finish(fig, ax, "t13_mirror_rotate_25_10", (-3.8, 4.4), (-1.3, 4.6))


def lens(ax, h, k=1.0):
    """Собирающая линза (стрелки наружу) высотой 2h, оптическая ось, F и 2F с обеих сторон (F = k)."""
    arrow(ax, (0, 0), (0, h), lw=2.2, ms=18)
    arrow(ax, (0, 0), (0, -h), lw=2.2, ms=18)
    for s in (-1, 1):
        for m, name in ((1, "F"), (2, "2F")):
            x = s * m * k
            ax.plot([x, x], [-0.07, 0.07], color=INK, lw=1.6)
            ax.text(x, -0.12, name, ha="center", va="top", fontsize=FONT - 1, style="italic")


# Точка S за 2F (x = 3F, h); изображение — точка 4 (1,5F; −h/2); 3 — на 2F; 1 — на отрезке S–O; 2 — на «зеркальной» прямой
K = 1.3
fig, ax = canvas((7.2, 3.8))
wire(ax, (-3.6 * K, 0), (3.8 * K, 0), lw=1.6)
lens(ax, 1.7, K)
h = 1.0
sl = h / 3                                    # наклон прямой S–O (в единицах F)
wire(ax, (-2.8 * K, -2.8 * sl * K), (3.25 * K, 3.25 * sl * K), color=ACCENT, lw=1.4, ls=(0, (5, 4)))
wire(ax, (-2.8 * K, 2.8 * sl * K), (3.25 * K, -3.25 * sl * K), color=ACCENT, lw=1.4, ls=(0, (5, 4)))
pts = {"S": (3, 1.0), "1": (0.6, 0.2), "2": (-1.0, 1 / 3), "3": (-2.0, -2 / 3), "4": (-1.5, -0.5)}
for nm, (x, y) in pts.items():
    ax.plot(x * K, y * K, "o", color=INK if nm == "S" else ACCENT, ms=8 if nm == "S" else 7, zorder=6)
lab = {"S": (0.12, 0.12, "left", "bottom"), "1": (0.05, 0.14, "left", "bottom"), "2": (0, 0.16, "center", "bottom"),
       "3": (-0.05, -0.14, "right", "top"), "4": (0.08, -0.14, "left", "top")}
for nm, (dx, dy, ha, va) in lab.items():
    x, y = pts[nm]
    ax.text(x * K + dx, y * K + dy, nm, ha=ha, va=va, fontsize=FONT + (2 if nm == "S" else 0),
            style="italic" if nm == "S" else "normal", fontweight="normal" if nm == "S" else "bold")
finish(fig, ax, "t13_lens_point", (-3.9 * K, 4.0 * K), (-1.95, 1.95))

# Изображение AB → какой из предметов 1–4 его даёт (как в оригинале, 1687×448)
fig, ax = dv.canvas_px(1687, 448)
D_, G_ = dv.DARK, "#1f9a46"


def px_arrow(p0, p1, color, lw=2.4, ms=22):
    ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, mutation_scale=ms,
                                                      shrinkA=0, shrinkB=0), zorder=5)


ax.plot([382, 1302], [226, 226], color=D_, lw=2.4, zorder=2)
px_arrow((841, 226), (841, 14), D_, lw=2.8)
px_arrow((841, 226), (841, 438), D_, lw=2.8)
for x_, t_ in ((538, "2F"), (692, "F"), (990, "F"), (1138, "2F")):
    ax.plot([x_, x_], [214, 238], color=D_, lw=2.4, zorder=2)
    ax.text(x_ - 2, 262, f"${t_}$", ha="center", va="center", fontsize=FONT + 7, color=D_)
ax.plot([410, 1275], [67, 386], color=D_, lw=2, ls=(0, (6, 4)), zorder=1)
ax.plot([410, 1260], [385, 72], color=D_, lw=2, ls=(0, (6, 4)), zorder=1)
px_arrow((1258, 226), (1258, 72), G_)
ax.text(1288, 95, "$B$", ha="center", va="center", fontsize=FONT + 7, color=D_)
ax.text(1287, 200, "$A$", ha="center", va="center", fontsize=FONT + 7, color=D_)
px_arrow((612, 141), (612, 57), G_)
px_arrow((612, 226), (612, 311), G_)
px_arrow((612, 311), (612, 385), G_)
px_arrow((1065, 226), (1065, 308), G_)
for t_, x_, y_ in (("1", 586, 85), ("2", 587, 290), ("3", 587, 372), ("4", 1060, 340)):
    ax.text(x_, y_, t_, ha="center", va="center", fontsize=FONT + 6, color=G_, fontweight="bold")
save(fig, out("t13_lens_object"))

# Ключ К: положение 1 — катушка L, положение 2 — катушка Lx
fig, ax = canvas((5.4, 3.8))
c = circ_on(ax)
c.wire((0, 1.6), (0, 0), (1.3, 0))
cap_h(ax, 1.4, 0)
ax.text(1.4, -0.45, "C", ha="center", va="top", fontsize=FONT + 1, style="italic")
c.wire((1.5, 0), (4.0, 0), (4.0, 1.5))
c.wire((0, 1.6), (0.3, 1.6))
dot(ax, 0.3, 1.6)
ax.text(0.3, 1.78, "К", ha="center", va="bottom", fontsize=FONT)
c.wire((0.3, 1.6), (1.05, 1.08))               # нож ключа — в положении 1
dot(ax, 1.1, 1.05)
dot(ax, 1.1, 2.45)
ax.text(1.1, 0.8, "1", ha="center", va="top", fontsize=FONT)
ax.text(1.1, 2.65, "2", ha="center", va="bottom", fontsize=FONT)
c.wire((1.1, 1.05), (1.6, 1.05))
coil_h(ax, 1.6, 3.3, 1.05)
ax.text(2.45, 1.62, "L", ha="center", va="bottom", fontsize=FONT + 1, style="italic")
c.wire((3.3, 1.05), (3.6, 1.05))
c.wire((1.1, 2.45), (1.6, 2.45))
coil_h(ax, 1.6, 3.3, 2.45)
ax.text(2.45, 3.1, "$L_x$", ha="center", va="bottom", fontsize=FONT + 2)
c.wire((3.3, 2.45), (3.6, 2.45), (3.6, 1.05))
c.wire((3.6, 1.5), (4.0, 1.5))
dot(ax, 3.6, 1.5)
finish(fig, ax, "t13_key_Lx", (-0.4, 4.4), (-1.0, 3.7))

# Катушка L; ключ К: положение 1 — конденсатор C, положение 2 — 4C
fig, ax = canvas((5.0, 4.0))
c = circ_on(ax)
c.wire((0, 0), (0, 0.7))
coil_v(ax, 0, 0.7, 2.3)
c.wire((0, 2.3), (0, 3.0), (2.8, 3.0))
dot(ax, 1.4, 3.0)
for x, lb in ((1.4, "C"), (2.8, "4C")):
    c.wire((x, 3.0), (x, 2.29))
    cap_v(ax, x, 2.2, label=lb)
    c.wire((x, 2.11), (x, 1.35))
    dot(ax, x, 1.35)
ax.text(1.18, 1.35, "1", ha="right", va="center", fontsize=FONT)
ax.text(3.02, 1.35, "2", ha="left", va="center", fontsize=FONT)
dot(ax, 2.1, 0.55)
c.wire((2.1, 0.55), (1.45, 1.3))               # нож ключа — в положении 1
ax.text(2.3, 0.75, "К", ha="left", va="center", fontsize=FONT)
c.wire((2.1, 0.55), (2.1, 0), (0, 0))
ax.text(-0.45, 1.5, "L", ha="right", va="center", fontsize=FONT + 1, style="italic")
finish(fig, ax, "t13_key_4c", (-1.0, 3.8), (-0.4, 3.4))


# ═════════════ ЕГЭ №14 ═════════════

def dim(ax, p1, p2, label, side=(0, 0.18), ha="center", va="bottom", color=ACCENT):
    """Размерная стрелка с подписью."""
    arrow(ax, p1, p2, color=color, lw=1.4, ms=12, style="<|-|>")
    m = ((p1[0] + p2[0]) / 2 + side[0], (p1[1] + p2[1]) / 2 + side[1])
    ax.text(*m, label, ha=ha, va=va, fontsize=FONT, color=INK, style="italic")


# Сфера радиуса R: B (R/2 от центра), D (на сфере), A (2R), F (на сфере снизу), C (2R снизу)
fig, ax = canvas((5.6, 5.4))
R = 2.0
ax.add_patch(Circle((0, 0), R, fc="#f8fafc", ec=INK, lw=LW))
P = {"B": (-1.0, 0), "O": (0, 0), "D": (2.0, 0), "A": (4.0, 0), "F": (0, -2.0), "C": (0, -4.0)}
for nm, q in P.items():
    dot(ax, *q, r=0.07)
dim(ax, (-1.0, 0), (0, 0), "R/2")
dim(ax, (0, 0), (2.0, 0), "R")
dim(ax, (2.0, 0), (4.0, 0), "R")
dim(ax, (0, 0), (0, -2.0), "R", side=(-0.15, 0), ha="right", va="center")
dim(ax, (0, -2.0), (0, -4.0), "R", side=(-0.15, 0), ha="right", va="center")
for nm, (dx, dy, ha, va) in {"B": (-0.05, -0.15, "center", "top"), "D": (0.12, -0.15, "left", "top"),
                             "A": (0.12, 0.1, "left", "bottom"), "F": (0.15, -0.12, "left", "top"),
                             "C": (0.15, -0.05, "left", "top")}.items():
    ax.text(P[nm][0] + dx, P[nm][1] + dy, nm, ha=ha, va=va, fontsize=FONT + 1, style="italic")
finish(fig, ax, "t14_sphere", (-2.4, 4.6), (-4.5, 2.3))

# Пластина внизу, линии напряжённости вниз; A и B на одной высоте, C выше
fig, ax = canvas((4.2, 4.4))
ax.add_patch(Rectangle((-1.9, -0.18), 3.8, 0.18, fc=MUTED, ec=INK, lw=1.4))
for x in (-1.2, -0.4, 0.4, 1.2):
    wire(ax, (x, 3.2), (x, 0), color=ACCENT, lw=1.8)
    arrow(ax, (x, 2.7), (x, 2.6), color=ACCENT, lw=0, ms=18)
ax.text(1.4, 3.05, "$\\vec{E}$", ha="left", va="center", fontsize=FONT + 3)
A_, B_, C_ = (-1.2, 0.9), (1.2, 0.9), (0, 2.1)
wire(ax, A_, B_, C_, A_, lw=1.2, ls=(0, (4, 3)))
for q in (A_, B_, C_):
    dot(ax, *q, r=0.07)
ax.text(A_[0] - 0.12, A_[1], "A", ha="right", va="center", fontsize=FONT + 1, style="italic",
        bbox=dict(fc="white", ec="none", pad=0.5))
ax.text(B_[0] + 0.12, B_[1], "B", ha="left", va="center", fontsize=FONT + 1, style="italic",
        bbox=dict(fc="white", ec="none", pad=0.5))
ax.text(C_[0] + 0.1, C_[1] + 0.12, "C", ha="left", va="bottom", fontsize=FONT + 1, style="italic",
        bbox=dict(fc="white", ec="none", pad=0.5))
finish(fig, ax, "t14_plate_field", (-2.1, 2.1), (-0.4, 3.5))

# Кольцо №1 (с выводами снизу), внутри — кольцо №2; цепь: реостат (левый вывод + ползунок) и источник «+ слева»
fig, ax = canvas((5.4, 4.6))
cy, R1, R2 = 2.6, 1.15, 0.68
ax.add_patch(Arc((0, cy), 2 * R1, 2 * R1, theta1=-70, theta2=250, color=INK, lw=LW + 0.4))
ax.add_patch(Circle((0, cy), R2, fc="none", ec=INK, lw=LW + 0.4))
xl = R1 * math.cos(math.radians(250))
yl = cy + R1 * math.sin(math.radians(250))
ax.text(-R1 - 0.12, cy + 0.6, "№1", ha="right", va="center", fontsize=FONT)
ax.text(0, cy, "№2", ha="center", va="center", fontsize=FONT)
c = circ_on(ax)
c.wire((xl, yl), (xl, 1.15), (-2.2, 1.15), (-2.2, 0), (-1.85, 0))
c.resistor(-1.2, 0)
c.wire((-1.2, 0.75), (0.25, 0.75), (0.25, 0), (0.52, 0))
rheo_arrow(ax, -1.2, 0.75, 0.21)
c.battery(0.6, 0)
ax.text(0.38, -0.3, "+", ha="center", va="top", fontsize=FONT + 1)
ax.text(0.85, -0.3, "−", ha="center", va="top", fontsize=FONT + 1)
c.wire((0.68, 0), (2.2, 0), (2.2, 1.15), (-xl, 1.15), (-xl, yl))
finish(fig, ax, "t14_coils_rheostat", (-2.6, 2.6), (-0.8, 4.0))


def magnet(ax, x, y, left, right, w=1.1, h=0.75):
    """Полосовой магнит из двух половин; подписи полюсов."""
    for i, nm in enumerate((left, right)):
        ax.add_patch(Rectangle((x + i * w, y), w, h, fc=FILL if nm == "N" else SOUTH, ec=INK, lw=LW, zorder=3))
        ax.text(x + i * w + w / 2, y + h / 2, nm, ha="center", va="center", fontsize=FONT + 2, style="italic",
                zorder=4)


# Магнит 1 (N|S) отодвигают влево от деревянного кольца №1; магнит 2 (S|N) — от медного кольца №2
# (как в оригинале, 2332×480: объёмные магниты и золотистые кольца)
fig, ax = dv.canvas_px(2332, 480)
D_ = dv.DARK
COL = {"N": ("#6fa6e6", "#a7c7ef", "#4a91e2"), "S": ("#d73446", "#e6808c", "#cf0a1d")}
for dx, (lp, rp), nm in ((0, ("N", "S"), "№ 1"), (1020, ("S", "N"), "№ 2")):
    x0_, xm_, x1_, yt_, yb_, ox, oy = 255 + dx, 417 + dx, 577 + dx, 226, 368, 61, -61
    for xa, xb, p_ in ((x0_, xm_, lp), (xm_, x1_, rp)):
        ax.add_patch(Polygon([(xa, yt_), (xb, yt_), (xb + ox, yt_ + oy), (xa + ox, yt_ + oy)], fc=COL[p_][1], ec=D_,
                             lw=2.2, joinstyle="round", zorder=2))
        ax.add_patch(Rectangle((xa, yt_), xb - xa, yb_ - yt_, fc=COL[p_][0], ec=D_, lw=2.2, zorder=2))
        ax.text((xa + xb) / 2, 302, f"${p_}$", ha="center", va="center", fontsize=FONT + 16, color=D_, zorder=3)
    ax.add_patch(Polygon([(x1_, yt_), (x1_ + ox, yt_ + oy), (x1_ + ox, yb_ + oy), (x1_, yb_)], fc=COL[rp][2], ec=D_,
                         lw=2.2, joinstyle="round", zorder=2))
    ax.annotate("", xy=(373 + dx, 434), xytext=(535 + dx, 434),
                arrowprops=dict(arrowstyle="-|>", color=D_, lw=2.6, mutation_scale=34, shrinkA=0, shrinkB=0))
    # кольцо: золотистый торец слева, лицевая сторона, отверстие
    ax.add_patch(Ellipse((824 + dx, 252), 98, 358, fc="#e8c76a", ec=D_, lw=2.4, zorder=2))
    ax.add_patch(Ellipse((853 + dx, 252), 98, 358, fc="white", ec=D_, lw=2.4, zorder=2.1))
    ax.add_patch(Ellipse((824 + dx, 252), 98, 358, fc="none", ec=D_, lw=2.2, zorder=2.2))
    for y_ in (73, 431):
        ax.plot([824 + dx, 853 + dx], [y_, y_], color=D_, lw=2.4, zorder=2.3)
    ax.text(960 + dx, 42, nm, ha="center", va="center", fontsize=FONT + 14, color=D_)
save(fig, out("t14_rings_magnet"))

# Бусинки: A (+3q) — C (середина) — B (−1,5q)
fig, ax = canvas((5.2, 1.6))
wire(ax, (0, 0), (4.4, 0), lw=1.3, ls=(0, (5, 4)))
ax.add_patch(Circle((0, 0), 0.14, fc=ACCENT, ec=INK, lw=1.4, zorder=4))
ax.add_patch(Circle((4.4, 0), 0.14, fc=ACCENT, ec=INK, lw=1.4, zorder=4))
dot(ax, 2.2, 0)
ax.text(0, 0.3, "$+3q$", ha="center", va="bottom", fontsize=FONT + 1)
ax.text(4.4, 0.3, "$-1{,}5q$", ha="center", va="bottom", fontsize=FONT + 1)
for x, nm in ((0, "A"), (2.2, "C"), (4.4, "B")):
    ax.text(x, -0.3, nm, ha="center", va="top", fontsize=FONT + 1, style="italic")
finish(fig, ax, "t14_beads", (-0.6, 5.0), (-0.85, 0.85))

# Таблица q(t) (как в оригинале, 1687×177: зелёный столбец заголовков, широкие ячейки)
fig, ax = dv.canvas_px(1687, 177)
D_, GB = dv.DARK, "#9aa3a8"
x0_, x1_, y0_, ym_, y1_, xh_ = 154, 1533, 9, 88, 167, 318
cw = (x1_ - xh_) / 10
frame = FancyBboxPatch((x0_, y0_), x1_ - x0_, y1_ - y0_, boxstyle="round,pad=0,rounding_size=9", fc="white",
                       ec="none", zorder=1)
ax.add_patch(frame)
hdr = Rectangle((x0_, y0_), xh_ - x0_, y1_ - y0_, fc="#1f9a46", ec="none", zorder=1.5)
ax.add_patch(hdr)
hdr.set_clip_path(frame)
ax.plot([x0_, x1_], [ym_, ym_], color=GB, lw=2.2, zorder=2)
for i in range(10):
    ax.plot([xh_ + i * cw] * 2, [y0_, y1_], color=GB, lw=2.2, zorder=2)
ax.add_patch(FancyBboxPatch((x0_, y0_), x1_ - x0_, y1_ - y0_, boxstyle="round,pad=0,rounding_size=9", fc="none",
                            ec=GB, lw=2.4, zorder=3))
qs = ["1", "0,71", "0", "−0,71", "−1", "−0,71", "0", "0,71", "1", "0,71"]
for r, (head, vals) in enumerate(((r"$t$, $10^{-6}$с", [str(t) for t in range(10)]),
                                  (r"$q$, $10^{-9}$Кл", qs))):
    yc = (y0_ + ym_) / 2 if r == 0 else (ym_ + y1_) / 2
    ax.text((x0_ + xh_) / 2, yc, head, ha="center", va="center", fontsize=FONT - 1, color="white", zorder=4)
    for i, v in enumerate(vals):
        ax.text(xh_ + (i + 0.5) * cw, yc, v, ha="center", va="center", fontsize=FONT + 2, color=D_, zorder=4)
save(fig, out("t14_lc_table"))

# Рис. 1: источник, амперметр, реостат (левый конец + ползунок), вольтметр на реостате. Рис. 2: U(I)
# (как в оригинале, 1687×1054: квадратная сетка 13×12 клеток по 70 px)
fig, ax = dv.canvas_px(1687, 1054)
D_, G_ = dv.DARK, "#1f9a46"
X0, Y0, CS = 672, 918, 70
GX = lambda v: X0 + v * CS  # noqa: E731
GY = lambda v: Y0 - v * CS  # noqa: E731
for i in range(14):
    ax.plot([GX(i), GX(i)], [GY(0), GY(12)], color="#a7b0b5", lw=1.3, zorder=1)
for j in range(13):
    ax.plot([GX(0), GX(13)], [GY(j), GY(j)], color="#a7b0b5", lw=1.3, zorder=1)
for p0, p1 in (((X0, Y0), (1658, Y0)), ((X0, Y0), (X0, 12))):
    ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle="-|>", color=D_, lw=2.2, mutation_scale=22,
                                                      shrinkA=0, shrinkB=0), zorder=3)
for v in (5, 10):
    ax.plot([GX(v), GX(v)], [Y0, Y0 - 10], color=D_, lw=2.2, zorder=3)
    ax.plot([X0, X0 + 10], [GY(v), GY(v)], color=D_, lw=2.2, zorder=3)
    ax.text(GX(v), 955, str(v), ha="center", va="center", fontsize=FONT + 7, color=D_)
    ax.text(X0 - 18, GY(v), str(v), ha="right", va="center", fontsize=FONT + 7, color=D_)
ax.text(X0 - 26, 955, "0", ha="center", va="center", fontsize=FONT + 7, color=D_)
ax.text(X0 - 12, 35, "$U$, В", ha="right", va="center", fontsize=FONT + 7, color=D_)
ax.text(1622, 958, "$I$, А", ha="center", va="center", fontsize=FONT + 7, color=D_)
ax.plot([GX(2), GX(12)], [GY(10), GY(0)], color=G_, lw=2.6, zorder=2)
ax.plot([GX(2), GX(12)], [GY(5), GY(0)], color=G_, lw=2.6, zorder=2)
dv.num_badge(ax, 1116, 434, 1, r=35, fc=D_, fs=FONT + 4)
dv.num_badge(ax, 1009, 605, 2, r=35, fc=D_, fs=FONT + 4)
ax.text(1202, 1015, "Рис. 2", ha="center", va="center", fontsize=FONT + 8, color=D_, fontweight="bold")
# Рис. 1
W_ = dict(color=D_, lw=2.2, zorder=2)
ax.plot([257, 97, 97, 221], [632, 632, 288, 288], **W_)
ax.plot([305, 420, 420], [288, 288, 498], **W_)
ax.plot([420, 420, 270], [582, 632, 632], **W_)
ax.plot([270, 270], [580, 688], **W_)
ax.plot([257, 257], [616, 650], color=D_, lw=5, zorder=2)
for (cx_, cy_), t_ in (((263, 288), "$V$"), ((420, 540), "A")):
    ax.add_patch(Circle((cx_, cy_), 42, fc="white", ec=D_, lw=2.2, zorder=3))
    ax.text(cx_, cy_ + 2, t_, ha="center", va="center", fontsize=FONT + 9, color=D_, zorder=4)
ax.add_patch(Circle((97, 447), 6, fc=D_, ec="none", zorder=4))
ax.plot([97, 195], [447, 447], **W_)
ax.add_patch(Rectangle((195, 420), 111, 54, fc="#cfd4d6", ec=D_, lw=2.2, zorder=3))
ax.plot([420, 252, 252], [357, 357, 395], **W_)
ax.annotate("", xy=(252, 420), xytext=(252, 392), arrowprops=dict(arrowstyle="-|>", color=D_, lw=2.2,
                                                                   mutation_scale=18, shrinkA=0, shrinkB=0), zorder=3)
ax.text(272, 765, "Рис. 1", ha="center", va="center", fontsize=FONT + 8, color=D_, fontweight="bold")
save(fig, out("t14_emf_graphs"))

# Проводник АБ на проволочках, источник (+ к А), реостат (левый конец + ползунок), магнит N справа от проводника
# (как в оригинале, 1687×525)
fig, ax = dv.canvas_px(1687, 525)
D_, GR = dv.DARK, "#6b7880"
ax.plot([612, 848], [182, 38], color=GR, lw=2.4, zorder=1)
for i in range(13):
    t = (i + 0.3) / 13
    x_, y_ = 612 + 236 * t, 182 - 144 * t
    ax.plot([x_, x_ + 6], [y_, y_ - 20], color=GR, lw=2.2, zorder=1)
ax.plot([644, 644], [163, 458], color=GR, lw=2.2, zorder=2)
ax.plot([821, 821], [55, 345], color=GR, lw=2.2, zorder=2)
for p_ in ((644, 187), (821, 82)):
    ax.add_patch(Circle(p_, 7, fc=D_, ec="none", zorder=4))
# цепь: А → провод → (+) батарея (−) → диагональ → вверх → ползунок реостата; Б → левый конец реостата
yd = lambda x: 187 - (x - 868) * 105 / 179  # noqa: E731
ax.plot([644, 868, 932], [187, 187, yd(932)], color=D_, lw=2.2, zorder=3)
ax.plot([945, 1047, 980, 980, 932, 932], [yd(945), 82, 82, 33, 33, 52], color=D_, lw=2.2, zorder=3)
ax.annotate("", xy=(932, 70), xytext=(932, 50), arrowprops=dict(arrowstyle="-|>", color=D_, lw=2.2,
                                                                 mutation_scale=18, shrinkA=0, shrinkB=0), zorder=3)
ax.plot([932, 932], [110, 190], color=D_, lw=2.2, zorder=3)
ax.plot([945, 945], [128, 157], color=D_, lw=5, zorder=3)
ax.text(906, 187, "+", ha="center", va="center", fontsize=FONT + 6, color=D_)
ax.text(972, 153, "−", ha="center", va="center", fontsize=FONT + 6, color=D_)
ax.plot([821, 909], [82, 82], color=D_, lw=2.2, zorder=3)
ax.add_patch(FancyBboxPatch((909, 70), 46, 25, boxstyle="round,pad=0,rounding_size=2", fc="#cfd4d6", ec=D_, lw=2.2,
                            zorder=4))
# проводник АБ
ax.plot([644, 825], [458, 348], color=D_, lw=12 * 72 / 150, solid_capstyle="round", zorder=4)
ax.plot([644, 825], [458, 348], color="#d0d5d8", lw=7 * 72 / 150, solid_capstyle="round", zorder=5)
ax.text(617, 475, "А", ha="center", va="center", fontsize=FONT + 8, color=D_)
ax.text(852, 330, "Б", ha="center", va="center", fontsize=FONT + 8, color=D_)
# магнит
NB, SR = "#2f8cff", "#ef5350"
dx_, dy_ = 75, -45
for x0_, x1_, fc in ((791, 901, NB), (901, 1012, SR)):
    ax.add_patch(Polygon([(x0_, 417), (x1_, 417), (x1_ + dx_, 417 + dy_), (x0_ + dx_, 417 + dy_)], fc=fc, ec=D_,
                         lw=2.2, joinstyle="round", zorder=5))
    ax.add_patch(Rectangle((x0_, 417), x1_ - x0_, 82, fc=fc, ec=D_, lw=2.2, zorder=5))
ax.add_patch(Polygon([(1012, 417), (1012 + dx_, 417 + dy_), (1012 + dx_, 499 + dy_), (1012, 499)], fc=SR, ec=D_,
                     lw=2.2, joinstyle="round", zorder=5))
ax.text(846, 460, "$N$", ha="center", va="center", fontsize=FONT + 9, color="white", zorder=6)
ax.text(950, 460, "$S$", ha="center", va="center", fontsize=FONT + 9, color="white", zorder=6)
save(fig, out("t14_conductor_magnet"))

# Рис. а: рельсы LM и KN, проводник слева (v вправо), B — от нас, лампа MN. Рис. б: S(t)
# (как в оригинале, 2298×1076: клетки графика квадратные, 2 с × 100 см²)
fig, ax = dv.canvas_px(2298, 1076)
D_ = dv.DARK
FS = FONT + 10
X_ = lambda t: 1323 + 46 * t  # noqa: E731
Y_ = lambda s: 895 - 0.921 * s  # noqa: E731
for t in range(2, 15, 2):
    ax.plot([X_(t)] * 2, [Y_(0), Y_(800)], color="#a7b0b5", lw=1.6, zorder=1)
for s in range(100, 801, 100):
    ax.plot([X_(0), X_(14)], [Y_(s)] * 2, color="#a7b0b5", lw=1.6, zorder=1)
for p0, p1 in (((X_(0), Y_(0)), (2112, Y_(0))), ((X_(0), Y_(0)), (X_(0), 28))):
    ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle="-|>", color=D_, lw=2.4, mutation_scale=26,
                                                      shrinkA=0, shrinkB=0), zorder=3)
for t in range(2, 15, 2):
    ax.plot([X_(t)] * 2, [Y_(0) - 18, Y_(0) + 18], color=D_, lw=2.4, zorder=3)
    ax.text(X_(t), 950, str(t), ha="center", va="center", fontsize=FS, color=D_)
for s in range(100, 801, 100):
    ax.plot([X_(0) - 18, X_(0) + 18], [Y_(s)] * 2, color=D_, lw=2.4, zorder=3)
    if s % 200 == 0:
        ax.text(X_(0) - 24, Y_(s), str(s), ha="right", va="center", fontsize=FS, color=D_)
ax.text(1272, 950, "0", ha="center", va="center", fontsize=FS, color=D_)
ax.text(2080, 950, "$t$, с", ha="center", va="center", fontsize=FS, color=D_)
ax.text(1300, 48, "$S$, см²", ha="right", va="center", fontsize=FS, color=D_)
ax.plot([X_(0), X_(4), X_(8), X_(14)], [Y_(800), Y_(800), Y_(400), Y_(100)], color="#1f9a46", lw=3.4, zorder=2,
        solid_joinstyle="round")
ax.text(1640, 1030, "Рис. б", ha="center", va="center", fontsize=FS - 1, color=D_, fontweight="bold")
# Рис. а
for y_ in (542, 853):
    ax.plot([146, 1080], [y_, y_], color=D_, lw=18 * 72 / 150, solid_capstyle="butt", zorder=2)
ax.plot([241, 241], [487, 913], color=D_, lw=2.6, zorder=3)
ax.plot([894, 894], [542, 853], color=D_, lw=2.6, zorder=1)
for t_, x_, y_ in (("L", 190, 492), ("K", 198, 915), ("M", 903, 492), ("N", 886, 915)):
    ax.text(x_, y_, f"${t_}$", ha="center", va="center", fontsize=FS, color=D_)
ax.annotate("", xy=(407, 700), xytext=(241, 700), arrowprops=dict(arrowstyle="-|>", color=D_, lw=2.6,
                                                                   mutation_scale=34, shrinkA=0, shrinkB=0), zorder=3)
ax.text(365, 648, r"$\vec{v}$", ha="center", va="center", fontsize=FS + 2, color=D_)
ax.add_patch(Circle((514, 737), 50, fc="white", ec=D_, lw=2.6, zorder=3))
for s_ in (1, -1):
    ax.plot([514 - 35, 514 + 35], [737 - 35 * s_, 737 + 35 * s_], color=D_, lw=2.6, zorder=3)
ax.text(612, 768, r"$\vec{B}$", ha="center", va="center", fontsize=FS + 2, color=D_)
# светящаяся лампа: звёздочка лучей вокруг колбы
star = []
for k in range(40):
    a = math.radians(k * 9 + 90)
    rr = 86 if k % 2 == 0 else 46
    star.append((894 + rr * math.cos(a), 697 + rr * math.sin(a)))
ax.add_patch(Polygon(star, fc="#fde68a", ec=D_, lw=2, joinstyle="miter", zorder=4))
ax.add_patch(Circle((894, 697), 36, fc="#fef9c3", ec=D_, lw=2.6, zorder=5))
for s_ in (1, -1):
    ax.plot([894 - 25, 894 + 25], [697 - 25 * s_, 697 + 25 * s_], color=D_, lw=2.6, zorder=5)
ax.text(612, 1030, "Рис. а", ha="center", va="center", fontsize=FS - 1, color=D_, fontweight="bold")
save(fig, out("t14_rails_lamp"))

# ℰ слева; R₁ сверху; R₃ ∥ R₂ (вертикальные, R₃ ближе); R₄ снизу
c = Circuit(size=(5.4, 3.8))
c.battery(0, 1.2, vertical=True)
c.ax.text(-0.45, 1.25, "ℰ", ha="right", va="center", fontsize=FONT + 3)
c.wire((0, 1.28), (0, 2.4))
c.resistor_on(0, 2.6, 2.4, "$R_1$")
c.resistor_on(0, 2.6, 0, "$R_4$", label_side=-1)
c.wire((0, 0), (0, 1.12))
c.wire((2.6, 2.4), (3.8, 2.4), (3.8, 1.85))
c.wire((2.6, 2.4), (2.6, 1.85))
c.wire((2.6, 0), (3.8, 0), (3.8, 0.55))
c.wire((2.6, 0), (2.6, 0.55))
c.resistor(2.6, 1.2, "$R_3$", vertical=True, label_side=-1)
c.resistor(3.8, 1.2, "$R_2$", vertical=True)
c.node(2.6, 2.4)
c.node(2.6, 0)
c.save(out("t14_resistors"))

# Пластины на расстоянии d (рис. 1) и d/2 (рис. 2), подключены к клеммам «−» и «+»
fig, ax = canvas((7.4, 3.6))
for x0, gap, lb, cap in ((0, 1.6, "d", "Рис. 1"), (4.4, 0.8, "d/2", "Рис. 2")):
    xl, xr = x0 + 1.0 - gap / 2, x0 + 1.0 + gap / 2
    for x in (xl, xr):
        ax.plot([x, x], [0.9, 3.0], color=INK, lw=4, solid_capstyle="butt", zorder=3)
    wire(ax, (xl, 1.95), (x0 - 0.2, 1.95), (x0 - 0.2, 0), (x0 + 0.62, 0))
    wire(ax, (xr, 1.95), (x0 + 2.2, 1.95), (x0 + 2.2, 0), (x0 + 1.38, 0))
    for x, s in ((x0 + 0.72, "−"), (x0 + 1.28, "+")):
        ax.add_patch(Circle((x, 0), 0.1, fc="white", ec=INK, lw=1.6, zorder=4))
        ax.text(x, 0.18, s, ha="center", va="bottom", fontsize=FONT + 1)
    arrow(ax, (xl, 3.3), (xr, 3.3), color=MUTED, lw=1.3, ms=12, style="<|-|>")
    for x in (xl, xr):
        wire(ax, (x, 3.05), (x, 3.45), color=MUTED, lw=1.0)
    ax.text(x0 + 1.0, 3.42, lb, ha="center", va="bottom", fontsize=FONT, style="italic")
    ax.text(x0 + 1.0, -0.35, cap, ha="center", va="top", fontsize=FONT, fontweight="bold")
finish(fig, ax, "t14_capacitor_plates", (-0.6, 7.0), (-0.9, 4.0))


# ═════════════ ЕГЭ №15 ═════════════

# Свет: воздух → глицерин, α > β
fig, ax = canvas((4.8, 4.6))
ax.add_patch(Rectangle((-2.2, -2.4), 4.4, 2.4, fc=FILL, ec=INK, lw=1.6))
ax.text(-2.05, 0.15, "воздух", ha="left", va="bottom", fontsize=FONT - 1, color=MUTED)
ax.text(-2.05, -2.25, "глицерин", ha="left", va="bottom", fontsize=FONT - 1, color=MUTED)
wire(ax, (0, 2.3), (0, -2.4), color=MUTED, lw=1.3, ls=(0, (5, 4)))
a, b = math.radians(38), math.asin(math.sin(math.radians(38)) / 1.47)
ray(ax, (-2.6 * math.sin(a), 2.6 * math.cos(a)), (0, 0))
ray(ax, (0, 0), (2.4 * math.sin(b), -2.4 * math.cos(b)), end_arrow=True)
ax.add_patch(Arc((0, 0), 1.8, 1.8, theta1=90, theta2=90 + 38, color=INK, lw=1.4))
ax.text(-0.38, 1.12, "α", ha="center", va="bottom", fontsize=FONT + 2)
bd = math.degrees(b)
ax.add_patch(Arc((0, 0), 2.2, 2.2, theta1=-90, theta2=-90 + bd, color=INK, lw=1.4))
ax.text(0.28, -1.32, "β", ha="left", va="top", fontsize=FONT + 2)
finish(fig, ax, "t15_light_glycerin", (-2.4, 2.4), (-2.6, 2.4))

# ℰ сверху; R₁ последовательно; R₂ ∥ реостат R₃ (ползунок снизу, к левому узлу)
c = Circuit(size=(5.8, 3.8))
c.wire((0, 1.8), (0, 3.0), (2.42, 3.0))
c.battery(2.5, 3.0)
c.ax.text(2.6, 3.42, "ℰ", ha="left", va="bottom", fontsize=FONT + 3)
c.wire((2.58, 3.0), (5.0, 3.0), (5.0, 1.8))
c.resistor_on(0, 2.6, 1.8, "$R_1$")
c.resistor_on(2.6, 5.0, 1.8, "$R_2$")
c.node(2.6, 1.8)
c.node(5.0, 1.8)
c.resistor(3.8, 0.8, "$R_3$")
c.wire((4.45, 0.8), (5.0, 0.8), (5.0, 1.8))
c.wire((2.6, 1.8), (2.6, 0.0), (3.8, 0.0))
rheo_arrow(c.ax, 3.8, 0.0, 0.59)
c.save(out("t15_rheostat_parallel"))


def lc_graph(ax, fn, letter=None, ylabel=None, tmark_dash=True):
    """Маленький график величины за период T (T = 1)."""
    ax.axis("off")
    arrow(ax, (0, 0), (1.22, 0), lw=1.5, ms=14)
    arrow(ax, (0, -1.25), (0, 1.4), lw=1.5, ms=14)
    xs = [i / 300 for i in range(301)]
    ax.plot(xs, [fn(x) for x in xs], color=ACCENT, lw=LW + 0.4, zorder=3)
    ax.text(1.22, 0.1, "t", ha="center", va="bottom", fontsize=FONT, style="italic")
    ax.plot([1, 1], [-0.06, 0.06], color=INK, lw=1.4)
    ax.text(1.03, -0.08, "T", ha="left", va="top", fontsize=FONT, style="italic")
    if tmark_dash and abs(fn(1)) > 0.15:
        ax.plot([1, 1], [0, fn(1)], color=MUTED, lw=1.1, ls=(0, (4, 3)))
    ax.text(-0.04, -0.06, "0", ha="right", va="top", fontsize=FONT - 1)
    if ylabel:
        ax.text(0.05, 1.4, ylabel, ha="left", va="center", fontsize=FONT, style="italic")
    if letter:
        badge(ax, -0.3, 1.2, letter)
    ax.set_xlim(-0.45, 1.35)
    ax.set_ylim(-1.35, 1.6)


TWO = 2 * math.pi
# Сверху I(t) = cos; А — энергия катушки (cos², период T/2); Б — напряжение (sin)
fig = plt.figure(figsize=(8.4, 5.6))
lc_graph(fig.add_axes([0.28, 0.58, 0.44, 0.4]), lambda x: math.cos(TWO * x), ylabel="I")
lc_graph(fig.add_axes([0.02, 0.05, 0.44, 0.4]), lambda x: math.cos(TWO * x) ** 2, "А")
lc_graph(fig.add_axes([0.54, 0.05, 0.44, 0.4]), lambda x: math.sin(TWO * x), "Б")
save(fig, out("t15_lc_current_graphs"))


def lc_circuit_switch(ax):
    """Источник (− слева, + справа) сверху; C в средней ветви; переключатель К: 1 — к «+», 2 — к катушке L."""
    c = circ_on(ax)
    c.wire((0, 0), (0, 3.0), (0.5, 3.0))
    c.terminal(0.6, 3.0)
    c.terminal(1.4, 3.0)
    ax.text(0.6, 3.18, "−", ha="center", va="bottom", fontsize=FONT + 1)
    ax.text(1.4, 3.18, "+", ha="center", va="bottom", fontsize=FONT + 1)
    c.wire((1.5, 3.0), (2.7, 3.0), (2.7, 2.2))
    dot(ax, 2.7, 2.2)
    dot(ax, 0, 1.6)
    c.wire((0, 1.6), (1.11, 1.6))
    cap_h(ax, 1.2, 1.6, label="C", dy=0.42)
    c.wire((1.29, 1.6), (2.1, 1.6))
    dot(ax, 2.1, 1.6)
    c.wire((2.1, 1.6), (2.66, 2.15))           # в положении 1 (до t = 0)
    ax.text(2.05, 1.85, "К", ha="right", va="bottom", fontsize=FONT)
    dot(ax, 2.7, 1.0)
    ax.text(2.9, 2.2, "1", ha="left", va="center", fontsize=FONT)
    ax.text(2.9, 1.0, "2", ha="left", va="center", fontsize=FONT)
    c.wire((2.7, 1.0), (2.7, 0), (2.1, 0))
    coil_h(ax, 0.6, 2.1, 0)
    c.wire((0.6, 0), (0, 0))
    ax.text(1.35, 0.6, "L", ha="center", va="bottom", fontsize=FONT + 1, style="italic")
    ax.set_xlim(-0.4, 3.4)
    ax.set_ylim(-0.4, 3.7)


# Сверху схема; А — энергия катушки (sin², период T/2); Б — заряд левой обкладки (−cos)
fig = plt.figure(figsize=(8.4, 6.0))
lc_circuit_switch(fig.add_axes([0.32, 0.55, 0.36, 0.43]))
lc_graph(fig.add_axes([0.02, 0.04, 0.44, 0.4]), lambda x: math.sin(TWO * x) ** 2, "А")
lc_graph(fig.add_axes([0.54, 0.04, 0.44, 0.4]), lambda x: -math.cos(TWO * x), "Б")
save(fig, out("t15_lc_switch_graphs"))

# α-частица между пластинами (+ сверху, − снизу), отклоняется к «−» на угол α
# (как в оригинале, в координатах 2576×770: частица на траектории, её скорость и угол α к горизонтали)
fig, ax = dv.canvas_px(2576, 770)
D_, GR_, G_ = dv.DARK, "#6b7880", "#1f9a46"
FS = FONT + 22
for y_, s_ in ((99, "+"), (675, "−")):
    ax.plot([764, 1853], [y_, y_], color=D_, lw=10 * 72 / 150, solid_capstyle="round", zorder=2)
    for x_ in (803, 968, 1113, 1273, 1444, 1610, 1776):
        ax.text(x_, 43 if y_ < 300 else 722, s_, ha="center", va="center", fontsize=FS, color=D_)
DS = dict(color=GR_, lw=2.6, ls=(0, (7, 5)), zorder=1)
ax.plot([810, 1835], [383, 383], **DS)
k_ = 2.04e-4
xs_ = [810 + i * 11 for i in range(101)]
ax.plot(xs_, [383 + k_ * (x - 810) ** 2 for x in xs_], **DS)
sl_ = 2 * k_ * (1577 - 810)
yp = 383 + k_ * (1577 - 810) ** 2
x_t = 1577 - (yp - 383) / sl_
ax.plot([x_t, 2005], [383, yp + sl_ * (2005 - 1577)], **DS)
AR = dict(arrowstyle="-|>", color=D_, lw=2.6, mutation_scale=44, shrinkA=0, shrinkB=0)
ax.annotate("", xy=(812, 383), xytext=(635, 383), arrowprops=AR, zorder=4)
ax.text(708, 330, r"$\vec{v}$", ha="center", va="center", fontsize=FS, color=D_)
L_ = 215
ux_, uy_ = 1 / math.hypot(1, sl_), sl_ / math.hypot(1, sl_)
ax.annotate("", xy=(1577 + L_ * ux_, yp + L_ * uy_), xytext=(1577, yp), arrowprops=AR, zorder=4)
for c_ in ((610, 383), (1577, yp)):
    ax.add_patch(Circle(c_, 25, fc=G_, ec=D_, lw=2.6, zorder=5))
R_ = 1650 - x_t
ax.add_patch(Arc((x_t, 383), 2 * R_, 2 * R_, theta1=0, theta2=math.degrees(math.atan(sl_)), color=D_, lw=2.6,
                 zorder=3))
ax.text(1713, 455, r"$\alpha$", ha="center", va="center", fontsize=FS, color=D_)
AD = dict(arrowstyle="<|-|>", color=GR_, lw=2.6, mutation_scale=44, shrinkA=0, shrinkB=0)
ax.annotate("", xy=(1005, 670), xytext=(1005, 104), arrowprops=AD, zorder=3)
ax.text(965, 330, "$d$", ha="center", va="center", fontsize=FS, color=GR_)
save(fig, out("t15_alpha_capacitor"))

# U слева; сверху — к ползунку реостата R₂ (вертикальный); нижний вывод R₂ → R₁ → U
c = Circuit(size=(4.8, 3.8))
c.wire((0, 1.8), (0, 3.0), (2.9, 3.0), (2.9, 1.6))
c.ax.annotate("", xy=(3.38, 1.6), xytext=(2.9, 1.6),
              arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=16, shrinkA=0, shrinkB=0),
              zorder=5)
c.resistor(3.6, 1.6, "$R_2$", vertical=True)
c.wire((3.6, 0.95), (3.6, 0), (2.45, 0))
c.resistor(1.8, 0, "$R_1$", label_side=-1)
c.wire((1.15, 0), (0, 0), (0, 1.0))
c.node(0, 1.8)
c.node(0, 1.0)
c.ax.text(-0.2, 1.4, "U", ha="right", va="center", fontsize=FONT + 3, style="italic")
c.save(out("t15_rheostat_series"))


def lc_circuit_key(ax):
    """Источник (+ слева, − справа) через ключ К; L в средней ветви, C внизу."""
    c = circ_on(ax)
    c.wire((0, 0), (0, 3.0), (0.5, 3.0))
    c.terminal(0.6, 3.0)
    c.terminal(1.2, 3.0)
    ax.text(0.6, 3.18, "+", ha="center", va="bottom", fontsize=FONT + 1)
    ax.text(1.2, 3.18, "−", ha="center", va="bottom", fontsize=FONT + 1)
    c.wire((1.3, 3.0), (1.6, 3.0))
    c.key(1.6, 3.0, 2.5)
    c.wire((2.5, 3.0), (2.9, 3.0), (2.9, 0), (1.54, 0))
    cap_h(ax, 1.45, 0, label="C", dy=0.42)
    c.wire((1.36, 0), (0, 0))
    dot(ax, 0, 1.6)
    dot(ax, 2.9, 1.6)
    c.wire((0, 1.6), (0.7, 1.6))
    coil_h(ax, 0.7, 2.2, 1.6)
    c.wire((2.2, 1.6), (2.9, 1.6))
    ax.text(1.45, 2.2, "L", ha="center", va="bottom", fontsize=FONT + 1, style="italic")
    ax.set_xlim(-0.4, 3.3)
    ax.set_ylim(-0.6, 3.7)


# Сверху схема; А — заряд правой обкладки (sin); Б — ток в катушке (cos)
fig = plt.figure(figsize=(8.4, 6.0))
lc_circuit_key(fig.add_axes([0.32, 0.55, 0.36, 0.43]))
lc_graph(fig.add_axes([0.02, 0.04, 0.44, 0.4]), lambda x: math.sin(TWO * x), "А")
lc_graph(fig.add_axes([0.54, 0.04, 0.44, 0.4]), lambda x: math.cos(TWO * x), "Б")
save(fig, out("t15_lc_coil_graphs"))


# ═════════════ ЕГЭ №16 ═════════════

p = Plot((0, 250), (0, 100), size=(6.4, 4.2), grid_x=rng(0, 250, 50), grid_y=rng(0, 100, 25))
p.axes("t, с", "N, 10¹⁸")
p.xticks([50, 100, 150, 200, 250])
p.yticks([25, 50, 75, 100])
p.curve(lambda t: 100 * 2 ** (-t / 50), 0, 250)
p.finish(out("t16_halflife_eu"))

p = Plot((0, 35), (0, 7), size=(6.4, 4.6), grid_x=rng(0, 35, 5), grid_y=rng(0, 7, 1))
p.axes("t, мин", "N, 10²⁰")
p.xticks([5, 10, 15, 20, 25, 30, 35])
p.yticks([1, 2, 3, 4, 5, 6, 7])
p.curve(lambda t: 6 * 2 ** (-t / 5), 0, 30)
p.finish(out("t16_halflife_ir"))

p = Plot((0, 9), (0, 10), size=(5.8, 4.8), grid_x=rng(0, 9, 1.5), grid_y=rng(0, 10, 1))
p.axes("t, мин", "N, 10²⁰")
p.xticks([1.5, 3, 4.5, 6, 7.5, 9])
p.yticks([2, 4, 6, 8, 10])
for nm, (x, y) in {"1": (1.5, 2), "2": (3, 4), "3": (4.5, 5.5), "4": (6, 7.5)}.items():
    p.point(x, y, nm, dx=0.15, dy=0.15)
p.finish(out("t16_pb_points"))

p = Plot((0, 36), (0, 10), size=(6.4, 4.8), grid_x=rng(0, 36, 6), grid_y=rng(0, 10, 1))
p.axes("t, мин", "N, 10²⁰")
p.xticks([6, 12, 18, 24, 30, 36])
p.yticks([2, 4, 6, 8, 10])
for nm, (x, y) in {"A": (0, 8), "1": (6, 5), "2": (12, 3), "3": (18, 1), "4": (30, 1)}.items():
    p.point(x, y, nm, dx=0.6, dy=0.15)
p.finish(out("t16_chromium_points"))

# Фрагмент таблицы Менделеева (периоды 2–4, группы I–III)
fig, ax = canvas((7.6, 5.2))
cw, ch, c0, c1 = 2.0, 1.25, 1.0, 0.8
rows = [
    [("Li", 3, "ЛИТИЙ", "$7_{93}\\ \\ 6_{7}$"), ("Be", 4, "БЕРИЛЛИЙ", "$9_{100}$"),
     ("B", 5, "БОР", "$11_{80}\\ \\ 10_{20}$")],
    [("Na", 11, "НАТРИЙ", "$23_{100}$"), ("Mg", 12, "МАГНИЙ", "$24_{79}\\ 26_{11}\\ 25_{10}$"),
     ("Al", 13, "АЛЮМИНИЙ", "$27_{100}$")],
    [("K", 19, "КАЛИЙ", "$39_{93}\\ \\ 41_{6{,}7}$"), ("Ca", 20, "КАЛЬЦИЙ", "$40_{97}\\ \\ 44_{2{,}1}$"),
     ("Sc", 21, "СКАНДИЙ", "$45_{100}$")],
    [("Cu", 29, "МЕДЬ", "$63_{69}\\ \\ 65_{31}$"), ("Zn", 30, "ЦИНК", "$64_{49}\\ 66_{28}\\ 68_{19}$"),
     ("Ga", 31, "ГАЛЛИЙ", "$69_{60}\\ \\ 71_{40}$")],
]
rnames = ["II", "III", "IV", "V"]
for r, row in enumerate(rows):
    y = -(r + 1) * ch
    ax.add_patch(Rectangle((c0, y), c1, ch, fc="#f8fafc", ec=INK, lw=1.6))
    ax.text(c0 + c1 / 2, y + ch / 2, rnames[r], ha="center", va="center", fontsize=FONT)
    for i, (sym, z, name, iso) in enumerate(row):
        x = c0 + c1 + i * cw
        ax.add_patch(Rectangle((x, y), cw, ch, fc="white", ec=INK, lw=1.6))
        ax.text(x + 0.12, y + ch - 0.1, sym, ha="left", va="top", fontsize=FONT + 2, fontweight="bold")
        ax.text(x + cw - 0.12, y + ch - 0.1, str(z), ha="right", va="top", fontsize=FONT)
        ax.text(x + cw / 2, y + ch * 0.47, name, ha="center", va="center", fontsize=FONT - 6)
        ax.text(x + cw / 2, y + 0.1, iso, ha="center", va="bottom", fontsize=FONT - 2)
for nm, r0, n in (("2", 0, 1), ("3", 1, 1), ("4", 2, 2)):
    y = -(r0 + n) * ch
    ax.add_patch(Rectangle((0, y), c0, n * ch, fc="#f8fafc", ec=INK, lw=1.6))
    ax.text(c0 / 2, y + n * ch / 2, nm, ha="center", va="center", fontsize=FONT + 1)
ax.text(c0 / 2, 0.1, "период", ha="center", va="bottom", fontsize=FONT - 4, color=MUTED)
ax.text(c0 + c1 / 2, 0.1, "ряд", ha="center", va="bottom", fontsize=FONT - 4, color=MUTED)
for i, g in enumerate(("I", "II", "III")):
    ax.text(c0 + c1 + i * cw + cw / 2, 0.1, g + " группа", ha="center", va="bottom", fontsize=FONT - 4,
            color=MUTED)
finish(fig, ax, "t16_mendeleev", (-0.1, c0 + c1 + 3 * cw + 0.1), (-4 * ch - 0.1, 0.55))


# ═════════════ ЕГЭ №17 ═════════════

def levels(name, lv, arrows_, top_label=None, size=(4.6, 4.4), num=False):
    """Диаграмма уровней: lv — [(y, подпись)], arrows_ — [(x, y_от, y_до, подпись)]."""
    fig, ax = canvas(size)
    ymax = max(y for y, _ in lv)
    wire(ax, (0, -0.35), (0, ymax + 0.35), lw=1.6)
    for y, s in lv:
        dashed = s in ("0",)
        wire(ax, (0, y), (4.2, y), lw=1.3 if dashed else LW, ls=(0, (6, 4)) if dashed else "-")
        ax.text(-0.15, y, s, ha="right", va="center", fontsize=FONT)
    for x, y1, y2, s in arrows_:
        arrow(ax, (x, y1), (x, y2), color=ACCENT, lw=2.2, ms=20)
        dot(ax, x, y1, r=0.06, color=ACCENT)
        if s:
            ax.text(x, -0.12, s, ha="center", va="top", fontsize=FONT)
    if top_label:
        ax.text(0.12, ymax + 0.35, top_label, ha="left", va="center", fontsize=FONT)
    finish(fig, ax, name, (-1.4, 4.5), (-0.7 if num else -0.4, ymax + 0.6))


levels("t17_levels_numbered",
       [(0, "$E_0$"), (2.2, "$E_1$"), (3.6, "$E_2$"), (4.5, "$E_3$"), (5.05, "$E_4$"), (5.9, "0")],
       [(1.0, 2.2, 0, "1"), (1.8, 3.6, 0, "2"), (2.6, 0, 4.5, "3"), (3.4, 0, 5.05, "4")], num=True)

ev = {0: 6.0, -0.5: 5.25, -0.9: 4.65, -1.5: 3.8, -3.4: 2.5, -13.6: 0}
levels("t17_levels_ev", [(y, _num(v) if v else "0") for v, y in ev.items()],
       [(1.0, ev[-1.5], ev[-13.6], None), (1.9, ev[-0.9], ev[-13.6], None),
        (2.8, ev[-13.6], ev[-0.9], None), (3.7, ev[-13.6], ev[-0.5], None)], top_label="E, эВ")


def photo_graphs(name, labels=True):
    """А — гипербола E(λ), Б — ноль до порога, затем прямая."""
    fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.8))
    for ax, L in zip(axs, ("А", "Б")):
        ax.axis("off")
        arrow(ax, (0, 0), (4.4, 0), lw=1.5, ms=14)
        arrow(ax, (0, 0), (0, 4.4), lw=1.5, ms=14)
        ax.text(-0.1, -0.1, "0", ha="right", va="top", fontsize=FONT - 1)
        badge(ax, -0.8, 4.2, L)
        ax.set_xlim(-1.2, 4.8)
        ax.set_ylim(-0.6, 4.8)
    a, b = axs
    f = lambda x: 1.2 / x + 0.35  # noqa: E731 — гипербола со сдвигом, чтобы кривая шла над осью
    xs = [0.32 + i * (3.8 - 0.32) / 300 for i in range(301)]
    a.plot(xs, [f(x) for x in xs], color=ACCENT, lw=LW + 0.4, zorder=3)
    if labels:
        for x in (0.5, 1.0, 1.6, 2.4, 3.2):
            a.plot([x, x], [0, f(x)], color=MUTED, lw=1.0, ls=(0, (4, 3)))
            a.plot([0, x], [f(x), f(x)], color=MUTED, lw=1.0, ls=(0, (4, 3)))
            a.plot(x, f(x), "o", color=ACCENT, ms=6, zorder=4)
        a.text(0.12, 4.4, "E", ha="left", va="center", fontsize=FONT, style="italic")
        a.text(4.4, 0.12, "λ", ha="center", va="bottom", fontsize=FONT + 1)
        b.text(0.12, 4.4, "E", ha="left", va="center", fontsize=FONT, style="italic")
        b.text(4.4, 0.12, "ν", ha="center", va="bottom", fontsize=FONT + 1)
    b.plot([0, 1.4, 3.8], [0, 0, 3.9], color=ACCENT, lw=LW + 0.4, zorder=3)
    save(fig, out(name))


photo_graphs("t17_graphs")
photo_graphs("t17_graphs_photo", labels=False)


# ═════════════ ЕГЭ №19: приборы ═════════════

# Как в оригиналах: светящаяся лампа на подставке, прибор-коробка с полочкой клемм, лупа со шкалой.

# Вольтметр 0–5 В, цена деления 0,2 В, стрелка — 4,6 В
fig, ax = dv.canvas_px(1687, 991)
lt = dv.glow_lamp(ax, 5, 55)
sc = [(0, 5, 1, 0.2, {v: str(v) for v in range(6)}, True)]
tops, arc = dv.school_meter(ax, 3, 55, "V", sc, 4.6, [715, 995], italic_letter=True)
dv.thick_wire(ax, [lt[0], (215, 700), (420 + 50, 615), (640, 455), (720, 470), tops[0]], alpha=0.92)
dv.thick_wire(ax, [lt[1], (452, 745), (505, 700), (905, 450), (990, 465), tops[1]], alpha=0.92)
dv.zoom_lens(ax, 1445, 228, 132, arc, sc, 4.6, 1.7, 4.4, (1248, 262))
save(fig, out("t19_voltmeter_half"))

# Амперметр: шкалы 0–0,6 А и 0–3 А, подключён к клеммам «0» и «0,6 А», стрелка — 0,2 А (= 1 А по нижней)
fig, ax = dv.canvas_px(1687, 879)
lt = dv.glow_lamp(ax, 0, 0)
up = {-0.2: "−0,2", 0: "0", 0.2: "0,2", 0.4: "0,4", 0.6: "0,6"}
sc = [(-0.2, 0.6, 0.2, 0.04, up, True), (-1, 3, 1, 0.2, {v: str(v) for v in range(-1, 4)}, False)]
tops, arc = dv.school_meter(ax, 0, 0, "A", sc, 0.2, [712, 848, 990], shelf_labels=["0", "0,6A", "3A"])
dv.thick_wire(ax, [lt[1], (460, 650), (635, 430), (700, 420), tops[0]])
dv.thick_wire(ax, [tops[1], (870, 350), (960, 328), (1330, 287)])
dv.zoom_lens(ax, 1440, 172, 145, arc, sc, 0.2, 1.9, 0.31, (1232, 215), oy=0.22)
save(fig, out("t19_ammeter_two_scales"))

# Динамометр 0–5 Н, цена деления 0,1 Н, показание 4,1 Н; на крючке груз (как в оригинале, пиксели 1687×1218)
def dyn_scale(ax, X, Y, x_edge, y0, clip=None, fs=FONT - 2, lw=2.0, inside=None):
    """Шкала 0–5 Н (13,28 px на 0,1 Н в координатах оригинала) от края x_edge вправо; X, Y — преобразование
    в координаты рисунка (для лупы). inside(x, y) — рисовать подпись только если True."""
    arts = []
    for i in range(51):
        y = y0 + i * 13.28
        L = 87 if i % 10 == 0 else (63 if i % 5 == 0 else 37)
        arts += ax.plot([X(x_edge), X(x_edge + L)], [Y(y), Y(y)], color=dv.DARK, lw=lw, zorder=3)
        if i % 10 == 0:
            q = (X(x_edge + 76), Y(y - 16))
            if inside is None or inside(*q):
                arts.append(ax.text(q[0], q[1], str(i // 10), ha="center", va="center", fontsize=fs,
                                    fontweight="bold", color=dv.DARK, zorder=3))
    if clip is not None:
        for art in arts:
            art.set_clip_path(clip.get_path(), clip.get_transform())
    return arts


def dyn_pointer(ax, xc, y, k=1.0, clip=None):
    pts = [(xc - 102 * k, y), (xc + 108 * k, y), (xc + 30 * k, y + 13 * k), (xc - 25 * k, y + 13 * k)]
    arts = [Polygon(pts, fc="#16a34a", ec=dv.DARK, lw=1.4, zorder=5),
            Rectangle((xc - 31 * k, y + 5 * k), 57 * k, 23 * k, fc="#16a34a", ec=dv.DARK, lw=1.6, zorder=5)]
    for art in arts:
        ax.add_patch(art)
        if clip is not None:
            art.set_clip_path(clip.get_path(), clip.get_transform())


fig, ax = dv.canvas_px(1687, 1218)
ident = lambda v: v  # noqa: E731
ax.add_patch(Rectangle((540, 38), 285, 882, fc="white", ec=dv.DARK, lw=2, zorder=1))
ax.plot([540, 682, 825], [52, 75, 52], color=dv.DARK, lw=1.6, zorder=2)
ax.add_patch(FancyBboxPatch((668, 8), 28, 30, boxstyle="round,pad=0,rounding_size=12", fc="white", ec=dv.DARK,
                            lw=1.6, zorder=2))
ax.add_patch(Circle((682, 22), 6, fc="white", ec=dv.DARK, lw=1.2, zorder=3))
ax.add_patch(Circle((682, 56), 4, fc="white", ec=dv.DARK, lw=1.2, zorder=3))
ax.plot([682, 682, 715], [60, 95, 98], color=dv.DARK, lw=1.6, zorder=3)
zz_x, zz_y = [], []
for i in range(67):
    zz_x.append(715 if i % 2 == 0 else 652)
    zz_y.append(98 + i * 6.6)
ax.plot(zz_x + [682], zz_y + [545], color=dv.DARK, lw=2, zorder=3)
ax.text(592, 135, "Н", ha="center", va="center", fontsize=FONT + 6, fontweight="bold", color=dv.DARK)
dyn_scale(ax, ident, ident, 540, 208)
ax.add_patch(FancyBboxPatch((676, 540), 12, 378, boxstyle="round,pad=0,rounding_size=5", fc="#cbd5e1", ec=dv.DARK,
                            lw=1.4, zorder=4))
dyn_pointer(ax, 682, 208 + 4.1 * 132.8)
ax.add_patch(Arc((682, 918), 75, 56, theta1=180, theta2=360, color=dv.DARK, lw=1.6, zorder=2))
ax.plot([645, 645], [905, 918], color=dv.DARK, lw=1.6)
ax.plot([719, 719], [905, 918], color=dv.DARK, lw=1.6)
ax.plot([682, 682, 676, 682, 690, 682, 682], [918, 975, 985, 995, 1005, 1015, 1068], color=dv.DARK, lw=1.6)
ax.add_patch(FancyBboxPatch((647, 1068), 76, 140, boxstyle="round,pad=0,rounding_size=8", fc="#16a34a",
                            ec=dv.DARK, lw=1.8, zorder=2))
for j in range(6):
    ax.add_patch(Circle((685, 1083 + j * 22), 7, fc="white", ec=dv.DARK, lw=1.2, zorder=3))
# лупа
zc = Circle((1253, 470), 243, fc="white", ec=dv.DARK, lw=2.4, zorder=2)
ax.add_patch(zc)
kz = 258.0
X = lambda v: 1060 + (v - 540) * kz / 132.8          # noqa: E731
Y = lambda v: 322 + (v - (208 + 4 * 132.8)) * kz / 132.8   # noqa: E731
ln, = ax.plot([1060, 1060], [150, 800], color=dv.DARK, lw=2.4, zorder=3)
ln.set_clip_path(zc.get_path(), zc.get_transform())
dyn_scale(ax, X, Y, 540, 208, clip=zc, fs=FONT + 14, lw=4,
          inside=lambda x, y: math.dist((x, y), (1253, 470)) < 205)
rod = Rectangle((1272, 150), 26, 700, fc="#cbd5e1", ec=dv.DARK, lw=1.8, zorder=4)
ax.add_patch(rod)
rod.set_clip_path(zc.get_path(), zc.get_transform())
dyn_pointer(ax, 1285, Y(208 + 4.1 * 132.8), k=kz / 132.8, clip=zc)
ax.plot(1013, 495, "o", color=dv.DARK, ms=9, zorder=6)
ax.annotate("", xy=(850, 525), xytext=(1013, 495),
            arrowprops=dict(arrowstyle="-|>", color=dv.DARK, lw=2.4, mutation_scale=22, shrinkA=0, shrinkB=0))
save(fig, out("t19_dynamometer"))


# ЕГЭ №19: шприц, шланг и манометр со вставкой-увеличением (как в оригинале, пиксели 1687×959)
fig, ax = dv.canvas_px(1687, 959)
ax.plot([552, 552, 600, 840, 1080, 1130, 1130], [152, 130, 60, 20, 60, 130, 152], color="white", lw=0)
hx = [552 + (1130 - 552) * t / 60 for t in range(61)]
hy = [150 - 128 * math.sin(math.pi * t / 60) ** 0.45 for t in range(61)]
ax.plot(hx, hy, color=dv.DARK, lw=17, solid_capstyle="butt", zorder=1)
ax.plot(hx, hy, color="#64748b", lw=13, solid_capstyle="butt", zorder=1.1)
for x_ in (552, 1130):
    ax.add_patch(Rectangle((x_ - 18, 146), 36, 11, fc="#64748b", ec=dv.DARK, lw=1.4, zorder=2))
ax.add_patch(Rectangle((467, 447), 171, 261, fc="#bfdbfe", ec="none", zorder=1))
ax.add_patch(Rectangle((467, 400), 171, 47, fc="#64748b", ec=dv.DARK, lw=1.4, zorder=2))
ax.add_patch(Rectangle((467, 157), 171, 551, fc="none", ec=dv.DARK, lw=2, zorder=3))
for i in range(26):                       # 0…50 мл, деление 2 мл, 10 мл = 78,5 px
    y = 163 + i * 7.85 * 2
    big = i % 5 == 0
    ax.plot([467, 545 if big else 513], [y, y], color=dv.DARK, lw=2 if big else 1.4, zorder=3)
    if big and i:
        ax.text(551, y, f"{i * 2}" + ("ml" if i == 25 else ""), ha="left", va="center", fontsize=FONT + 3,
                family="DejaVu Serif", color=dv.DARK, zorder=3)
ax.add_patch(FancyBboxPatch((398, 696), 309, 33, boxstyle="round,pad=0,rounding_size=6", fc="#e2e8f0", ec=dv.DARK,
                            lw=1.6, zorder=2))
for x_ in (418, 650):
    ax.add_patch(FancyBboxPatch((x_, 703), 38, 7, boxstyle="round,pad=0,rounding_size=3", fc="white", ec=dv.DARK,
                                lw=1.2, zorder=3))
ax.add_patch(Rectangle((521, 729), 64, 18, fc=dv.DARK, zorder=2))
ax.add_patch(Rectangle((541, 747), 22, 205, fc=dv.DARK, zorder=2))
dv.manometer_body(ax, 1129, 157, bulge=0.5)
dv.gauge(ax, 1129, 399, 134, 136, FONT - 8)
# вставка-увеличение
ia = dv.inset_px(fig, ax, 793, 628, 1118, 950)
ia.add_patch(Rectangle((793, 628), 325, 322, fc="#16a34a", ec="none"))
dv.gauge(ia, 1062, 950, 134 * 2.28, 136, FONT + 4, lw_k=2.2, lab_r=0.645, lab_dy=12)
ax.add_patch(FancyBboxPatch((793, 628), 325, 322, boxstyle="round,pad=0,rounding_size=8", fc="none", ec=dv.DARK,
                            lw=2, zorder=8))
save(fig, out("t19_manometer_given"))

# ЕГЭ №19: стакан с водой (1) и термометром, шланг, манометр (2), две лупы (как в оригинале, 1688×1037)
fig, ax = dv.canvas_px(1688, 1037)
D_ = dv.DARK
SANS = "DejaVu Sans"
# стакан: задняя половина верхнего края
ax.add_patch(Arc((648, 724), 324, 76, theta1=180, theta2=360, color=D_, lw=2, zorder=1))
# термометр: края трубки и капилляр как функции y
xL = lambda y: 483 + (y - 172) * 29 / 558
xR = lambda y: 548 + (y - 172) * 30 / 558
xC = lambda y: 515 + (y - 172) * 28 / 558
ax.add_patch(Polygon([(xL(172), 172), (xR(172), 172), (xR(735), 735), (xL(735), 735)], fc="white", ec=D_, lw=2,
                     zorder=5))
ax.add_patch(Polygon([(xC(176) - 5, 178), (xC(176) + 5, 178), (xC(735) + 5, 735), (xC(735) - 5, 735)], fc="white",
                     ec=D_, lw=1.2, zorder=6))
ax.add_patch(Arc((xC(176), 178), 10, 10, theta1=180, theta2=360, color=D_, lw=1.2, zorder=6))
ax.add_patch(Polygon([(xC(263) - 3, 263), (xC(263) + 3, 263), (xC(735) + 3, 735), (xC(735) - 3, 735)],
                     fc="#ef4444", ec="none", zorder=6.1))
labs = [203, 250, 305, 355, 402, 449, 493, 540, 584, 626, 668]          # подписи 50…0…50
lines = [y + 13 for y in labs]
for i, t in enumerate(range(50, -51, -10)):
    y, yl = labs[i], lines[i]
    if t >= 0:
        ax.text(xR(y) - 14, y, str(t), ha="center", va="center", fontsize=FONT - 5, color=D_, family=SANS, zorder=6)
        ax.plot([xC(yl) + 5, xR(yl)], [yl, yl], color=D_, lw=1.4, zorder=6)
        ax.plot([xL(yl), xL(yl) + 22], [yl, yl], color=D_, lw=1.4, zorder=6)
    else:
        ax.text(xL(y) + 13, y, str(-t), ha="center", va="center", fontsize=FONT - 5, color=D_, family=SANS, zorder=6)
        ax.plot([xL(yl), xC(yl) - 5], [yl, yl], color=D_, lw=1.4, zorder=6)
        ax.plot([xR(yl) - 22, xR(yl)], [yl, yl], color=D_, lw=1.4, zorder=6)
    if i < len(labs) - 1:
        ym = (yl + lines[i + 1]) / 2
        if t > 0:
            ax.plot([xL(ym), xL(ym) + 13], [ym, ym], color=D_, lw=1.4, zorder=6)
        else:
            ax.plot([xR(ym) - 13, xR(ym)], [ym, ym], color=D_, lw=1.4, zorder=6)
ax.text(497, 187, "°C", ha="center", va="center", fontsize=FONT - 6, color=D_, family=SANS, zorder=6)
# зелёный колпачок
cap = [(510 + 48 * math.cos(math.radians(a)), 55 - 13 * math.sin(math.radians(a))) for a in range(0, 181, 10)]
cap += [(470, 168)] + [(512 + 42 * math.cos(math.radians(a)), 160 + 8 * math.sin(math.radians(a)))
                       for a in range(180, -1, -10)][1:] + [(553, 168)]
ax.add_patch(Polygon(cap, fc="#16a34a", ec=D_, lw=2, zorder=5.5, joinstyle="round"))
bx = list(range(467, 557, 4))
ax.plot(bx, [113 + 10 * ((x - 511) / 45) ** 2 for x in bx], color=D_, lw=2, zorder=5.6)
ax.add_patch(Circle((512, 215), 53, fc="none", ec=D_, lw=2, zorder=7))
# зелёная манжета термометра в стакане
ax.add_patch(Polygon([(494, 733), (586, 733)] + [(540 + 46 * math.cos(math.radians(a)), 780 + 12 * math.sin(math.radians(a)))
                                                for a in range(0, 181, 10)], fc="#16a34a", ec=D_, lw=2, zorder=7))
ax.add_patch(Ellipse((540, 733), 92, 26, fc="#15803d", ec=D_, lw=2, zorder=7.1))
# вода: поверхность (эллипс) и толща
WC = "#7fb5f5"
wpts = [(648 + 158 * math.cos(math.radians(a)), 757 - 38 * math.sin(math.radians(a))) for a in range(180, -1, -5)]
ax.add_patch(Polygon(wpts + [(795, 988), (497, 988)], fc=WC, ec="none", alpha=0.75, zorder=8))
ax.add_patch(Ellipse((648, 757), 316, 76, fc="none", ec="#3b82f6", lw=2, zorder=8.1))
# внутренняя пробирка (видна сквозь воду)
ax.add_patch(Ellipse((638, 731), 146, 38, fc="none", ec=D_, lw=2, zorder=8.5))
ax.plot([565, 530], [731, 988], color=D_, lw=2, zorder=8.5)
ax.plot([711, 680], [731, 988], color=D_, lw=2, zorder=8.5)
# стеклянная трубка от пробирки к шлангу
ax.add_patch(Polygon([(657, 632), (690, 632), (680, 725), (640, 725)], fc="white", ec=D_, lw=2, zorder=9))
# передний край стакана и стенки
ax.add_patch(Arc((648, 724), 324, 76, theta1=0, theta2=180, color=D_, lw=2, zorder=9))
ax.add_patch(Arc((648, 730), 318, 80, theta1=0, theta2=180, color=D_, lw=2, zorder=9))
ax.plot([486, 497], [720, 988], color=D_, lw=2, zorder=9)
ax.plot([810, 795], [720, 988], color=D_, lw=2, zorder=9)
for i, t in enumerate(range(10, 81, 10)):
    y = 780 + i * 29.7
    x = 635 - i * 3.2
    ax.plot([x - 46, x - 18], [y - 4, y - 2], color=D_, lw=1.8, zorder=9)
    ax.text(x, y, str(t), ha="center", va="center", fontsize=FONT - 5, color=D_, family=SANS, zorder=9)
# манометр 2
body = [(895, 662), (1028, 662), (1043, 675), (1052, 700), (1058, 760), (1063, 820), (1062, 870), (1055, 915),
        (1035, 945), (1000, 966), (950, 972), (900, 966), (860, 945), (843, 915), (838, 870), (839, 820), (846, 760),
        (860, 710), (872, 680), (884, 666)]
ax.add_patch(Polygon(body, fc="#16a34a", ec=D_, lw=2, zorder=3, joinstyle="round"))
ax.plot([871, 884, 898], [690, 703, 713], color=D_, lw=1.8, zorder=3.1)
ax.plot([898, 940, 988], [713, 711, 717], color=D_, lw=1.8, zorder=3.1)
ax.plot([988, 1010, 1035], [717, 698, 687], color=D_, lw=1.8, zorder=3.1)
ax.plot([898, 885, 872, 868], [713, 760, 820, 870], color=D_, lw=1.8, zorder=3.1)
ax.add_patch(Circle((945, 875), 93, fc="white", ec=D_, lw=2, zorder=2.9))
dv.gauge(ax, 945, 873, 86, 40, FONT - 7, family=SANS, labels=range(20, 301, 20), lab_r=0.74, minor=False, needle=False)
th = math.radians(180 + 1.125 * 40)
ux, uy = math.sin(th), -math.cos(th)
ax.plot([945 - 30 * ux, 945 + 84 * ux], [873 - 30 * uy, 873 + 84 * uy], color=D_, lw=2, zorder=5)
ax.add_patch(Circle((945, 873), 9, fc=D_, zorder=6))
ax.add_patch(Circle((901, 905), 50, fc="none", ec=D_, lw=1.8, zorder=7))
dv.num_badge(ax, 735, 985, 1)
dv.num_badge(ax, 1092, 716, 2)
# лупа манометра: шкала 10…100, крупно
ia = dv.inset_px(fig, ax, 1052 - 182, 357 - 182, 1052 + 182, 357 + 182)
dv.gauge(ia, 1128, 307, 262, 40, FONT + 5, lw_k=1.8, vrange=(8, 106), labels=(20, 40, 60, 80, 100), family=SANS,
         needle=False, lab_dy=8)
ia.plot([1128, 1128 + 205 * ux], [307, 307 + 205 * uy], color=D_, lw=2.4, zorder=5)
ia.plot([1128, 1128 - 92 * ux], [307, 307 - 92 * uy], color=D_, lw=6, solid_capstyle="butt", zorder=5)
ia.add_patch(Circle((1128, 307), 23, fc="#6b7280", ec=D_, lw=3, zorder=6))
dv.mask_outside_circle(ia, 1052, 357, 178)
# лупа термометра (как в оригинале: 50 вверху, столбик до 40)
ib = dv.inset_px(fig, ax, 728 - 112, 128 - 112, 728 + 112, 128 + 112)
for x_ in (660, 718, 737, 803):
    ib.plot([x_, x_], [0, 260], color=D_, lw=2.2)
ib.add_patch(Rectangle((719, 178), 17, 80, fc="#ef4444", ec="none"))
for y in range(98, 250, 10):
    x0 = 682 if y == 128 else (690 if y == 178 else 703)
    ib.plot([x0, 718], [y, y], color=D_, lw=2)
ib.plot([737, 776], [128, 128], color=D_, lw=2)
ib.text(765, 100, "50", ha="center", va="center", fontsize=FONT + 6, color=D_, family=SANS, clip_on=True)
ib.text(765, 198, "40", ha="center", va="center", fontsize=FONT + 6, color=D_, family=SANS, clip_on=True)
ib.text(690, 72, "°C", ha="center", va="center", fontsize=FONT + 6, color=D_, family=SANS, clip_on=True)
dv.mask_outside_circle(ib, 728, 128, 108)
# шланг и линия к лупе — поверх (прозрачный слой, чтобы маска лупы их не закрыла)
ov = dv.inset_px(fig, ax, 0, 0, 1688, 1037)
P0, P1, P2, P3 = (673, 632), (668, 440), (935, 435), (958, 662)
ts = [k / 60 for k in range(61)]
hx = [(1 - t) ** 3 * P0[0] + 3 * (1 - t) ** 2 * t * P1[0] + 3 * (1 - t) * t * t * P2[0] + t ** 3 * P3[0] for t in ts]
hy = [(1 - t) ** 3 * P0[1] + 3 * (1 - t) ** 2 * t * P1[1] + 3 * (1 - t) * t * t * P2[1] + t ** 3 * P3[1] for t in ts]
ov.plot(hx, hy, color=D_, lw=30 * 72 / 150, solid_capstyle="butt", zorder=2)
ov.plot(hx, hy, color="white", lw=24 * 72 / 150, solid_capstyle="butt", zorder=2.1)
ov.annotate("", xy=(632, 195), xytext=(565, 228),
            arrowprops=dict(arrowstyle="-|>", color=D_, lw=2, mutation_scale=18, shrinkA=0, shrinkB=0), zorder=3)
ov.plot([918, 975], [858, 655], color=D_, lw=2, zorder=3)
ov.annotate("", xy=(1010, 535), xytext=(975, 655),
            arrowprops=dict(arrowstyle="-|>", color=D_, lw=2, mutation_scale=18, shrinkA=0, shrinkB=0), zorder=3)
save(fig, out("t19_manometer_half"))

# Комнатный термометр 0–50 °C, цена деления 1 °C, показание 22 °C (как в оригинале, 1687×928)
fig, ax = dv.canvas_px(1687, 928)
D_ = dv.DARK
ax.add_patch(FancyBboxPatch((722, 19), 243, 891, boxstyle="round,pad=0,rounding_size=12", fc="#16a34a", ec=D_,
                            lw=2.2))
ax.add_patch(FancyBboxPatch((746, 46), 194, 714, boxstyle="round,pad=0,rounding_size=10", fc="white", ec="none"))
TY = lambda v: 714 - v * 11.5  # noqa: E731
for v in range(-1, 52):
    y = TY(v)
    if v % 10 == 0:
        ax.plot([811, 911], [y, y], color=D_, lw=1.8)
        ax.text(805, y, str(v), ha="right", va="center", fontsize=FONT + 4, color=D_, family="DejaVu Sans",
                weight="bold")
    else:
        ax.plot([828, 894], [y, y], color=D_, lw=1.4)
ax.text(778, 85, "°C", ha="center", va="center", fontsize=FONT + 4, color=D_, family="DejaVu Sans",
        weight="bold")
# капилляр и резервуар
cap_ = [(853, 770), (853, 24)] + [(861 + 8 * math.cos(math.radians(a)), 24 - 8 * math.sin(math.radians(a)))
                                  for a in range(180, -1, -15)] + [(869, 770)]
ax.add_patch(Polygon(cap_, fc="white", ec=D_, lw=2, zorder=3))
ax.add_patch(Rectangle((854, TY(22)), 14, 790 - TY(22), fc="#ef5350", ec="none", zorder=3.1))
ax.plot([853, 853], [TY(22), 772], color=D_, lw=2, zorder=3.2)
ax.plot([869, 869], [TY(22), 772], color=D_, lw=2, zorder=3.2)
bulb = [(853, 770), (843, 788), (843, 865)] + [(861 + 18 * math.cos(math.radians(a)), 865 + 17 * math.sin(math.radians(a)))
                                              for a in range(180, -1, -15)] + [(879, 865), (879, 788), (869, 770)]
ax.add_patch(Polygon(bulb, fc="#ef5350", ec=D_, lw=2, zorder=3.3, joinstyle="round"))
save(fig, out("t19_thermometer"))


# ═════════════ ЕГЭ №20: выбор установок ═════════════

def numbered(ax, x, y, n):
    badge(ax, x, y, str(n))


# Динамометр с шариком в стакане с жидкостью (как в оригинале, 1687×732)
fig, ax = dv.canvas_px(1687, 732)
D_ = dv.DARK
BALL = {"медь": "#f0892e", "сталь": "#67737a", "алюминий": "#d1d5d8"}
LIQ = {"вода": "#a3cdfc", "керосин": "#f7dc90"}
# (номер, материал, жидкость, радиус шара, центр x, сдвиг ряда, отступ подписи материала)
setups = [(1, "медь", "вода", 22, 287, 0, 115), (2, "сталь", "керосин", 35, 846, 0, 111),
          (3, "сталь", "вода", 22, 1455, 0, 112), (4, "алюминий", "керосин", 22, 565, 390, 123),
          (5, "медь", "керосин", 22, 1173, 390, 113)]
badges = {1: (78, 57), 2: (635, 57), 3: (1250, 57), 4: (362, 432), 5: (978, 432)}
for n, mat, liq, r, c, dy, off in setups:
    yb = 268 + dy
    # стакан: жидкость и серые стенки
    ax.add_patch(FancyBboxPatch((c - 64, 218 + dy), 128, 100, boxstyle="round,pad=0,rounding_size=22",
                                fc=LIQ[liq], ec="none", zorder=1))
    ax.add_patch(Rectangle((c - 64, 218 + dy), 128, 40, fc=LIQ[liq], ec="none", zorder=1))
    wall = [(c - 67, 168 + dy), (c - 67, 297 + dy)] + \
           [(c - 42 + 25 * math.cos(math.radians(a)), 297 + dy + 25 * math.sin(math.radians(a))) for a in range(180, 89, -10)] + \
           [(c + 42 + 25 * math.cos(math.radians(a)), 297 + dy + 25 * math.sin(math.radians(a))) for a in range(90, -1, -10)] + \
           [(c + 67, 168 + dy)]
    ax.plot(*zip(*wall), color="#8a959c", lw=7 * 72 / 150, solid_joinstyle="round", zorder=2)
    # динамометр
    ax.add_patch(FancyBboxPatch((c - 28, 22 + dy), 56, 135, boxstyle="round,pad=0,rounding_size=5", fc="white",
                                ec=D_, lw=2, zorder=3))
    zz = [(c, 30 + dy)] + [(c + (9 if i % 2 else -9), 33 + dy + i * 7.5) for i in range(1, 9)] + [(c, 98 + dy)]
    ax.plot(*zip(*zz), color=D_, lw=1.8, zorder=4)
    ax.plot([c, c], [22 + dy, 30 + dy], color=D_, lw=1.8, zorder=4)
    ax.plot([c - 21, c + 2], [98 + dy, 98 + dy], color=D_, lw=2.2, zorder=4)
    ax.plot([c, c], [98 + dy, yb - r], color=D_, lw=1.8, zorder=4)
    ax.add_patch(Circle((c, yb), r, fc=BALL[mat], ec=D_, lw=2.4, zorder=5))
    # подписи и стрелка к шару
    ax.text(c - off, 228 + dy, mat, ha="right", va="center", fontsize=FONT + 5, color=D_, family="DejaVu Sans",
            weight="bold")
    x0, y0 = c - off + 13, 226 + dy
    L = math.hypot(c - x0, yb - y0)
    ax.annotate("", xy=(c - (c - x0) * r / L, yb - (yb - y0) * r / L), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=D_, lw=2, mutation_scale=20, shrinkA=0, shrinkB=0), zorder=6)
    ax.text(c + 82, 285 + dy, liq, ha="left", va="center", fontsize=FONT + 5, color=D_, family="DejaVu Sans",
            weight="bold")
    dv.num_badge(ax, *badges[n], n, r=35, fc=D_, fs=FONT + 5)
save(fig, out("t20_archimedes"))


def incline_panel(ax, n, badge_xy, tri, block_x, blk, mass, m_xy, alab, a_xy, arc_r, mu, mu_xy, arr, fs):
    """Панель с наклонной плоскостью в пикселях оригинала: tri = (x прямого угла, y верха, y низа, x острия)."""
    D_ = dv.DARK
    xr, yt, yb, xt = tri
    ax.add_patch(Polygon([(xr, yb), (xr, yt), (xt, yb)], fc="white", ec=D_, lw=2.2, joinstyle="round", zorder=2))
    L_ = math.hypot(xt - xr, yb - yt)
    d = ((xt - xr) / L_, (yb - yt) / L_)
    nrm = (d[1], -d[0])
    px, py = block_x, yt + (block_x - xr) * (yb - yt) / (xt - xr)
    bl, bh = blk
    ax.add_patch(Polygon([(px, py), (px + bl * d[0], py + bl * d[1]),
                          (px + bl * d[0] + bh * nrm[0], py + bl * d[1] + bh * nrm[1]),
                          (px + bh * nrm[0], py + bh * nrm[1])], fc="#16a34a", ec=D_, lw=2.2, joinstyle="round",
                         zorder=3))
    ang = math.degrees(math.atan2(yb - yt, xt - xr))
    ax.add_patch(Arc((xt, yb), 2 * arc_r, 2 * arc_r, theta1=180, theta2=180 + ang, color=D_, lw=1.8, zorder=2))
    ax.text(*m_xy, mass, ha="center", va="center", fontsize=fs, color=D_, zorder=4)
    ax.text(*a_xy, alab, ha="center", va="center", fontsize=fs + 2, color=D_, zorder=4)
    ax.text(*mu_xy, mu, ha="center", va="center", fontsize=fs + 1, color="#16a34a", zorder=4)
    ax.annotate("", xy=arr[1], xytext=arr[0],
                arrowprops=dict(arrowstyle="-|>", color="#16a34a", lw=2, mutation_scale=20, shrinkA=0, shrinkB=0),
                zorder=4)
    dv.num_badge(ax, *badge_xy, n, r=33, fc=D_, fs=FONT + 5)


# ЕГЭ №20: брусок на наклонной плоскости, 5 установок (как в оригинале, 1687×1036)
fig, ax = dv.canvas_px(1687, 1036)
for x0, y0, x1, y1, divs in ((95, 139, 1592, 473, (594, 1094)), (345, 563, 1342, 897, (844,))):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=12", fc="none",
                                ec="#9aa3a8", lw=2.2, zorder=1))
    for xd in divs:
        ax.plot([xd, xd], [y0, y1], color="#9aa3a8", lw=2.2, zorder=1)
A1, A2 = r"$\alpha$", r"$2\alpha$"
M1, M2 = r"$\mu$", r"$2\mu$"
FS1, FS2 = FONT + 9, FONT + 13
incline_panel(ax, 1, (141, 190), (152, 256, 360, 540), 268, (78, 42), r"$2m$", (333, 227), A1, (374, 340), 127,
              M1, (193, 418), ((213, 387), (278, 302)), FS1)
incline_panel(ax, 2, (641, 190), (649, 256, 360, 1038), 766, (78, 42), r"$m$", (842, 227), A1, (872, 340), 127,
              M2, (702, 422), ((711, 387), (776, 302)), FS1)
incline_panel(ax, 3, (1141, 190), (1143, 256, 360, 1532), 1260, (78, 42), r"$m$", (1337, 227), A1, (1366, 340), 127,
              M1, (1185, 418), ((1206, 387), (1270, 302)), FS1)
incline_panel(ax, 4, (387, 607), (469, 630, 817, 783), 574, (80, 44), r"$3m$", (668, 645), A2, (655, 780), 80,
              M1, (488, 865), ((505, 840), (597, 716)), FS2)
incline_panel(ax, 5, (899, 607), (980, 630, 817, 1294), 1085, (80, 44), r"$m$", (1193, 648), A2, (1165, 780), 80,
              M2, (995, 862), ((1015, 838), (1108, 716)), FS2)
save(fig, out("t20_incline"))


def small_circuit(ax, x0, y0, n, emf, r, R):
    numbered(ax, x0 - 0.5, y0 + 1.45, n)
    c = circ_on(ax)
    c.wire((x0, y0 + 0.58), (x0, y0 + 1.4), (x0 + 1.08, y0 + 1.4))
    c.battery(x0 + 1.15, y0 + 1.4)
    c.wire((x0 + 1.23, y0 + 1.4), (x0 + 2.3, y0 + 1.4), (x0 + 2.3, y0), (x0 + 1.75, y0))
    c.resistor(x0 + 1.15, y0, w=1.2)
    c.wire((x0 + 0.55, y0), (x0, y0), (x0, y0 + 0.18))
    c.meter(x0, y0 + 0.38, "A", r=0.22)
    ax.text(x0 + 1.35, y0 + 1.62, f"{emf}, {r}", ha="left", va="bottom", fontsize=FONT)
    ax.text(x0 + 1.15, y0 + 0.3, R, ha="center", va="bottom", fontsize=FONT)


fig, ax = canvas((8.4, 7.0))
for n, emf, r, R, (x, y) in ((1, "3ℰ", "r", "4R", (0.6, 4.8)), (4, "3ℰ", "2r", "4R", (4.6, 4.8)),
                             (2, "2ℰ", "2r", "R", (0.6, 2.4)), (5, "ℰ", "2r", "R", (4.6, 2.4)),
                             (3, "ℰ", "r", "4R", (2.6, 0))):
    small_circuit(ax, x, y, n, emf, r, R)
finish(fig, ax, "t20_internal_r", (-0.4, 7.6), (-0.5, 7.0))

# Одна цепь: источник ℰ, r сверху, амперметр слева, резистор R снизу (как в оригинале)
fig, ax = canvas((4.0, 2.6))
c = circ_on(ax)
x0, y0 = 0.0, 0.0
c.wire((x0, y0 + 0.58), (x0, y0 + 1.4), (x0 + 1.08, y0 + 1.4))
c.battery(x0 + 1.15, y0 + 1.4)
c.wire((x0 + 1.23, y0 + 1.4), (x0 + 2.3, y0 + 1.4), (x0 + 2.3, y0), (x0 + 1.75, y0))
c.resistor(x0 + 1.15, y0, w=1.2)
c.wire((x0 + 0.55, y0), (x0, y0), (x0, y0 + 0.18))
c.meter(x0, y0 + 0.38, "A", r=0.22)
ax.text(x0 + 1.35, y0 + 1.62, "ℰ, r", ha="left", va="bottom", fontsize=FONT)
ax.text(x0 + 1.15, y0 + 0.3, "R", ha="center", va="bottom", fontsize=FONT)
finish(fig, ax, "t20_circuit_emf_r_R", (-0.6, 2.7), (-0.5, 2.1))


def depth_vessel(ax, x, y, n, liquid, probe, shape="straight"):
    """Сосуд с жидкостью; датчик манометра на щупе на глубине probe от поверхности."""
    numbered(ax, x - 1.0, y + 2.6, n)
    top, lev = y + 2.0, y + 1.75
    if shape == "straight":
        inner = [(x - 0.7, top), (x - 0.7, y), (x + 0.7, y), (x + 0.7, top)]
        liq = [(x - 0.7, lev), (x - 0.7, y), (x + 0.7, y), (x + 0.7, lev)]
    else:
        wt, wb = (0.75, 0.45) if shape == "narrow" else (0.45, 0.75)
        k = lambda yy: wb + (wt - wb) * (yy - y) / (top - y)  # noqa: E731
        inner = [(x - wt, top), (x - wb, y), (x + wb, y), (x + wt, top)]
        liq = [(x - k(lev), lev), (x - wb, y), (x + wb, y), (x + k(lev), lev)]
    ax.add_patch(Polygon(liq, fc=FILL if liquid == "вода" else OIL, ec="none"))
    wire(ax, *inner, lw=LW + 0.6)
    hatch(ax, x - 1.1, x + 1.1, y - 0.04, step=0.2, lw=1.0)
    px = x + 0.3
    wire(ax, (px, y + 2.45), (px, lev - probe), lw=1.8)
    dot(ax, px, lev - probe, r=0.08)
    ax.add_patch(Rectangle((px - 0.9, y + 2.4), 0.9, 0.32, fc="white", ec=INK, lw=1.2))
    ax.text(px - 0.45, y + 2.56, "манометр", ha="center", va="center", fontsize=FONT - 7)
    ax.text(x - 0.15, y + 0.75, liquid, ha="center", va="center", fontsize=FONT - 3)


fig, ax = canvas((8.8, 6.4))
for n, liq, pr, sh, (x, y) in ((1, "вода", 0.35, "straight", (1.2, 3.3)), (2, "вода", 1.25, "straight", (4.2, 3.3)),
                               (3, "масло", 0.35, "straight", (7.2, 3.3)), (4, "масло", 1.25, "narrow", (2.7, 0)),
                               (5, "вода", 0.35, "wide", (5.7, 0))):
    depth_vessel(ax, x, y, n, liq, pr, sh)
finish(fig, ax, "t20_depth", (-0.2, 8.6), (-0.4, 6.2))


def cap_setup(ax, x, y, n, area, diel, d):
    """Конденсатор: пластины высотой h (S или 2S), диэлектрик толщиной d (d или 2d)."""
    h = 1.3 if area == "S" else 2.6
    w = 0.6 if d == "d" else 1.2
    numbered(ax, x + w / 2, y + h / 2 + 0.75, n)
    ax.add_patch(Rectangle((x, y - h / 2), w, h, fc="#e0f2fe" if diel == "стекло" else "#d6d3d1", ec="none"))
    for xx in (x, x + w):
        ax.plot([xx, xx], [y - h / 2, y + h / 2], color=INK, lw=3.5, solid_capstyle="butt")
    wire(ax, (x - 0.7, y), (x, y))
    wire(ax, (x + w, y), (x + w + 0.7, y))
    ax.text(x - 0.12, y + 0.12, area, ha="right", va="bottom", fontsize=FONT, style="italic")
    ax.text(x + w / 2, y, diel, ha="center", va="center", fontsize=FONT - 4, rotation=90 if w < 1 else 0)
    yy = y - h / 2 - 0.3
    arrow(ax, (x, yy), (x + w, yy), color=MUTED, lw=1.2, ms=10, style="<|-|>")
    ax.text(x + w / 2, yy - 0.08, "2d" if d == "2d" else "d", ha="center", va="top", fontsize=FONT, style="italic")


fig, ax = canvas((8.4, 6.6))
for n, area, diel, d, (x, y) in ((1, "S", "стекло", "d", (0.9, 5.2)), (2, "S", "керамика", "2d", (3.6, 5.2)),
                                 (3, "S", "керамика", "d", (6.9, 5.2)), (4, "2S", "стекло", "d", (2.3, 1.4)),
                                 (5, "2S", "керамика", "2d", (5.2, 1.4))):
    cap_setup(ax, x, y, n, area, diel, d)
finish(fig, ax, "t20_capacitor_dielectric", (-0.3, 8.3), (-0.4, 6.7))

print("ok")
