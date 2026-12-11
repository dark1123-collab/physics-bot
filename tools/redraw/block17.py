"""Блок 17: картинки реальных вариантов ЕГЭ 2026 (основная, резервная волны, пересдача) — новые задачи.

Расположение, сетки и подписи — как в оригиналах (inbox/«Реальный вариант ЕГЭ 2026 …»), стиль — наш.
Запуск: python tools/redraw/block17.py [имя …]; результат — tools/redraw/preview/ (имена как в images/).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle  # noqa: E402

from kit import arrow, battery, cap, dot, finish, resistor, wire  # noqa: E402
from style import ACCENT, FILL, FONT, GRID, INK, LW, MUTED, Plot, canvas, hatch, save  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "preview")
ONLY = set(sys.argv[1:])


def want(name):
    return not ONLY or name in ONLY


def out(name):
    return os.path.join(OUT, name + ".png")


def rng(a, b, s):
    n = round((b - a) / s)
    return [round(a + i * s, 6) for i in range(n + 1)]


def mini_axes(ax, xl, yl, w=3.0, h=3.0, origin=True):
    """Оси без делений для схематичных графиков."""
    ax.annotate("", xy=(w + 0.5, 0), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=16))
    ax.annotate("", xy=(0, h + 0.5), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=16))
    ax.text(w + 0.5, -0.12, xl, ha="center", va="top")
    ax.text(0.15, h + 0.5, yl, ha="left", va="center")
    if origin:
        ax.text(-0.12, -0.12, "0", ha="right", va="top", fontsize=FONT - 1)


def label_pt(ax, x, y, s, dx=0.12, dy=0.1, ha="left", va="bottom"):
    ax.plot(x, y, "o", color=ACCENT, ms=7, zorder=5)
    ax.text(x + dx, y + dy, s, ha=ha, va=va, weight="bold", color=ACCENT, zorder=6)


def mid(ax, p0, p1, at=0.55, ms=22):
    x, y = p0[0] + (p1[0] - p0[0]) * at, p0[1] + (p1[1] - p0[1]) * at
    dx, dy = (p1[0] - p0[0]) * 0.001, (p1[1] - p0[1]) * 0.001
    ax.annotate("", xy=(x + dx, y + dy), xytext=(x - dx, y - dy), zorder=6,
                arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=0, mutation_scale=ms, shrinkA=0, shrinkB=0))


def scheme(size, xlim, ylim):
    fig, ax = plt.subplots(figsize=size)
    ax.axis("off")
    ax.set_aspect("equal")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    return fig, ax


# ═════════════ Основная волна, Центр, вариант 1 ═════════════

# №1: модуль скорости v(t): (0;0) (4;15) (12;15), пунктир на 4 и 12 с; сетка 2 с × 5 м/с
if want("t1_v_t_150m"):
    p = Plot((0, 14), (0, 20), size=(6.0, 4.2), grid_x=rng(0, 14, 2), grid_y=rng(0, 20, 5), aspect="auto")
    p.axes("t, с", "v, м/с")
    p.xticks([2, 4, 6, 8, 10, 12])
    p.yticks([5, 10, 15])
    p.guide(4, 15, to_y=False)
    p.guide(12, 15, to_y=False)
    p.line([(0, 0), (4, 15), (12, 15)])
    p.finish(out("t1_v_t_150m"))

# №5: vₓ(t) тела 10 кг: (0;0) (10;4) (20;6) (35;6) (40;3) (45;0); сетка 5 с × 1 м/с
if want("t5_v_t_10kg"):
    p = Plot((0, 50), (0, 6), size=(6.4, 4.2), grid_x=rng(0, 50, 5), grid_y=rng(0, 6, 1), aspect="auto")
    p.axes("t, с", "v, м/с")
    p.xticks([10, 20, 30, 40, 50])
    p.yticks([1, 2, 3, 4, 5, 6])
    pts = [(0, 0), (10, 4), (20, 6), (35, 6), (40, 3), (45, 0)]
    p.line(pts)
    for x, y in pts:
        p.point(x, y)
    p.finish(out("t5_v_t_10kg"))

# №6: шарик брошен вверх (ось y, скорость v) и графики А (прямая через ноль вниз) и Б (парабола) до t₀
if want("t6_ball_up_graphs"):
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 4.4), gridspec_kw=dict(width_ratios=[0.8, 2.2]))
    ax = axs[0]
    ax.axis("off")
    ax.set_aspect("equal")
    ax.annotate("", xy=(0, 4.2), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=16))
    ax.text(-0.2, 4.2, "$y$", ha="right", va="center")
    ax.add_patch(Circle((0, 0), 0.16, fc=FILL, ec=INK, lw=1.6, zorder=5))
    ax.annotate("", xy=(0, 2.0), xytext=(0, 0.16), arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=2.4, mutation_scale=18), zorder=6)
    ax.text(0.2, 1.4, r"$\vec v$", ha="left", va="center", color=ACCENT)
    ax.text(-0.3, 0, "0", ha="right", va="center")
    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-0.5, 4.6)
    ax = axs[1]
    ax.axis("off")

    def graph(y0, letter, fn, below=0.0):
        ax.annotate("", xy=(3.6, y0), xytext=(-0.15, y0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=14))
        ax.annotate("", xy=(0, y0 + 1.5), xytext=(0, y0 - below), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=14))
        ax.text(3.6, y0 - 0.12, "$t$", ha="center", va="top")
        ax.text(-0.12, y0 - 0.1, "0", ha="right", va="top", fontsize=FONT - 1)
        ax.text(-0.75, y0 + 1.25, letter, ha="center", va="center")
        xs = [2.5 * i / 100 for i in range(101)]
        ax.plot(xs, [y0 + fn(x) for x in xs], color=ACCENT, lw=LW + 0.6, solid_capstyle="round")

    graph(2.6, "А)", lambda x: 1.0 - 0.8 * x, below=1.1)
    ax.plot([2.5, 2.5], [2.6, 2.6 - 1.0], color=MUTED, lw=1.1, ls=(0, (4, 4)))
    ax.text(2.5, 2.7, "$t_0$", ha="center", va="bottom")
    graph(0, "Б)", lambda x: 1.15 * x * (2.5 - x) / 1.5625)
    ax.text(2.5, -0.12, "$t_0$", ha="center", va="top")
    ax.set_xlim(-1.1, 3.9)
    ax.set_ylim(-0.6, 4.3)
    ax.set_aspect("equal")
    save(fig, out("t6_ball_up_graphs"))

# №10: p–V: 1 → 2 (влево, p = const), 2 → 3 (вниз, V = const)
if want("t10_pV_1_2_3_isobar_isochor"):
    fig, ax = scheme((4.4, 3.6), (-0.6, 4.0), (-0.6, 3.6))
    mini_axes(ax, "$V$", "$p$", w=3.1, h=2.8)
    ax.plot([2.4, 0.8, 0.8], [2.6, 2.6, 0.9], color=ACCENT, lw=LW + 0.6, solid_joinstyle="round", zorder=3)
    mid(ax, (2.4, 2.6), (0.8, 2.6))
    mid(ax, (0.8, 2.6), (0.8, 0.9))
    label_pt(ax, 2.4, 2.6, "1", dx=0.05, dy=0.12, ha="center")
    label_pt(ax, 0.8, 2.6, "2", dx=-0.05, dy=0.12, ha="center")
    label_pt(ax, 0.8, 0.9, "3", dx=0.1, dy=-0.12, va="top")
    save(fig, out("t10_pV_1_2_3_isobar_isochor"))

# №19: вольтметр — клеммы «0» и «6 В», стрелка на 3,0 В по верхней шкале
if want("t19_voltmeter_photo_3_0"):
    from style import dial_meter
    fig, _ = dial_meter(scales=[(-2, 6, 2, 10), (-1, 3, 1, 10)], needle_value=3.0, scale_index=0,
                        letter="V", terminals=["0", "3 В", "6 В"], connected=["0", "6 В"])
    save(fig, out("t19_voltmeter_photo_3_0"))

# №21: p–ρ: 1 → 2 по прямой через начало координат, 2 → 3 влево при p = const
if want("t21_p_rho_123"):
    fig, ax = scheme((4.4, 3.6), (-0.6, 4.0), (-0.6, 3.6))
    mini_axes(ax, "$\\rho$", "$p$", w=3.1, h=2.8)
    ax.plot([0, 0.8], [0, 0.65], color=ACCENT, lw=1.3, ls=(0, (4, 4)))
    ax.plot([0.8, 2.4, 0.8], [0.65, 1.95, 1.95], color=ACCENT, lw=LW + 0.6,
            solid_joinstyle="round", zorder=3)
    mid(ax, (0.8, 0.65), (2.4, 1.95))
    mid(ax, (2.4, 1.95), (0.8, 1.95))
    label_pt(ax, 0.8, 0.65, "1", dx=0.1, dy=-0.12, va="top")
    label_pt(ax, 2.4, 1.95, "2", dx=0.05, dy=0.12, ha="center")
    label_pt(ax, 0.8, 1.95, "3", dx=-0.05, dy=0.12, ha="center")
    save(fig, out("t21_p_rho_123"))
