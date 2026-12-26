"""Блок 20: картинки №5 и №6 ЕГЭ (Банк ФИПИ, сборники Демидовой, демоверсии) — новые задачи.

Расположение, сетки и подписи — как в оригиналах (inbox/done/ege05, ege06), стиль — наш.
Запуск: python tools/redraw/block20.py [имя …]; результат — tools/redraw/preview/ (имена как в images/).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Arc, FancyBboxPatch, Polygon, Rectangle  # noqa: E402
from matplotlib.path import Path  # noqa: E402
import numpy as np  # noqa: E402

from kit import arrow, dim, finish, out, txt, wire  # noqa: E402
from style import ACCENT, FILL, FONT, GRID, INK, LW, MUTED, Plot, canvas, save, vec  # noqa: E402

ONLY = set(sys.argv[1:])
DASH = (0, (4, 4))


def want(name):
    return not ONLY or name in ONLY


def rng(a, b, s):
    return [round(a + i * s, 6) for i in range(round((b - a) / s) + 1)]


def monotone(xs, ys, n=300):
    """Плавная монотонная кривая через точки (кубические полиномы Эрмита, Фрич — Карлсон)."""
    xs, ys = np.array(xs, float), np.array(ys, float)
    h, d = np.diff(xs), np.diff(ys) / np.diff(xs)
    m = np.zeros(len(xs))
    m[0], m[-1] = max(0, 1.5 * d[0] - 0.5 * d[1]), d[-1]
    for i in range(1, len(xs) - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    pts = []
    for x in np.linspace(xs[0], xs[-1], n):
        i = min(np.searchsorted(xs, x, side="right") - 1, len(h) - 1)
        t = (x - xs[i]) / h[i]
        pts.append((x, (2*t**3 - 3*t**2 + 1) * ys[i] + (t**3 - 2*t**2 + t) * h[i] * m[i]
                    + (3*t**2 - 2*t**3) * ys[i + 1] + (t**3 - t**2) * h[i] * m[i + 1]))
    return pts


# №5, демоверсия 2022 и Демидова 2019: vₓ(t) тела 20 кг
for name, pts in (("t5_vx_t_20kg_demo22", [(0, 0), (30, 4), (60, 4), (70, 2), (100, 0)]),
                  ("t5_vx_t_20kg_20_60_80", [(0, 0), (20, 4), (60, 4), (80, 3), (100, 0)])):
    if want(name):
        p = Plot((0, 100), (0, 4), size=(7.0, 3.6), grid_x=rng(0, 100, 10), grid_y=rng(0, 4, 1), aspect="auto")
        p.axes("t, с", "vₓ, м/с")
        p.xticks(rng(10, 100, 10))
        p.yticks([1, 2, 3, 4])
        p.line(pts)
        p.finish(out(name))

# №5: координаты тел 1 (5 → 15 м за 20 с) и 2 (−5 → 5 м за 30 с); сетка 10 с × 5 м
if want("t5_x_t_two_lines"):
    p = Plot((0, 45), (-5, 17), size=(5.6, 4.6), grid_x=rng(0, 40, 10), grid_y=rng(-5, 15, 5), aspect="auto")
    p.axes("t, с", "x, м", yneg=-5)
    p.xticks([10, 20, 30, 40])
    for t in p.ax.texts:
        t.set_zorder(6)
        t.set_bbox(dict(fc="white", ec="none", pad=1.0))
    p.yticks([-5, 5, 10, 15], ["−5", "5", "10", "15"])
    p.line([(0, 5), (24, 17)])
    p.line([(0, -5), (45, 10)])
    p.text(20.5, 16.6, "1", color=ACCENT, weight="bold", ha="center", va="center")
    p.text(43, 11, "2", color=ACCENT, weight="bold", ha="center", va="center")
    p.finish(out("t5_x_t_two_lines"))

# №5: A — прямая x = −20 + 5t, B — парабола x = 30 − 1,25(t − 2)²
if want("t5_x_t_A_B_parabola_down"):
    p = Plot((0, 12), (-30, 32), size=(5.6, 5.4), grid_x=rng(0, 12, 2), grid_y=rng(-30, 30, 10), aspect="auto")
    p.axes("t, с", "x, м", origin=None, yneg=-30)
    p.xticks([2, 4, 6, 8, 10, 12])
    p.yticks(rng(-30, 30, 10), [str(int(v)).replace("-", "−") for v in rng(-30, 30, 10)])
    p.line([(0, -20), (10, 30)])
    p.curve(lambda t: 30 - 1.25 * (t - 2) ** 2, 0, 8.3)
    p.text(8.9, 17, "A", color=ACCENT, weight="bold", ha="center", va="center")
    p.text(4.3, 27.5, "B", color=ACCENT, weight="bold", ha="center", va="center")
    p.finish(out("t5_x_t_A_B_parabola_down"))

# №5: давление от глубины для воды (100 → 400 кПа) и эфира (100 → 311 кПа)
if want("t5_p_h_water_ether"):
    p = Plot((0, 30), (0, 450), size=(6.0, 5.2), grid_x=rng(0, 30, 2.5), grid_y=rng(0, 450, 25), aspect="auto")
    p.axes("h, м", "p, кПа")
    p.xticks([5, 10, 15, 20, 25, 30])
    p.yticks(rng(50, 450, 50))
    p.line([(0, 100), (30, 400)])
    p.line([(0, 100), (30, 311.7)])
    box = dict(fc="white", ec="none", pad=1.5)
    p.text(19, 345, "вода", ha="center", va="center", color=ACCENT, bbox=box)
    p.text(25, 226, "эфир", ha="center", va="center", color=ACCENT, bbox=box)
    p.finish(out("t5_p_h_water_ether"))

# №5: объём погружённой части цилиндра от плотности жидкости: 10 см³ до 1 г/см³, дальше 10/ρ
if want("t5_V_rho_cylinder"):
    p = Plot((0, 4), (0, 10), size=(6.2, 5.2), grid_x=rng(0, 4, 0.25), grid_y=rng(0, 10, 1), aspect="auto")
    p.axes("ρ, г/см³", "", origin="0")
    p.text(p.dx * 0.25, 10 + p.dy * 1.05, r"$V_{\mathrm{погр}}$, см³", ha="left", va="center")
    p.xticks(rng(0.5, 4, 0.5), ["0,5", "1,0", "1,5", "2,0", "2,5", "3,0", "3,5", "4,0"])
    p.yticks(rng(1, 10, 1))
    p.line([(0, 10), (1, 10)])
    p.curve(lambda r: 10 / r, 1, 4)
    p.finish(out("t5_V_rho_cylinder"))

# №5: два бака на полу лифта: 2a × a × a и a × a × 2a
if want("t5_two_tanks_lift"):
    fig, ax = canvas((7.0, 4.2))

    def tank(x, w, h, label, d=0.8, u=0.72):
        ax.add_patch(Polygon([(x, h), (x + d, h + u), (x + w + d, h + u), (x + w, h)], fc="#e0edff", ec=INK, lw=LW))
        ax.add_patch(Polygon([(x + w, 0), (x + w + d, u), (x + w + d, h + u), (x + w, h)], fc="#a9c8f5", ec=INK, lw=LW))
        ax.add_patch(Rectangle((x, 0), w, h, fc=FILL, ec=INK, lw=LW))
        txt(ax, x + w / 2, h / 2, label, weight="bold")
        for xx in (x, x + w):
            wire(ax, (xx, -0.05), (xx, -0.55), color=MUTED, lw=1.1, ls=DASH)
        dim(ax, (x, -0.42), (x + w, -0.42), "", off=(0, 0))
        txt(ax, x + w / 2, -0.75, "$2a$" if w > 2 else "$a$")
        for yy in (0, h):
            wire(ax, (x - 0.05, yy), (x - 0.5, yy), color=MUTED, lw=1.1, ls=DASH)
        dim(ax, (x - 0.38, 0), (x - 0.38, h), "", off=(0, 0))
        txt(ax, x - 0.55, h / 2, "$2a$" if h > 2 else "$a$", ha="right")
        o = 0.32
        wire(ax, (x + w + d, u), (x + w + d + o, u - o * 0.3), color=MUTED, lw=1.1, ls=DASH)
        dim(ax, (x + w + o, -o * 0.3), (x + w + d + o, u - o * 0.3), "", off=(0, 0))
        txt(ax, x + w + d / 2 + o + 0.22, u / 2 - 0.22, "$a$", ha="left")

    tank(0, 3.2, 1.6, "Бак 1")
    tank(6.2, 1.6, 3.2, "Бак 2")
    ax.set_xlim(-1.3, 9.6)
    ax.set_ylim(-1.1, 4.2)
    save(fig, out("t5_two_tanks_lift"))

# №5: проекция импульса: линейно убывает до t₁, затем постоянна до t₂
if want("t5_px_t_down_const"):
    fig, ax = canvas((5.2, 4.0))
    arrow(ax, (0, 0), (5.2, 0))
    arrow(ax, (0, 0), (0, 4.1))
    ax.plot([0, 2, 3.9], [3.5, 2.3, 2.3], color=ACCENT, lw=LW + 0.6, solid_capstyle="round")
    for x, s in ((2, "$t_1$"), (3.9, "$t_2$")):
        wire(ax, (x, 0), (x, 2.3), color=MUTED, lw=1.1, ls=DASH)
        txt(ax, x, -0.12, s, va="top")
    txt(ax, 5.2, -0.12, "$t$", va="top")
    txt(ax, -0.15, 4.0, "$p_x$", ha="right")
    txt(ax, -0.12, -0.12, "0", ha="right", va="top", size=-1)
    finish(fig, ax, "t5_px_t_down_const", pad=0.3)

# №5: сообщающиеся сосуды с поршнями M₁ и M₂, разность уровней h
if want("t5_pistons_M1_M2_h"):
    fig, ax = canvas((5.0, 4.8))
    x = (0, 2.0, 3.45, 5.45)
    y0, y1, l1, l2, top = 0, 0.4, 3.9, 2.5, 5.6
    ax.add_patch(Polygon([(x[0], y0), (x[3], y0), (x[3], l2), (x[2], l2), (x[2], y1), (x[1], y1), (x[1], l1), (x[0], l1)],
                         fc=FILL, ec="none", zorder=0))
    wire(ax, (x[0], top), (x[0], y0), (x[3], y0), (x[3], top))
    wire(ax, (x[1], top), (x[1], y1), (x[2], y1), (x[2], top))
    for a, b, y, h, s in ((x[0], x[1], l1, 0.55, "$M_1$"), (x[2], x[3], l2, 0.75, "$M_2$")):
        ax.add_patch(Rectangle((a, y), b - a, h, fc="white", ec=INK, lw=LW, hatch="//", zorder=2))
        txt(ax, (a + b) / 2, y + h + 0.38, s, size=1)
    wire(ax, (x[1], l1), (x[1] + 0.85, l1), lw=1.3)
    wire(ax, (x[2], l2), (x[2] - 0.85, l2), lw=1.3)
    arrow(ax, (2.72, l2), (2.72, l1), color=ACCENT, lw=1.6, ms=13, style="<|-|>")
    txt(ax, 2.55, (l1 + l2) / 2, "$h$", ha="right", color=ACCENT, size=1)
    txt(ax, 1.0, 2.1, r"$\rho$", size=1)
    finish(fig, ax, "t5_pistons_M1_M2_h", pad=0.2)

# №5: сила упругости резинового жгута F(x): крутой подъём у нуля, дальше всё положе
if want("t5_rubber_cord_F_x"):
    p = Plot((0, 4.8), (0, 5), size=(5.6, 4.6), aspect="auto")
    p.axes("x", "F")
    p.xticks([1, 2, 3, 4], [""] * 4)
    p.yticks([1, 2, 3, 4], ["mg", "2mg", "3mg", "4mg"])
    for y in (1, 4):
        p.line([(0, y), (4.6, y)], color=MUTED, lw=1.1, dashed=True, zorder=1)
    p.line([(v, 5.35 * v / (v + 1.02)) for v in np.linspace(0, 4.8, 200)])
    p.finish(out("t5_rubber_cord_F_x"))

# №5: кубик частично погружён в воду, сила F вниз
if want("t5_cube_pressed_water"):
    fig, ax = canvas((6.0, 3.8))
    ax.add_patch(Rectangle((0, 0), 6.4, 1.75, fc=FILL, ec="none", zorder=0))
    ax.plot([0, 6.4], [1.75, 1.75], color=ACCENT, lw=1.4, zorder=1)
    wire(ax, (0, 2.1), (0, 0), (6.4, 0), (6.4, 2.1), lw=LW + 1, color="#64748b", z=2)
    ax.add_patch(Rectangle((1.4, 0.8), 1.7, 1.7, fc="#fcd9a4", ec=INK, lw=LW, zorder=3))
    ax.add_patch(Rectangle((1.4, 0.8), 1.7, 0.95, fc=ACCENT, alpha=0.25, ec="none", zorder=4))
    vec(ax, 2.25, 3.9, 2.25, 2.5)
    txt(ax, 2.05, 3.5, r"$\vec F$", ha="right", size=2)
    txt(ax, 4.8, 0.85, "вода")
    finish(fig, ax, "t5_cube_pressed_water", pad=0.2)

# №5: путь s(t) и скорость v(t) шарика для настольного тенниса; клетка = t₁/3
if want("t5_tennis_ball_s_v"):
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 5.0), gridspec_kw=dict(width_ratios=[17.5, 19.5], wspace=0.12))
    # v — в клетках; путь — площадь под графиком v(t), нормированная на 7 клеток при t₃
    v = monotone([0, 1, 2, 3, 5, 6, 7.5, 9, 10.5, 15], [0, 2, 3.1, 3.9, 5, 5.4, 5.8, 5.96, 6, 6])
    s, acc = [(0, 0)], 0
    for (a, va), (b, vb) in zip(v, v[1:]):
        acc += (va + vb) / 2 * (b - a)
        s.append((b, acc))
    k = 7 / np.interp(9, *zip(*s))
    s = [(a, b * k) for a, b in s if b * k <= 15]
    for ax, pts, nx, ny, lab in ((axs[0], s, 15, 15, "$s$"), (axs[1], v, 17, 7, "$v$")):
        ax.axis("off")
        ax.set_aspect("equal")
        for i in range(nx + 1):
            ax.plot([i, i], [0, ny], color=GRID, lw=1, zorder=0)
        for j in range(ny + 1):
            ax.plot([0, nx], [j, j], color=GRID, lw=1, zorder=0)
        arrow(ax, (0, 0), (nx + 1.7, 0))
        arrow(ax, (0, 0), (0, ny + 1.7))
        ax.plot(*zip(*pts), color=ACCENT, lw=LW + 0.6, solid_capstyle="round", zorder=4)
        for i in range(1, 6):
            ax.plot([3 * i] * 2, [-0.2, 0.2], color=INK, lw=1.4)
            txt(ax, 3 * i, -0.4, f"$t_{i}$", va="top")
        txt(ax, nx + 1.6, -0.4, "$t$", va="top")
        txt(ax, -0.4, ny + 1.3, lab, ha="right")
        txt(ax, -0.4, -0.4, "0", ha="right", va="top", size=-1)
        ax.set_xlim(-1.6, 19.4 if nx == 17 else 17.4)
        ax.set_ylim(-2, 17.2)
    save(fig, out("t5_tennis_ball_s_v"))

# №6: камень брошен с высоты h под углом α; А — парабола ветвями вверх (не ноль в минимуме), Б — отрицательная константа
if want("t6_stone_Ek_ay_graphs"):
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 4.4), gridspec_kw=dict(width_ratios=[1.3, 1.7]))
    ax = axs[0]
    ax.axis("off")
    ax.set_aspect("equal")
    arrow(ax, (0, 0), (3.0, 0))
    arrow(ax, (0, 0), (0, 2.6))
    txt(ax, 3.0, -0.12, "$x$", va="top")
    txt(ax, -0.15, 2.6, "$y$", ha="right")
    txt(ax, -0.12, -0.12, "0", ha="right", va="top", size=-1)
    ax.plot([0, 2.2], [1.2, 1.2], color=MUTED, lw=1.1, ls=DASH)
    txt(ax, -0.15, 1.2, "$h$", ha="right")
    arrow(ax, (0, 1.2), (1.0, 1.9), color=ACCENT, lw=2.2)
    ax.plot(0, 1.2, "o", color=ACCENT, ms=6, zorder=6)
    txt(ax, 0.4, 1.85, r"$\vec v_0$", va="bottom", color=ACCENT)
    ax.add_patch(Arc((0, 1.2), 1.0, 1.0, theta1=0, theta2=35, color=INK, lw=1.2))
    txt(ax, 0.6, 1.33, r"$\alpha$", ha="left")
    ax.set_xlim(-0.6, 3.3)
    ax.set_ylim(-0.9, 3.3)
    ax = axs[1]
    ax.axis("off")
    ax.set_aspect("equal")

    def graph(y0, letter, fn, up, below=0.0):
        arrow(ax, (0, y0), (3.3, y0), ms=14)
        arrow(ax, (0, y0 - below), (0, y0 + up), ms=14)
        txt(ax, 3.3, y0 - 0.12, "$t$", va="top")
        txt(ax, -0.12, y0 - 0.1, "0", ha="right", va="top", size=-1)
        txt(ax, -0.75, y0 + up - 0.2, letter)
        xs = np.linspace(0, 2.6, 101)
        ax.plot(xs, [y0 + fn(x) for x in xs], color=ACCENT, lw=LW + 0.6, solid_capstyle="round", zorder=4)

    graph(2.1, "А)", lambda x: 0.28 + 0.55 * (x - 0.85) ** 2, up=2.2)
    graph(0, "Б)", lambda x: -0.9, up=0.9, below=1.3)
    ax.set_xlim(-1.1, 3.6)
    ax.set_ylim(-1.5, 4.5)
    save(fig, out("t6_stone_Ek_ay_graphs"))


# ═════════════ №6: схема сверху, графики А и Б под ней ═════════════

def setup_balcony(ax, v="$\\vec v_0$"):
    arrow(ax, (0, 0), (3.2, 0))
    arrow(ax, (0, 0), (0, 2.5))
    txt(ax, 3.2, -0.12, "$x$", va="top")
    txt(ax, -0.15, 2.45, "$y$", ha="right")
    txt(ax, -0.12, -0.12, "0", ha="right", va="top", size=-1)
    ax.plot([0, 2.2], [1.2, 1.2], color=MUTED, lw=1.1, ls=DASH)
    txt(ax, -0.15, 1.2, "$h$", ha="right")
    arrow(ax, (0, 1.2), (1.0, 1.9), color=ACCENT, lw=2.2)
    ax.plot(0, 1.2, "o", color=ACCENT, ms=7, zorder=6)
    txt(ax, 0.45, 1.8, v, va="bottom", color=ACCENT)
    ax.add_patch(Arc((0, 1.2), 1.0, 1.0, theta1=0, theta2=35, color=INK, lw=1.2))
    txt(ax, 0.62, 1.36, r"$\alpha$", ha="left")
    ax.set_xlim(-0.8, 3.6)
    ax.set_ylim(-0.6, 2.7)


def setup_pendulum(ax, v0=False):
    """Маятник: отклонён влево (или, при v0, выходит из равновесия со скоростью влево)."""
    from style import hatch
    hatch(ax, -0.7, 0.7, 2.6, down=False, step=0.2)
    arrow(ax, (-1.6, -0.35), (1.7, -0.35), color=MUTED if not v0 else INK)
    txt(ax, 1.7, -0.45, "$x$", va="top")
    txt(ax, 0, -0.45, "0", va="top", size=-1)
    if v0:
        ax.plot([0, 0], [2.6, -0.0], color=INK, lw=LW)
        for s in (-1, 1):
            ax.plot([0, s * 1.05], [2.6, 0.28], color=MUTED, lw=1.2, ls=DASH)
            ax.add_patch(plt.Circle((s * 1.05, 0.28), 0.12, fc="white", ec=INK, lw=1.5, zorder=5))
        ax.add_patch(plt.Circle((0, 0), 0.13, fc=ACCENT, ec=INK, lw=1.5, zorder=6))
        arrow(ax, (-0.13, 0), (-1.0, 0), color=ACCENT, lw=2.2)
        txt(ax, -0.55, 0.12, r"$\vec v_0$", va="bottom", color=ACCENT)
    else:
        ax.plot([0, 0], [2.6, -0.35], color=MUTED, lw=1.2, ls=DASH)
        ax.plot([0, -0.95], [2.6, 0.35], color=INK, lw=LW)
        import matplotlib.transforms as mt
        r = Rectangle((-0.15, -0.36), 0.3, 0.42, fc=ACCENT, ec=INK, lw=LW, zorder=4)
        r.set_transform(mt.Affine2D().rotate_deg(-22.9).translate(-0.95, 0.35) + ax.transData)
        ax.add_patch(r)
    ax.set_xlim(-2.2, 2.2)
    ax.set_ylim(-0.95, 2.95)


def setup_puck(ax):
    import math
    a = math.radians(17)
    c, s = math.cos(a), math.sin(a)
    arrow(ax, (0, 0), (3.0, 0), color=MUTED)
    arrow(ax, (0, 0), (0, 1.9), color=MUTED)
    txt(ax, 3.0, -0.12, "$x$", va="top")
    txt(ax, -0.15, 1.85, "$y$", ha="right")
    txt(ax, 0.05, -0.12, "0", va="top", size=-1)
    ax.plot([-0.5 * c, 2.9 * c], [-0.5 * s, 2.9 * s], color=INK, lw=LW)
    P = lambda u, w: (u * c - w * s, u * s + w * c)
    ax.add_patch(Polygon([P(-0.35, 0), P(0.35, 0), P(0.35, 0.32), P(-0.35, 0.32)], fc=ACCENT, ec=INK, lw=LW, zorder=4))
    arrow(ax, P(0.42, 0.3), P(1.3, 0.3), color=INK, lw=1.8)
    q = P(0.85, 0.42)
    txt(ax, *q, r"$\vec v_0$", va="bottom")
    ax.set_xlim(-0.9, 3.4)
    ax.set_ylim(-0.5, 2.1)


def setup_x(fn, t1, y0=0.0):
    def draw(ax):
        arrow(ax, (0, y0), (3.4, y0))
        arrow(ax, (0, min(y0, 0) - 0.05), (0, 2.6))
        txt(ax, 3.4, y0 - 0.12, "$t$", va="top")
        txt(ax, -0.15, 2.55, "$x$", ha="right")
        txt(ax, -0.12, y0 - 0.02, "0", ha="right", va="top", size=-1)
        xs = [x for x in np.linspace(0, 3.1, 400) if -0.02 <= fn(x) <= 2.45]
        ax.plot(xs, [fn(x) for x in xs], color=ACCENT, lw=LW + 0.6, solid_capstyle="round", zorder=4)
        ax.plot([t1, t1], [y0, fn(t1)], color=MUTED, lw=1.1, ls=DASH)
        below = fn(t1) < y0
        txt(ax, t1, y0 + (0.1 if below else -0.12), "$t_1$", va="bottom" if below else "top")
        ax.set_xlim(-0.6, 3.8)
        ax.set_ylim(-0.6, 2.8)
    return draw


def comp6(name, setup, fa, fb, ya, yb, end=None, tick=None, tmax=1.0):
    """ya, yb — (низ, верх) оси; end — подпись конца (T, t₀) с пунктиром; tick — (t, подпись) на оси."""
    if not want(name):
        return
    if setup:
        fig = plt.figure(figsize=(8.0, 7.0))
        gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 1], hspace=0.08, wspace=0.1)
        ax = fig.add_subplot(gs[0, :])
        ax.axis("off")
        ax.set_aspect("equal")
        setup(ax)
        row = [fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])]
    else:
        fig, row = plt.subplots(1, 2, figsize=(8.0, 3.3), gridspec_kw=dict(wspace=0.1))
    for ax, fn, (lo, hi), letter in zip(row, (fa, fb), (ya, yb), "АБ"):
        ax.axis("off")
        arrow(ax, (0, 0), (1.28, 0), ms=14)
        arrow(ax, (0, lo - (0.12 if lo < 0 else 0)), (0, hi + 0.3), ms=14)
        ts = np.linspace(0, tmax, 401)
        ax.plot(ts, [fn(t) for t in ts], color=ACCENT, lw=LW + 0.6, solid_capstyle="round", zorder=4)
        txt(ax, 1.28, -0.08, "$t$", va="top")
        txt(ax, -0.05, -0.02 if lo < 0 else -0.06, "0", ha="right", va="top" if lo >= 0 else "center", size=-1)
        for t, s in ([(tmax, end)] if end else []) + ([tick] if tick else []):
            v = fn(t)
            if abs(v) > 0.05:
                ax.plot([t, t], [0, v], color=MUTED, lw=1.1, ls=DASH)
            ax.plot([t, t], [-0.03, 0.03], color=INK, lw=1.4)
            neg = v < -0.05
            txt(ax, t + (0.02 if end and t == tmax else 0), 0.07 if neg else -0.08, s, va="bottom" if neg else "top")
        ax.text(-0.2, hi + 0.15, letter, ha="center", va="center", color="white", fontsize=FONT, fontweight="bold",
                bbox=dict(boxstyle="circle,pad=0.25", fc=INK, ec=INK))
        ax.set_xlim(-0.32, 1.36)
        m = max(hi - lo, 1.0)
        ax.set_ylim(lo - 0.3, lo - 0.3 + m + 0.75)
    save(fig, out(name))


W = 2 * np.pi
cos2, sin2 = (lambda t: np.cos(W * t) ** 2), (lambda t: np.sin(W * t) ** 2)
# прежние №6: были только графики, без схемы из условия
comp6("graph52_q10", lambda ax: setup_balcony(ax, r"$\vec v$"), lambda t: 0.6, lambda t: 0.2 + 2.25 * (t - 1 / 3) ** 2, (0, 1), (0, 1.1))
comp6("graph54_q12", setup_pendulum, cos2, lambda t: -0.6 * np.cos(W * t), (0, 1), (-0.6, 0.6), end="$T$")
comp6("graph55_q13", setup_pendulum, cos2, lambda t: 0.6 * np.sin(W * t), (0, 1), (-0.6, 0.6), end="$T$")
comp6("graph56_q18", setup_x(lambda t: 2.3 - 0.75 * (t - 1.24) ** 2, 1.24), lambda t: 2.7 * (t - 0.4) ** 2,
      lambda t: 0.45 - 1.125 * t, (0, 1), (-0.6, 0.5), tick=(0.4, "$t_1$"))
comp6("graph57_q19", setup_puck, lambda t: -0.5, lambda t: 4 * (t - 0.5) ** 2, (-0.6, 0.4), (0, 1), end="$t_0$")
# новые
comp6("t6_x_8_2t2_graphs", None, lambda t: -0.45, lambda t: -0.85 * t, (-0.85, 0.3), (-0.85, 0.3))
comp6("t6_x_6_4t_3t2_graphs", None, lambda t: 0.5 - t, lambda t: 0.6, (-0.5, 0.5), (0, 1))
comp6("t6_pendulum_vx_x_graphs", setup_pendulum, lambda t: 0.6 * np.sin(W * t), lambda t: -0.6 * np.cos(W * t),
      (-0.6, 0.6), (-0.6, 0.6), end="$T$")
comp6("t6_pendulum_v0_Ek_vx_graphs", lambda ax: setup_pendulum(ax, True), cos2, lambda t: -0.6 * np.cos(W * t),
      (0, 1), (-0.6, 0.6), end="$T$")
comp6("t6_puck_x_E_graphs", setup_puck, lambda t: 4 * t * (1 - t), lambda t: 0.6, (0, 1), (0, 1), end="$t_0$")
comp6("t6_x_t_parabola_up_graphs", setup_x(lambda t: 0.05 + 0.75 * (t - 1.0) ** 2, 1.0, y0=1.05), lambda t: 0.7,
      lambda t: 1.4 * abs(t - 0.32), (0, 1), (0, 1), tick=(0.32, "$t_1$"))
if want("t6_spring_1_2_3"):
    from style import hatch, hatch_v, spring
    fig, ax = canvas((7.0, 2.6))
    hatch(ax, 0, 6.6, 0)
    hatch_v(ax, 0, 0, 1.4)
    spring(ax, 0, 3.4, 0.55, coils=9)
    ax.add_patch(Rectangle((3.4, 0), 1.1, 1.05, fc=ACCENT, ec=INK, lw=LW, zorder=3))
    for x, s in ((2.65, "1"), (3.95, "2"), (5.25, "3")):
        ax.plot([x, x], [-0.14, 0.14], color=INK, lw=1.8, zorder=5)
        txt(ax, x, -0.32, s, va="top")
    ax.set_xlim(-0.4, 6.8)
    ax.set_ylim(-0.95, 1.6)
    save(fig, out("t6_spring_1_2_3"))


def setup_stone_from_origin(ax):
    """Начало координат — в точке броска, высота h — вниз до земли."""
    from style import hatch
    hatch(ax, -0.6, 3.2, 0)
    arrow(ax, (0, 1.2), (3.2, 1.2))
    arrow(ax, (0, 0), (0, 2.7))
    txt(ax, 3.2, 1.08, "$x$", va="top")
    txt(ax, -0.15, 2.65, "$y$", ha="right")
    txt(ax, -0.15, 1.2, "0", ha="right", size=-1)
    txt(ax, -0.15, 0.6, "$h$", ha="right")
    arrow(ax, (0, 1.2), (1.0, 1.9), color=ACCENT, lw=2.2)
    ax.plot(0, 1.2, "o", color=ACCENT, ms=7, zorder=6)
    txt(ax, 0.45, 1.8, r"$\vec v_0$", va="bottom", color=ACCENT)
    ax.add_patch(Arc((0, 1.2), 1.0, 1.0, theta1=0, theta2=35, color=INK, lw=1.2))
    txt(ax, 0.62, 1.36, r"$\alpha$", ha="left")
    ax.set_xlim(-0.8, 3.6)
    ax.set_ylim(-0.4, 2.9)


comp6("graph53_q11", setup_stone_from_origin, lambda t: 4 * t * (1 - t), lambda t: 0.5 - t, (0, 1), (-0.5, 0.5), end="$t_0$")
