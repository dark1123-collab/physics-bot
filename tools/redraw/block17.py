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


# ═════════════ Основная волна, Центр, вариант 2 ═════════════

# №1: vₓ(t): (0;−8) (1;0) (2;−12) (3;−12) (4;4) (6;12); сетка 1 с × 4 м/с
if want("t1_vx_t_a_4_6"):
    p = Plot((0, 6), (-12, 12), size=(5.6, 5.0), grid_x=rng(0, 6, 1), grid_y=rng(-12, 12, 4), aspect="auto")
    p.axes("t, с", "vₓ, м/с", origin="0", yneg=-12)
    p.xticks([2, 4, 6])
    p.yticks([-12, -8, -4, 4, 8, 12], ["−12", "−8", "−4", "4", "8", "12"])
    p.line([(0, -8), (1, 0), (2, -12), (3, -12), (4, 4), (6, 12)])
    p.finish(out("t1_vx_t_a_4_6"))

# №6: шарик брошен вверх; графики А (кинетическая энергия: ∪ до нуля в середине) и Б (∩ от нуля до нуля)
if want("t6_ball_up_energy_graphs"):
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 4.4), gridspec_kw=dict(width_ratios=[0.8, 2.2]))
    ax = axs[0]
    ax.axis("off")
    ax.set_aspect("equal")
    ax.annotate("", xy=(0, 4.2), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=16))
    ax.text(-0.2, 4.2, "$y$", ha="right", va="center")
    ax.add_patch(Circle((0, 0), 0.16, fc=FILL, ec=INK, lw=1.6, zorder=5))
    ax.annotate("", xy=(0, 2.0), xytext=(0, 0.16), arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=2.4, mutation_scale=18), zorder=6)
    ax.text(0.2, 1.4, r"$\vec v_0$", ha="left", va="center", color=ACCENT)
    ax.text(-0.3, 0, "0", ha="right", va="center")
    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-0.5, 4.6)
    ax = axs[1]
    ax.axis("off")
    for y0, letter, fn in ((2.4, "А)", lambda x: 1.1 * (x - 1.25) ** 2 / 1.5625), (0, "Б)", lambda x: 1.1 * x * (2.5 - x) / 1.5625)):
        ax.annotate("", xy=(3.6, y0), xytext=(0, y0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=14))
        ax.annotate("", xy=(0, y0 + 1.55), xytext=(0, y0 - 0.2), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=14))
        ax.text(3.6, y0 - 0.12, "$t$", ha="center", va="top")
        ax.text(-0.12, y0 - 0.1, "0", ha="right", va="top", fontsize=FONT - 1)
        ax.text(-0.75, y0 + 1.3, letter, ha="center", va="center")
        xs = [2.5 * i / 100 for i in range(101)]
        ax.plot(xs, [y0 + fn(x) for x in xs], color=ACCENT, lw=LW + 0.6, solid_capstyle="round")
        ax.plot([0, 2.5], [y0 + 1.1] * 2, color=MUTED, lw=1.1, ls=(0, (4, 4)))
        ax.plot([1.25, 1.25], [y0, y0 + 1.1], color=MUTED, lw=1.1, ls=(0, (4, 4)))
        ax.plot([2.5, 2.5], [y0, y0 + 1.1], color=MUTED, lw=1.1, ls=(0, (4, 4)))
        ax.text(2.5, y0 - 0.12, "$t_0$", ha="center", va="top")
    ax.set_xlim(-1.1, 3.9)
    ax.set_ylim(-0.6, 4.2)
    ax.set_aspect("equal")
    save(fig, out("t6_ball_up_energy_graphs"))

# №7: p–V: 1 (3 м³; 3·10⁴ Па) → 2 (3 м³; 5·10⁴ Па)
if want("t7_pV_argon_3_5"):
    p = Plot((0, 4), (0, 6), size=(4.4, 4.8), aspect="auto")
    p.axes("V, м³", "p, 10⁴ Па")
    p.xticks([1, 2, 3], ["", "", "3"])
    p.yticks([1, 2, 3, 4, 5], ["1", "", "3", "", "5"])
    p.guide(3, 3, to_x=True)
    p.guide(3, 5, to_x=False)
    p.line([(3, 3), (3, 5)])
    p.arrow_mid((3, 3), (3, 5))
    p.point(3, 3, "1", dx=0.12, dy=-0.1, va="center")
    p.point(3, 5, "2", dx=0.12, dy=0.0, va="center")
    p.finish(out("t7_pV_argon_3_5"))

# №9: p–V: 1 (2V₀; 2p₀) → 2 (V₀; 2p₀) → 3 (V₀; p₀)
if want("t9_pV_2V0_V0_p0"):
    p = Plot((0, 2.6), (0, 2.6), size=(4.6, 4.4), aspect="auto")
    p.axes("V", "p")
    p.xticks([1, 2], ["V₀", "2V₀"])
    p.yticks([1, 2], ["p₀", "2p₀"])
    p.guide(2, 2)
    p.guide(1, 1)
    p.guide(1, 2, to_y=False)
    p.line([(2, 2), (1, 2), (1, 1)])
    p.arrow_mid((2, 2), (1, 2))
    p.arrow_mid((1, 2), (1, 1))
    p.point(2, 2, "1", dx=0.05, dy=0.08, ha="center")
    p.point(1, 2, "2", dx=0.0, dy=0.08, ha="center")
    p.point(1, 1, "3", dx=-0.06, dy=-0.1, ha="right", va="top")
    p.finish(out("t9_pV_2V0_V0_p0"))

# №10: V–T: 1 → 2 (V = const, вправо), 2 → 3 по прямой через начало координат
if want("t10_VT_isochor_isobar"):
    fig, ax = scheme((4.4, 3.6), (-0.6, 4.0), (-0.6, 3.6))
    mini_axes(ax, "$T$", "$V$", w=3.1, h=2.8)
    ax.plot([0, 1.4], [0, 1.0], color=MUTED, lw=1.2, ls=(0, (4, 4)))
    ax.plot([0.5, 1.4, 2.6], [1.0, 1.0, 1.0 * 2.6 / 1.4], color=ACCENT, lw=LW + 0.6, solid_joinstyle="round", zorder=3)
    mid(ax, (0.5, 1.0), (1.4, 1.0))
    mid(ax, (1.4, 1.0), (2.6, 2.6 / 1.4))
    label_pt(ax, 0.5, 1.0, "1", dx=0.0, dy=0.12, ha="center")
    label_pt(ax, 1.4, 1.0, "2", dx=-0.05, dy=0.12, ha="center")
    label_pt(ax, 2.6, 2.6 / 1.4, "3", dx=0.05, dy=0.12, ha="center")
    save(fig, out("t10_VT_isochor_isobar"))

# №11: I(U) — прямая из нуля в (10 В; 10/3 А), сетка 2 В × 2 А
if want("t11_I_U_3ohm"):
    p = Plot((0, 10), (0, 6), size=(5.6, 4.0), grid_x=rng(0, 10, 2), grid_y=rng(0, 6, 2), aspect="auto")
    p.axes("U, В", "I, А")
    p.xticks([2, 4, 6, 8, 10])
    p.yticks([2, 4, 6])
    p.line([(0, 0), (10, 10 / 3)])
    p.finish(out("t11_I_U_3ohm"))

# №17: уровни E₀…E₄ и «0»; переходы: E₁→E₀ (вниз), E₄→E₀ (вниз), E₀→E₂ (вверх), E₀→E₃ (вверх)
if want("t17_levels_E0_E4"):
    fig, ax = scheme((4.6, 4.6), (-0.9, 3.4), (-0.4, 4.4))
    lv = {0: 0.0, 1: 1.3, 2: 2.3, 3: 2.95, 4: 3.3}
    ax.plot([0, 0], [-0.3, 4.1], color=INK, lw=1.6)
    for k, y in lv.items():
        ax.plot([0, 3.0], [y, y], color=INK, lw=1.6)
        ax.text(-0.12, y, f"$E_{k}$", ha="right", va="center")
    ax.plot([0, 3.0], [3.95, 3.95], color=MUTED, lw=1.2, ls=(0, (5, 4)))
    ax.text(-0.12, 3.95, "0", ha="right", va="center")
    for x, a, b in ((0.6, 1, 0), (1.2, 4, 0), (1.8, 0, 2), (2.4, 0, 3)):
        y0, y1 = lv[a], lv[b]
        ax.plot(x, y0, "o", color=ACCENT, ms=5, zorder=5)
        ax.annotate("", xy=(x, y1), xytext=(x, y0), arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.8, mutation_scale=16, shrinkA=0, shrinkB=0))
    save(fig, out("t17_levels_E0_E4"))

# №19: барометр, стрелка на 755 мм рт. ст.
if want("t19_barometer_755"):
    from style import barometer
    fig, _ = barometer(755, "кПа")
    save(fig, out("t19_barometer_755"))

# №21: p–n: 1 → 2 влево (p = const), 2 → 3 по прямой через начало координат, 3 → 4 вверх (n = const); сетка 7 × 7
if want("t21_p_n_1234"):
    fig, ax = scheme((4.6, 4.4), (-0.8, 8.4), (-0.8, 8.0))
    for v in range(8):
        ax.plot([v, v], [0, 7], color=GRID, lw=1, zorder=0)
        ax.plot([0, 7], [v, v], color=GRID, lw=1, zorder=0)
    ax.annotate("", xy=(8.2, 0), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=16))
    ax.annotate("", xy=(0, 7.8), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=16))
    ax.text(8.2, -0.3, "$n$", ha="center", va="top")
    ax.text(0.25, 7.8, "$p$", ha="left", va="center")
    ax.text(-0.25, -0.25, "0", ha="right", va="top", fontsize=FONT - 1)
    ax.plot([0, 6], [0, 6], color=MUTED, lw=1.2, ls=(0, (4, 4)))
    ax.plot([5.5, 2, 5, 5], [2, 2, 5, 7], color=ACCENT, lw=LW + 0.6, solid_joinstyle="round", zorder=3)
    mid(ax, (5.5, 2), (2, 2))
    mid(ax, (2, 2), (5, 5))
    mid(ax, (5, 5), (5, 7))
    label_pt(ax, 5.5, 2, "1", dx=0.0, dy=-0.3, ha="center", va="top")
    label_pt(ax, 2, 2, "2", dx=-0.25, dy=0.15, ha="right")
    label_pt(ax, 5, 5, "3", dx=0.3, dy=-0.2, va="top")
    label_pt(ax, 5, 7, "4", dx=-0.3, dy=-0.1, ha="right", va="top")
    save(fig, out("t21_p_n_1234"))


# ═════════════ Основная волна, Юг ═════════════

# №5: x(t) тел A (прямая x = −10 + 5t) и B (парабола x = (t − 1)(t − 5)); сетка 1 с × 5 м
if want("t5_x_t_A_B_parabola"):
    p = Plot((0, 10), (-20, 25), size=(5.8, 5.6), grid_x=rng(0, 10, 1), grid_y=rng(-20, 25, 5), aspect="auto")
    p.axes("t, с", "x, м", origin=None, yneg=-20)
    p.xticks([2, 4, 6, 8, 10])
    p.yticks(rng(-20, 25, 5), [str(v).replace("-", "−") for v in range(-20, 30, 5)])
    p.line([(0, -10), (7, 25)])
    p.curve(lambda t: (t - 1) * (t - 5), 0, 8)
    p.text(3.4, 11, "A", color=ACCENT, weight="bold", ha="center", va="center")
    p.text(7.6, 9, "B", color=ACCENT, weight="bold", ha="center", va="center")
    p.finish(out("t5_x_t_A_B_parabola"))

# №6: траектория камня, брошенного под углом α: v₀, высота h, дальность L, g вниз
if want("t6_stone_angle_trajectory"):
    fig, ax = scheme((6.2, 3.6), (-0.8, 7.2), (-1.0, 3.6))
    ax.annotate("", xy=(6.9, 0), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=16))
    ax.annotate("", xy=(0, 3.4), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=16))
    ax.text(6.9, -0.12, "$x$", ha="center", va="top")
    ax.text(-0.15, 3.4, "$y$", ha="right", va="center")
    ax.text(-0.12, -0.12, "0", ha="right", va="top", fontsize=FONT - 1)
    xs = [5.0 * i / 200 for i in range(201)]
    ax.plot(xs, [4 * 2.4 * x * (5 - x) / 25 for x in xs], color=ACCENT, lw=LW + 0.6)
    ax.plot([0, 2.5], [2.4, 2.4], color=MUTED, lw=1.1, ls=(0, (4, 4)))
    ax.plot([2.5, 2.5], [0, 2.4], color=MUTED, lw=1.1, ls=(0, (4, 4)))
    ax.annotate("", xy=(-0.35, 2.4), xytext=(-0.35, 0), arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=1.2, mutation_scale=12))
    ax.text(-0.5, 1.2, "$h$", ha="right", va="center")
    ax.annotate("", xy=(5.0, -0.45), xytext=(0, -0.45), arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=1.2, mutation_scale=12))
    ax.plot([5.0, 5.0], [0, -0.6], color=MUTED, lw=1.1, ls=(0, (4, 4)))
    ax.text(2.5, -0.55, "$L$", ha="center", va="top")
    ax.annotate("", xy=(0.38, 1.4), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=2.0, mutation_scale=16))
    ax.text(0.45, 1.35, r"$\vec v_0$", ha="left", va="center")
    from matplotlib.patches import Arc
    ax.add_patch(Arc((0, 0), 0.9, 0.9, theta1=0, theta2=75, color=INK, lw=1.2))
    ax.text(0.55, 0.3, r"$\alpha$", ha="left", va="center")
    ax.annotate("", xy=(6.2, 1.9), xytext=(6.2, 3.1), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.8, mutation_scale=16))
    ax.text(5.95, 2.6, r"$\vec g$", ha="right", va="center")
    ax.plot(0, 0, "o", color=INK, ms=5, zorder=6)
    save(fig, out("t6_stone_angle_trajectory"))

# №7: V–T: 1 (300 К; 1 л) → 2 (300 К; 4 л) — вертикальный отрезок
if want("t7_VT_isotherm_1_4"):
    p = Plot((0, 500), (0, 5), size=(4.6, 4.2), aspect="auto")
    p.axes("T, К", "V, л")
    p.xticks([300])
    p.yticks([1, 4])
    p.guide(300, 1)
    p.guide(300, 4, to_x=False)
    p.line([(300, 1), (300, 4)])
    p.arrow_mid((300, 1), (300, 4))
    p.point(300, 1, "1", dx=18, dy=0, va="center")
    p.point(300, 4, "2", dx=18, dy=0, va="center")
    p.finish(out("t7_VT_isotherm_1_4"))

# №8: p–V: 1 (по прямой через 0) вверх, 2 — изобара вправо, 3 (по прямой через 0) вниз, 4 — изобара влево
if want("t8_pV_cycle_4_processes"):
    fig, ax = scheme((4.8, 3.8), (-0.6, 5.0), (-0.6, 3.6))
    mini_axes(ax, "$V$", "$p$", w=4.0, h=2.7)
    A, B, C, D = (0.45, 1.05), (0.9, 2.1), (3.6, 2.1), (1.8, 1.05)
    ax.plot([0, A[0]], [0, A[1]], color=ACCENT, lw=1.2, ls=(0, (4, 4)))
    ax.plot([0, D[0]], [0, D[1]], color=ACCENT, lw=1.2, ls=(0, (4, 4)))
    ax.plot(*zip(A, B, C, D, A), color=ACCENT, lw=LW + 0.6, solid_joinstyle="round", zorder=3)
    for p0, p1, n, dx, dy in ((A, B, "1", -0.3, 0.05), (B, C, "2", 0, 0.2), (C, D, "3", 0.2, -0.22), (D, A, "4", -0.15, -0.25)):
        mid(ax, p0, p1)
        mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        ax.text(mx + dx, my + dy, n, ha="center", va="center", color=ACCENT, weight="bold")
    for pt in (A, B, C, D):
        ax.plot(*pt, "o", color=ACCENT, ms=6, zorder=5)
    save(fig, out("t8_pV_cycle_4_processes"))

# №11: q(t) — прямая из начала координат, 1 Кл за 1 с; сетка 1 с × 1 Кл
if want("t11_q_t_1A"):
    p = Plot((0, 4), (0, 4), size=(4.4, 4.0), grid_x=rng(0, 4, 1), grid_y=rng(0, 4, 1), aspect="auto")
    p.axes("t, с", "q, Кл")
    p.xticks([1, 2, 3, 4])
    p.yticks([1, 2, 3])
    p.line([(0, 0), (3.4, 3.4)])
    p.finish(out("t11_q_t_1A"))

# №14: проводник АБ на проволочках, реостат, южный полюс магнита справа от проводника (как в оригинале)
if want("t14_conductor_magnet_S"):
    import devices as dv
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
    ax.add_patch(FancyBboxPatch((909, 70), 46, 25, boxstyle="round,pad=0,rounding_size=2", fc="#cfd4d6", ec=D_,
                                lw=2.2, zorder=4))
    ax.plot([644, 825], [458, 348], color=D_, lw=12 * 72 / 150, solid_capstyle="round", zorder=4)
    ax.plot([644, 825], [458, 348], color="#d0d5d8", lw=7 * 72 / 150, solid_capstyle="round", zorder=5)
    ax.text(617, 475, "А", ha="center", va="center", fontsize=FONT + 8, color=D_)
    ax.text(852, 330, "Б", ha="center", va="center", fontsize=FONT + 8, color=D_)
    NB, SR = "#2f8cff", "#ef5350"
    dx_, dy_ = 75, -45
    for x0_, x1_, fc in ((791, 901, SR), (901, 1012, NB)):
        ax.add_patch(Polygon([(x0_, 417), (x1_, 417), (x1_ + dx_, 417 + dy_), (x0_ + dx_, 417 + dy_)], fc=fc, ec=D_,
                             lw=2.2, joinstyle="round", zorder=5))
        ax.add_patch(Rectangle((x0_, 417), x1_ - x0_, 82, fc=fc, ec=D_, lw=2.2, zorder=5))
    ax.add_patch(Polygon([(1012, 417), (1012 + dx_, 417 + dy_), (1012 + dx_, 499 + dy_), (1012, 499)], fc=NB, ec=D_,
                         lw=2.2, joinstyle="round", zorder=5))
    ax.text(846, 460, "$S$", ha="center", va="center", fontsize=FONT + 9, color="white", zorder=6)
    ax.text(956, 460, "$N$", ha="center", va="center", fontsize=FONT + 9, color="white", zorder=6)
    save(fig, out("t14_conductor_magnet_S"))

# №20: пять проволок — 1) медь тонкая короткая, 2) алюминий толстая короткая, 3) медь толстая длинная,
# 4) медь тонкая длинная, 5) сталь толстая длинная
if want("t20_wires_5"):
    fig, ax = scheme((7.6, 3.0), (-0.2, 10.4), (-0.6, 3.4))

    def wire_(x, y, length, d, fc, num, mat):
        ax.add_patch(FancyBboxPatch((x, y - d / 2), length, d, boxstyle=f"round,pad=0,rounding_size={d / 2}",
                                    fc=fc, ec=INK, lw=1.4, zorder=3))
        from matplotlib.patches import Ellipse
        ax.add_patch(Ellipse((x + d * 0.25, y), d * 0.35, d, fc=fc, ec=INK, lw=1.2, zorder=4))
        ax.text(x - 0.2, y + 0.1, f"{num})", ha="right", va="center")
        ax.text(x, y - d / 2 - 0.12, mat, ha="left", va="top")

    wire_(0.6, 2.8, 1.2, 0.2, "#cfd4d6", 1, "медь")
    wire_(0.6, 1.2, 1.2, 0.55, "#f2f4f3", 2, "алюминий")
    wire_(4.0, 2.65, 2.4, 0.55, "#cfd4d6", 3, "медь")
    wire_(4.0, 1.2, 2.4, 0.2, "#cfd4d6", 4, "медь")
    wire_(7.7, 2.65, 2.4, 0.55, "#6b7880", 5, "сталь")
    save(fig, out("t20_wires_5"))

# №21: p–V на сетке: 1 (1; 8) → 2 (1; 6) изохора, 2 → 3 (6; 1) изотерма pV = 6, 3 → 4 (8; 1) изобара
if want("t21_pV_isochor_isotherm_isobar"):
    p = Plot((0, 8), (0, 8), size=(4.6, 4.4), grid_x=rng(0, 8, 1), grid_y=rng(0, 8, 1), aspect="auto")
    p.axes("V", "p")
    p.line([(1, 8), (1, 6)])
    p.curve(lambda v: 6 / v, 1, 6)
    p.line([(6, 1), (8, 1)])
    p.arrow_mid((1, 8), (1, 6))
    p.arrow_mid((2.45, 6 / 2.45), (2.5, 2.4), frac=0.0)
    p.arrow_mid((6, 1), (8, 1))
    for (x, y, s) in ((1, 8, "1"), (1, 6, "2"), (6, 1, "3"), (8, 1, "4")):
        p.ax.plot(x, y, "o", color=ACCENT, ms=7, zorder=5)
        p.ax.text(x + 0.25, y + 0.25, s, color=ACCENT, weight="bold", ha="left", va="bottom", zorder=6)
    p.finish(out("t21_pV_isochor_isotherm_isobar"))

# №22: U-образная трубка: слева столб жидкости ρ₁ над водой, справа вода ρ₂; размеры H, b, h от дна
if want("t22_U_tube_H_b_h"):
    fig, ax = scheme((4.6, 4.2), (-2.4, 3.6), (-0.5, 4.6))
    from matplotlib.patches import Arc, Wedge
    ri, ro, yb = 0.5, 1.0, 1.0  # радиусы изгиба и высота его центра; дно трубки — y = 0
    H, b, h = 3.0, 1.0, 2.4
    WAT, OIL = "#b9d7f5", "#fbe3a8"
    ax.add_patch(Wedge((0, yb), ro, 180, 360, width=ro - ri, fc=WAT, ec="none"))
    ax.add_patch(Rectangle((-ro, b), ro - ri, H - b, fc=OIL, ec="none"))
    ax.add_patch(Rectangle((ri, yb), ro - ri, h - yb, fc=WAT, ec="none"))
    ax.add_patch(Arc((0, yb), 2 * ro, 2 * ro, theta1=180, theta2=360, color=INK, lw=1.6))
    ax.add_patch(Arc((0, yb), 2 * ri, 2 * ri, theta1=180, theta2=360, color=INK, lw=1.6))
    for x in (-ro, -ri, ri, ro):
        ax.plot([x, x], [yb, 4.4], color=INK, lw=1.6)
    ax.plot([-ro, -ri], [b, b], color=INK, lw=1.4)
    ax.plot([-ro, -ri], [H, H], color=INK, lw=1.4)
    ax.plot([ri, ro], [h, h], color=INK, lw=1.4)
    ax.plot([-2.2, 2.6], [0, 0], color=INK, lw=1.6)
    for i in range(19):
        x = -2.0 + 0.25 * i
        ax.plot([x, x - 0.15], [0, -0.2], color=INK, lw=1.1)
    ax.plot([-2.0, -ro], [H, H], color=INK, lw=1.0)
    ax.plot([-1.5, -ro], [b, b], color=INK, lw=1.0)
    ax.plot([ro, 2.0], [h, h], color=INK, lw=1.0)
    for x0, y1, lab, side in ((-1.85, H, "$H$", "left"), (-1.35, b, "$b$", "left"), (1.8, h, "$h$", "right")):
        ax.annotate("", xy=(x0, y1), xytext=(x0, 0), arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=1.2, mutation_scale=12))
        ax.text(x0 - 0.12 if side == "left" else x0 + 0.12, y1 / 2, lab, ha="right" if side == "left" else "left", va="center")
    ax.text(-ri + 0.08, (H + b) / 2 + 0.6, r"$\rho_1$", ha="left", va="center")
    ax.text(ro + 0.1, h - 0.55, r"$\rho_2$", ha="left", va="center")
    save(fig, out("t22_U_tube_H_b_h"))

# №25: точечный источник S на оси, две половинки собирающей линзы раздвинуты на r; d — до линзы
if want("t25_split_lens_r"):
    fig, ax = scheme((5.6, 4.0), (-0.6, 6.0), (-2.6, 2.6))
    ax.plot([-0.3, 5.6], [0, 0], color=INK, lw=1.4)
    xl, r2, hl = 2.2, 0.5, 1.9
    import numpy as np
    for s in (1, -1):
        ys = np.linspace(0, hl, 60)
        bulge = 0.28 * np.sqrt(1 - (ys / hl) ** 2)
        pts = [(xl - b_, s * (r2 + y)) for y, b_ in zip(ys, bulge)] + \
              [(xl + b_, s * (r2 + y)) for y, b_ in zip(ys[::-1], bulge[::-1])]
        ax.add_patch(Polygon(pts, closed=True, fc="#dbeafe", ec="#3b82f6", lw=1.4))
        ax.plot([xl - 0.28, 3.6], [s * r2, s * r2], color=MUTED, lw=1.0, ls=(0, (4, 4)))
    ax.annotate("", xy=(3.4, r2), xytext=(3.4, -r2), arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=1.2, mutation_scale=12))
    ax.text(3.5, 0.18, "$r$", ha="left", va="bottom")
    ax.plot(0.3, 0, marker=(8, 2, 0), color=INK, ms=11, mew=1.6, zorder=6)
    ax.plot(0.3, 0, "o", color=ACCENT, ms=5, zorder=7)
    ax.text(0.3, 0.2, "$S$", ha="center", va="bottom")
    ax.plot([0.3, 0.3], [0, -2.3], color=MUTED, lw=1.0, ls=(0, (4, 4)))
    ax.annotate("", xy=(xl, -2.3), xytext=(0.3, -2.3), arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=1.2, mutation_scale=12))
    ax.text((0.3 + xl) / 2, -2.2, "$d$", ha="center", va="bottom")
    save(fig, out("t25_split_lens_r"))


# ═════════════ Основная волна, Дальний Восток ═════════════

# №1: vₓ(t): (0;15) (10;5) (20;20) (30;0) (40;25); сетка 5 с × 5 м/с
if want("t1_vx_t_a_at_25"):
    p = Plot((0, 45), (0, 25), size=(5.6, 3.8), grid_x=rng(0, 45, 5), grid_y=rng(0, 25, 5), aspect="auto")
    p.axes("t, с", "vₓ, м/с")
    p.xticks([10, 20, 30, 40])
    p.yticks([10, 20])
    p.line([(0, 15), (10, 5), (20, 20), (30, 0), (40, 25)])
    p.finish(out("t1_vx_t_a_at_25"))

# №5: vₓ(t) тела 20 кг: (0;0) (30;4) (60;4) (90;3) (100;0); сетка 10 с × 1 м/с
if want("t5_vx_t_20kg_100s"):
    p = Plot((0, 100), (0, 4.5), size=(6.4, 3.8), grid_x=rng(0, 100, 10), grid_y=rng(0, 4, 1), aspect="auto")
    p.axes("t, с", "vₓ, м/с")
    p.xticks(rng(10, 100, 10))
    p.yticks([1, 2, 3, 4])
    p.line([(0, 0), (30, 4), (60, 4), (90, 3), (100, 0)])
    p.finish(out("t5_vx_t_20kg_100s"))

# №8: p–V: изобара 1 (10 л) → 2 (50 л) при p = 1,0·10⁵ Па; сетка 10 л × 0,25·10⁵ Па
if want("t8_pV_isobar_10_50"):
    p = Plot((0, 50), (0, 1.3), size=(5.0, 3.8), grid_x=rng(10, 50, 10), grid_y=rng(0, 1.0, 0.25), aspect="auto")
    p.axes("V, л", "p, 10⁵ Па")
    p.xticks([10, 20, 30, 40, 50])
    p.yticks([0.5, 1.0], ["0,5", "1,0"])
    p.line([(10, 1.0), (50, 1.0)])
    p.arrow_mid((10, 1.0), (50, 1.0))
    p.point(10, 1.0)
    p.point(50, 1.0)
    p.text(10, 1.06, "1", color=ACCENT, weight="bold", ha="center", va="bottom")
    p.text(50, 1.06, "2", color=ACCENT, weight="bold", ha="center", va="bottom")
    p.finish(out("t8_pV_isobar_10_50"))

# №21: V–Eк: 1 → 2 вертикально вверх (Eк = const), 2 → 3 по прямой к началу координат
if want("t21_V_Ek_123"):
    fig, ax = scheme((4.4, 3.6), (-0.6, 4.0), (-0.6, 3.6))
    mini_axes(ax, r"$\bar E_\text{к}$", "$V$", w=3.1, h=2.8)
    P1, P2, P3 = (2.2, 0.85), (2.2, 2.4), (0.85, 0.93)
    ax.plot([0, P3[0]], [0, P3[1]], color=ACCENT, lw=1.2, ls=(0, (4, 4)))
    ax.plot(*zip(P1, P2, P3), color=ACCENT, lw=LW + 0.6, solid_joinstyle="round", zorder=3)
    mid(ax, P1, P2)
    mid(ax, P2, P3)
    label_pt(ax, *P1, "1", dx=0.12, dy=-0.05, va="center")
    label_pt(ax, *P2, "2", dx=-0.05, dy=0.12, ha="center")
    label_pt(ax, *P3, "3", dx=-0.12, dy=0.05, ha="right")
    save(fig, out("t21_V_Ek_123"))

# №23: область поля B (на нас), частица со скоростью v влетает в точке A снизу, вылетает в B; AB = d
if want("t23_B_field_A_B_d"):
    fig, ax = scheme((4.2, 3.6), (-0.4, 4.4), (-1.6, 2.6))
    ax.add_patch(Rectangle((0, 0), 4.0, 2.4, fc="none", ec=INK, lw=1.6))
    ax.add_patch(Circle((2.0, 1.6), 0.2, fc="none", ec=ACCENT, lw=1.6))
    ax.plot(2.0, 1.6, "o", color=ACCENT, ms=4)
    ax.text(2.28, 1.6, r"$\vec B$", ha="left", va="center")
    xa, xb = 0.7, 3.3
    for x, s in ((xa, "A"), (xb, "B")):
        ax.plot([x, x], [-0.12, 0.12], color=INK, lw=1.4)
        ax.text(x + (-0.1 if s == "A" else 0.1), 0.16, f"${s}$", ha="right" if s == "A" else "left", va="bottom")
    ax.annotate("", xy=(xb, -0.3), xytext=(xa, -0.3), arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=1.2, mutation_scale=12))
    ax.text((xa + xb) / 2, -0.38, "$d$", ha="center", va="top")
    ax.plot(xa, -1.35, "o", color=ACCENT, ms=7, zorder=5)
    ax.annotate("", xy=(xa, -0.75), xytext=(xa, -1.35), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.8, mutation_scale=14))
    ax.text(xa - 0.12, -1.0, r"$\vec v$", ha="right", va="center")
    save(fig, out("t23_B_field_A_B_d"))


# ═════════════ Основная волна, Сибирь ═════════════

# №1: vₓ(t): (0;30) (20;10) (40;10); сетка 10 с × 10 м/с
if want("t1_vx_t_path_30s"):
    p = Plot((0, 40), (0, 40), size=(4.6, 3.8), grid_x=rng(0, 40, 10), grid_y=rng(0, 40, 10), aspect="auto")
    p.axes("t, с", "vₓ, м/с")
    p.xticks([10, 20, 30, 40])
    p.yticks([10, 20, 30, 40])
    p.line([(0, 30), (20, 10), (40, 10)])
    p.finish(out("t1_vx_t_path_30s"))

# №6: мячик брошен с балкона высотой h под углом α; графики А (горизонтальная прямая) и Б (убывающая прямая через ноль)
if want("t6_balcony_px_py_graphs"):
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 4.0), gridspec_kw=dict(width_ratios=[1.3, 1.7]))
    ax = axs[0]
    ax.axis("off")
    ax.set_aspect("equal")
    ax.annotate("", xy=(3.0, 0), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=16))
    ax.annotate("", xy=(0, 2.6), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=16))
    ax.text(3.0, -0.12, "$x$", ha="center", va="top")
    ax.text(-0.15, 2.6, "$y$", ha="right", va="center")
    ax.text(-0.12, -0.12, "0", ha="right", va="top", fontsize=FONT - 1)
    ax.plot([0, 2.2], [1.2, 1.2], color=MUTED, lw=1.1, ls=(0, (4, 4)))
    ax.text(-0.15, 1.2, "$h$", ha="right", va="center")
    ax.annotate("", xy=(1.0, 1.9), xytext=(0, 1.2), arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=2.2, mutation_scale=16))
    ax.plot(0, 1.2, "o", color=ACCENT, ms=6, zorder=5)
    ax.text(0.4, 1.85, r"$\vec v_0$", ha="center", va="bottom", color=ACCENT)
    from matplotlib.patches import Arc
    ax.add_patch(Arc((0, 1.2), 1.0, 1.0, theta1=0, theta2=35, color=INK, lw=1.2))
    ax.text(0.6, 1.33, r"$\alpha$", ha="left", va="center")
    ax.set_xlim(-0.6, 3.3)
    ax.set_ylim(-0.5, 2.9)
    ax = axs[1]
    ax.axis("off")

    def graph(y0, letter, fn, below=0.0):
        ax.annotate("", xy=(3.2, y0), xytext=(-0.05, y0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=14))
        ax.annotate("", xy=(0, y0 + 1.3), xytext=(0, y0 - below), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=14))
        ax.text(3.2, y0 - 0.12, "$t$", ha="center", va="top")
        ax.text(-0.12, y0 - 0.1, "0", ha="right", va="top", fontsize=FONT - 1)
        ax.text(-0.75, y0 + 1.1, letter, ha="center", va="center")
        xs = [2.6 * i / 100 for i in range(101)]
        ax.plot(xs, [y0 + fn(x) for x in xs], color=ACCENT, lw=LW + 0.6, solid_capstyle="round")

    graph(2.4, "А)", lambda x: 0.8)
    graph(0, "Б)", lambda x: 0.9 - 0.85 * x, below=1.4)
    ax.set_xlim(-1.1, 3.5)
    ax.set_ylim(-1.6, 3.9)
    ax.set_aspect("equal")
    save(fig, out("t6_balcony_px_py_graphs"))

# №14: рельсы, замкнутые на резистор, подвижный проводник с силой F, поле B «от нас» (рис. а) и S(t) (рис. б)
if want("t14_rails_resistor_S_t"):
    fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.8), gridspec_kw=dict(width_ratios=[1.1, 1.0]))
    ax = axs[0]
    ax.axis("off")
    ax.set_aspect("equal")
    for y in (0, 2.0):
        ax.plot([0, 6.0], [y, y], color=INK, lw=2.6)
    ax.plot([1.4, 1.4], [-0.45, 2.45], color=INK, lw=1.8)
    ax.annotate("", xy=(2.8, 0.85), xytext=(1.4, 0.85), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=14))
    ax.text(2.0, 1.0, r"$\vec F$", ha="center", va="bottom")
    ax.add_patch(Circle((3.6, 0.75), 0.33, fc="none", ec=ACCENT, lw=1.6))
    ax.plot([3.37, 3.83], [0.52, 0.98], color=ACCENT, lw=1.6)
    ax.plot([3.37, 3.83], [0.98, 0.52], color=ACCENT, lw=1.6)
    ax.text(4.05, 0.75, r"$\vec B$", ha="left", va="center")
    ax.plot([5.3, 5.3], [0, 0.5], color=INK, lw=1.6)
    ax.plot([5.3, 5.3], [1.5, 2.0], color=INK, lw=1.6)
    ax.add_patch(FancyBboxPatch((5.1, 0.5), 0.4, 1.0, boxstyle="round,pad=0,rounding_size=0.05", fc="#cfd4d6", ec=INK, lw=1.6))
    ax.text(3.0, -1.0, "Рис. а", ha="center", va="center", weight="bold")
    ax.set_xlim(-0.2, 6.2)
    ax.set_ylim(-1.3, 2.7)
    ax = axs[1]
    ax.axis("off")
    sx, sy = 0.075, 3.0  # 1 с → 0,075 ед., 1 м² → 3 ед.
    ax.annotate("", xy=(48 * sx, 0), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=14))
    ax.annotate("", xy=(0, 1.0 * sy), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=14))
    ax.text(48 * sx, 0.12, "$t$, с", ha="center", va="bottom")
    ax.text(0.12, 1.0 * sy, "$S$, м²", ha="left", va="center")
    ax.text(-0.1, -0.1, "0", ha="right", va="top", fontsize=FONT - 1)
    for t in (10, 20, 30, 40):
        ax.plot([t * sx] * 2, [-0.06, 0.06], color=INK, lw=1.3)
        ax.text(t * sx, -0.12, str(t), ha="center", va="top", fontsize=FONT - 1)
    for s in (0.2, 0.4, 0.6, 0.8):
        ax.plot([-0.06, 0.06], [s * sy] * 2, color=INK, lw=1.3)
        ax.text(-0.12, s * sy, f"{s:.1f}".replace(".", ","), ha="right", va="center", fontsize=FONT - 1)
    pts = [(0, 0.8), (10, 0.8), (30, 0.7), (40, 0.2)]
    ax.plot([x * sx for x, _ in pts], [y * sy for _, y in pts], color=ACCENT, lw=LW + 0.6, solid_joinstyle="round")
    for x, y in pts[1:]:
        ax.plot([x * sx] * 2, [0, y * sy], color=MUTED, lw=1.1, ls=(0, (4, 4)))
    ax.plot([0, 40 * sx], [0.2 * sy] * 2, color=MUTED, lw=1.1, ls=(0, (4, 4)))
    ax.text(20 * sx, -0.75, "Рис. б", ha="center", va="center", weight="bold")
    ax.set_aspect("equal")
    ax.set_xlim(-0.6, 50 * sx)
    ax.set_ylim(-1.0, 1.1 * sy)
    save(fig, out("t14_rails_resistor_S_t"))

# №21: V–T на сетке: 1 (5; 7) → 2 (5; 5) изотерма, 2 → 3 (2; 2) по прямой через 0, 3 → 4 (5,5; 2) изохора
if want("t21_VT_1234"):
    p = Plot((0, 7), (0, 7), size=(4.4, 4.2), grid_x=rng(0, 7, 1), grid_y=rng(0, 7, 1), aspect="auto")
    p.axes("T", "V")
    p.line([(0, 0), (6, 6)], dashed=True, lw=1.1, color=MUTED, zorder=1)
    p.line([(5, 7), (5, 5), (2, 2)])
    p.line([(2, 2), (5.5, 2)])
    p.arrow_mid((5, 7), (5, 5))
    p.arrow_mid((5, 5), (2, 2))
    p.arrow_mid((2, 2), (5.5, 2))
    for (x, y, s, dx, dy) in ((5, 7, "1", -0.35, -0.4), (5, 5, "2", 0.25, -0.5), (2, 2, "3", -0.5, 0.15), (5.5, 2, "4", 0.0, -0.75)):
        p.ax.plot(x, y, "o", color=ACCENT, ms=7, zorder=5)
        p.ax.text(x + dx, y + dy, s, color=ACCENT, weight="bold", ha="center", va="bottom", zorder=6)
    p.finish(out("t21_VT_1234"))

# №23: квадрат со стороной a, в вершинах: −Q, −Q (сверху), −Q (слева снизу), +Q (справа снизу)
if want("t23_square_charges"):
    fig, ax = scheme((3.8, 3.6), (-0.9, 3.9), (-0.8, 3.8))
    ax.add_patch(Rectangle((0, 0), 3.0, 3.0, fc="none", ec=INK, lw=1.6))
    for (x, y, s, ha, va) in ((0, 3, "−Q", "right", "bottom"), (3, 3, "−Q", "left", "bottom"),
                              (0, 0, "−Q", "right", "top"), (3, 0, "+Q", "left", "top")):
        ax.plot(x, y, "o", color=ACCENT, ms=9, zorder=5)
        ax.text(x + (-0.12 if ha == "right" else 0.12), y + (0.1 if va == "bottom" else -0.1), f"${s}$", ha=ha, va=va)
    ax.plot(1.5, 1.5, "o", color=INK, ms=4)
    ax.text(1.62, 1.5, "O", ha="left", va="center")
    ax.annotate("", xy=(3.0, -0.45), xytext=(0, -0.45), arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=1.2, mutation_scale=12))
    ax.text(1.5, -0.52, "40 см", ha="center", va="top")
    save(fig, out("t23_square_charges"))


# ═════════════ Пересдача, Дальний Восток ═════════════

# №1: vₓ(t): (0;10) (5;10) (7,5;12) (10;8) (15;8); сетка 2,5 с × 2 м/с
if want("t1_vx_t_a_10_15"):
    p = Plot((0, 15), (0, 12), size=(4.6, 4.0), grid_x=rng(0, 15, 2.5), grid_y=rng(0, 12, 2), aspect="auto")
    p.axes("t, с", "vₓ, м/с")
    p.xticks([5, 10, 15])
    p.yticks([2, 4, 6, 8, 10, 12])
    p.line([(0, 10), (5, 10), (7.5, 12), (10, 8), (15, 8)])
    p.finish(out("t1_vx_t_a_10_15"))

# №6: шайба на гладкой наклонной плоскости (оси x — горизонтально, y — вертикально), графики А (прямая через ноль вниз) и Б (U-образная)
if want("t6_puck_incline_graphs"):
    fig, axs = plt.subplots(1, 2, figsize=(7.8, 4.0), gridspec_kw=dict(width_ratios=[1.3, 1.7]))
    ax = axs[0]
    ax.axis("off")
    ax.set_aspect("equal")
    ax.annotate("", xy=(3.0, 0), xytext=(-0.3, 0), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.4, mutation_scale=14))
    ax.annotate("", xy=(0, 2.2), xytext=(0, -0.3), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.4, mutation_scale=14))
    ax.text(3.0, -0.12, "$x$", ha="center", va="top")
    ax.text(-0.12, 2.2, "$y$", ha="right", va="center")
    ax.text(0.0, -0.15, "0", ha="center", va="top", fontsize=FONT - 1)
    ang = math.radians(25)
    ax.plot([-0.5, 2.6], [-0.5 * math.tan(ang), 2.6 * math.tan(ang)], color=INK, lw=1.6)
    c, s = math.cos(ang), math.sin(ang)
    w, h = 0.7, 0.32
    x0, y0 = -0.35, -0.35 * math.tan(ang)
    pts = [(x0, y0), (x0 + w * c, y0 + w * s), (x0 + w * c - h * s, y0 + w * s + h * c), (x0 - h * s, y0 + h * c)]
    ax.add_patch(Polygon(pts, closed=True, fc=ACCENT, ec=INK, lw=1.4, zorder=4))
    bx, by = x0 + w * c - h * s * 0.5 + 0.05, y0 + w * s + h * c * 0.5 + 0.1
    ax.annotate("", xy=(bx + 1.0 * c, by + 1.0 * s), xytext=(bx, by), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.8, mutation_scale=14))
    ax.text(bx + 0.45 * c - 0.05, by + 0.45 * s + 0.18, r"$\vec v_0$", ha="center", va="bottom")
    ax.set_xlim(-0.8, 3.2)
    ax.set_ylim(-0.6, 2.4)
    ax = axs[1]
    ax.axis("off")

    def graph(y0, letter, fn, below=0.0):
        ax.annotate("", xy=(3.2, y0), xytext=(-0.05, y0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=14))
        ax.annotate("", xy=(0, y0 + 1.3), xytext=(0, y0 - below), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=14))
        ax.text(3.2, y0 + 0.1, "$t$", ha="center", va="bottom")
        ax.text(-0.12, y0, "0", ha="right", va="center", fontsize=FONT - 1)
        ax.text(-0.75, y0 + 1.1, letter, ha="center", va="center")
        xs = [2.4 * i / 100 for i in range(101)]
        ax.plot(xs, [y0 + fn(x) for x in xs], color=ACCENT, lw=LW + 0.6, solid_capstyle="round")
        ax.plot([2.4, 2.4], [y0, y0 + fn(2.4)], color=MUTED, lw=1.1, ls=(0, (4, 4)))
        ax.text(2.4, y0 + 0.1, "$t_0$", ha="center", va="bottom")

    graph(2.6, "А)", lambda x: 0.85 - 0.71 * x, below=1.0)
    graph(0, "Б)", lambda x: 1.0 * ((x - 1.2) / 1.2) ** 2)
    ax.set_xlim(-1.1, 3.5)
    ax.set_ylim(-0.5, 4.1)
    ax.set_aspect("equal")
    save(fig, out("t6_puck_incline_graphs"))

# №8: p–T: изотерма T = 400 К, 1 (1,5·10⁵ Па) → 2 (0,5·10⁵ Па); сетка 200 К × 0,5·10⁵ Па
if want("t8_pT_isotherm_400"):
    p = Plot((0, 800), (0, 2), size=(4.2, 3.8), grid_x=rng(200, 800, 200), grid_y=rng(0.5, 2, 0.5), aspect="auto")
    p.axes("T, К", "p, 10⁵ Па")
    p.xticks([200, 400, 600, 800], ["", "400", "", "800"])
    p.yticks([0.5, 1, 1.5, 2], ["", "1", "", "2"])
    p.line([(400, 1.5), (400, 0.5)])
    p.arrow_mid((400, 1.5), (400, 0.5))
    p.point(400, 1.5)
    p.point(400, 0.5)
    p.text(360, 1.6, "1", color=ACCENT, weight="bold", ha="right", va="bottom")
    p.text(360, 0.4, "2", color=ACCENT, weight="bold", ha="right", va="top")
    p.finish(out("t8_pT_isotherm_400"))

# №11: q(t) — прямая из начала координат, 12 Кл за 4 с; сетка 1 с × 4 Кл
if want("t11_q_t_3A"):
    p = Plot((0, 4), (0, 12), size=(4.2, 3.6), grid_x=rng(0, 4, 1), grid_y=rng(0, 12, 4), aspect="auto")
    p.axes("t, с", "q, Кл")
    p.xticks([1, 2, 3, 4])
    p.yticks([4, 8, 12])
    p.line([(0, 0), (4, 12)])
    p.finish(out("t11_q_t_3A"))

# №21: p–ρ: 1 → 2 вверх (ρ = const), 2 → 3 по прямой к началу координат
if want("t21_p_rho_vertical_then_origin"):
    fig, ax = scheme((4.4, 3.6), (-0.6, 4.0), (-0.6, 3.6))
    mini_axes(ax, r"$\rho$", "$p$", w=3.1, h=2.8)
    P1, P2, P3 = (2.2, 0.85), (2.2, 2.6), (0.6, 0.71)
    ax.plot([0, P3[0]], [0, P3[1]], color=MUTED, lw=1.2, ls=(0, (4, 4)))
    ax.plot(*zip(P1, P2, P3), color=ACCENT, lw=LW + 0.6, solid_joinstyle="round", zorder=3)
    mid(ax, P1, P2)
    mid(ax, P2, P3)
    label_pt(ax, *P1, "1", dx=0.12, dy=-0.05, va="center")
    label_pt(ax, *P2, "2", dx=0.12, dy=0.0, va="center")
    label_pt(ax, *P3, "3", dx=-0.12, dy=0.05, ha="right")
    save(fig, out("t21_p_rho_vertical_then_origin"))

# №24: p–T: 1 → 2 вниз (изотерма), 2 → 3 по прямой через начало координат (изохора)
if want("t24_pT_isotherm_isochor"):
    fig, ax = scheme((4.2, 3.6), (-0.6, 3.8), (-0.6, 3.6))
    mini_axes(ax, "$T$", "$p$", w=2.9, h=2.8)
    P1, P2, P3 = (0.8, 1.9), (0.8, 0.95), (2.4, 2.85)
    ax.plot([0, P2[0]], [0, P2[1]], color=MUTED, lw=1.2, ls=(0, (4, 4)))
    ax.plot(*zip(P1, P2, P3), color=ACCENT, lw=LW + 0.6, solid_joinstyle="round", zorder=3)
    mid(ax, P1, P2)
    mid(ax, P2, P3)
    label_pt(ax, *P1, "1", dx=-0.12, dy=0.05, ha="right")
    label_pt(ax, *P2, "2", dx=-0.12, dy=-0.05, ha="right", va="center")
    label_pt(ax, *P3, "3", dx=0.12, dy=0.0, va="center")
    save(fig, out("t24_pT_isotherm_isochor"))

# №25: палочка AB параллельно главной оси на высоте h, A на расстоянии a от линзы, F между A и линзой
if want("t25_stick_parallel_axis"):
    fig, ax = scheme((5.6, 3.2), (-0.4, 6.2), (-1.6, 1.8))
    ax.plot([-0.2, 6.0], [0, 0], color=INK, lw=1.4)
    xl = 4.8
    ax.annotate("", xy=(xl, 1.6), xytext=(xl, -1.6), arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=1.6, mutation_scale=14))
    xa, xb, hy = 0.8, 1.7, 0.4
    ax.plot([xa, xb], [hy, hy], color=ACCENT, lw=2.4, zorder=4)
    for x, s in ((xa, "A"), (xb, "B")):
        ax.plot(x, hy, "o", color=ACCENT, ms=6, zorder=5)
        ax.text(x, hy + 0.12, f"${s}$", ha="center", va="bottom", color=ACCENT)
    ax.annotate("", xy=(1.25, hy), xytext=(1.25, 0), arrowprops=dict(arrowstyle="<|-|>", color=MUTED, lw=1.1, mutation_scale=10))
    ax.text(1.33, hy / 2, "$h$", ha="left", va="center", color=MUTED)
    xf = 2.8
    ax.plot([xf, xf], [-0.1, 0.1], color=INK, lw=1.4)
    ax.text(xf, -0.15, "$F$", ha="center", va="top")
    ax.plot([xa, xa], [0, -0.75], color=MUTED, lw=1.0, ls=(0, (4, 4)))
    ax.annotate("", xy=(xl, -0.6), xytext=(xa, -0.6), arrowprops=dict(arrowstyle="<|-|>", color=MUTED, lw=1.1, mutation_scale=10))
    ax.text((xa + xl) / 2, -0.68, "$a$", ha="center", va="top", color=MUTED)
    save(fig, out("t25_stick_parallel_axis"))


# ═════════════ Резервная волна №1, Дальний Восток ═════════════
from matplotlib.patches import Arc  # noqa: E402
from kit import circ_on  # noqa: E402
from style import badge  # noqa: E402


def coil_v17(ax, x, y1, y2, n=4, lw=LW):
    """Вертикальная катушка: полуокружности выпуклостью вправо."""
    h = (y2 - y1) / n
    for i in range(n):
        ax.add_patch(Arc((x, y1 + h * (i + 0.5)), h * 1.3, h, theta1=-90, theta2=90, color=INK, lw=lw, zorder=3))


def cap_v17(ax, x, y, w=0.5, gap=0.14):
    """Конденсатор в вертикальном проводе (пластины горизонтальны)."""
    for dy in (-gap / 2, gap / 2):
        ax.plot([x - w / 2, x + w / 2], [y + dy] * 2, color=INK, lw=LW + 0.8, zorder=3)


# №1: vₓ(t): (0;4) (0,5;0) (1;6) (1,5;2) (2,5;2) (3;−6); сетка 0,5 с × 2 м/с
if want("t1_vx_t_a_1_15"):
    p = Plot((0, 3), (-6, 6), size=(4.6, 4.6), grid_x=rng(0, 3, 0.5), grid_y=rng(-6, 6, 2), aspect="auto")
    p.axes("t, с", "vₓ, м/с", origin="0", yneg=-6)
    p.xticks([1, 2, 3])
    p.yticks([-6, -4, -2, 2, 4, 6], ["−6", "−4", "−2", "2", "4", "6"])
    p.line([(0, 4), (0.5, 0), (1, 6), (1.5, 2), (2.5, 2), (3, -6)])
    p.finish(out("t1_vx_t_a_1_15"))

# №9: t(Q) двух тел: 2 — (0;1) (2;4) (4;4) (6,6;5,15); 1 — (0;1) (2;2) (5;2) (6,9;4,4); сетка 6 × 5 клеток
if want("t9_tQ_two_bodies_melting"):
    p = Plot((0, 7), (0, 5.6), size=(4.6, 3.8), grid_x=rng(0, 6, 1), grid_y=rng(0, 5, 1), aspect="auto")
    p.axes("Q", "t")
    p.xticks([])
    p.yticks([])
    p.line([(0, 1), (2, 4), (4, 4), (6.6, 5.15)])
    p.line([(0, 1), (2, 2), (5, 2), (6.9, 4.4)])
    p.text(5.9, 5.15, "2", color=ACCENT, weight="bold", ha="center", va="bottom")
    p.text(6.85, 3.6, "1", color=ACCENT, weight="bold", ha="left", va="center")
    p.finish(out("t9_tQ_two_bodies_melting"))

# №10: p–V: 1 → 2 (вправо, p = const), 2 → 3 (вверх, V = const)
if want("t10_pV_isobar_right_isochor_up"):
    fig, ax = scheme((4.4, 3.6), (-0.6, 4.0), (-0.6, 3.6))
    mini_axes(ax, "$V$", "$p$", w=3.1, h=2.8)
    P1, P2, P3 = (0.7, 1.05), (2.4, 1.05), (2.4, 2.7)
    ax.plot(*zip(P1, P2, P3), color=ACCENT, lw=LW + 0.6, solid_joinstyle="round", zorder=3)
    mid(ax, P1, P2)
    mid(ax, P2, P3)
    label_pt(ax, *P1, "1", dx=-0.05, dy=-0.15, ha="center", va="top")
    label_pt(ax, *P2, "2", dx=0.12, dy=-0.15, va="top")
    label_pt(ax, *P3, "3", dx=0.12, dy=0.0, va="center")
    save(fig, out("t10_pV_isobar_right_isochor_up"))

# №13: два контура (C, L) и (C/2, L/2) с общей верхней шиной; ключ К: 1 — к первому, 2 — ко второму
if want("t13_key_LC_halves"):
    fig, ax = scheme((5.0, 4.2), (-1.0, 5.0), (-0.5, 3.9))
    c = circ_on(ax)

    def block(x0, lab_c, lab_l):
        c.wire((x0, 2.3), (x0 + 1.0, 2.3))
        c.wire((x0, 2.3), (x0, 1.66))
        c.wire((x0, 1.54), (x0, 0.9))
        cap_v17(ax, x0, 1.6)
        c.wire((x0 + 1.0, 2.3), (x0 + 1.0, 1.95))
        coil_v17(ax, x0 + 1.0, 1.25, 1.95)
        c.wire((x0 + 1.0, 1.25), (x0 + 1.0, 0.9))
        c.wire((x0, 0.9), (x0 + 1.0, 0.9))
        c.wire((x0 + 0.5, 0.9), (x0 + 0.5, 0.55))
        c.wire((x0 + 0.5, 2.3), (x0 + 0.5, 2.7))
        ax.text(x0 - 0.35, 1.6, lab_c, ha="right", va="center", fontsize=FONT + 2)
        ax.text(x0 + 1.32, 1.6, lab_l, ha="left", va="center", fontsize=FONT + 2)

    block(0.0, "$C$", "$L$")
    block(2.7, r"$\dfrac{C}{2}$", r"$\dfrac{L}{2}$")
    c.wire((0.5, 2.7), (3.2, 2.7))
    dot(ax, 1.85, 2.7)
    c.wire((1.85, 2.7), (1.85, 3.3), (4.55, 3.3), (4.55, -0.1), (1.85, -0.1), (1.85, 0.15))
    dot(ax, 1.85, 0.15)
    for x_ in (0.5, 3.2):
        dot(ax, x_, 0.55)
    c.wire((1.85, 0.15), (0.55, 0.52))
    ax.text(1.15, 0.5, "К", ha="center", va="bottom", fontsize=FONT)
    badge(ax, 0.1, 0.45, "1", r=0.17)
    badge(ax, 3.6, 0.45, "2", r=0.17)
    save(fig, out("t13_key_LC_halves"))

# №15: источник ℰ, r слева, амперметр сверху, вольтметр параллельно, ключ К: 1 — к R₁, 2 — к R₂
if want("t15_key_R1_R2_AV"):
    fig, ax = scheme((5.0, 2.9), (-1.0, 4.7), (-0.4, 2.5))
    c = circ_on(ax)
    c.wire((0, 0), (0, 0.92))
    c.wire((0, 1.08), (0, 2.0), (0.7, 2.0))
    c.battery(0, 1.0, vertical=True)
    ax.text(-0.45, 1.25, r"$\mathcal{E}, r$", ha="right", va="center", fontsize=FONT + 1)
    c.meter(1.0, 2.0, "A", r=0.3)
    c.wire((1.3, 2.0), (3.95, 2.0))
    dot(ax, 2.0, 2.0)
    dot(ax, 2.0, 0)
    c.wire((2.0, 2.0), (2.0, 1.32))
    c.meter(2.0, 1.0, "V", r=0.3)
    c.wire((2.0, 0.7), (2.0, 0))
    ax.plot([3.95, 3.35], [2.0, 1.55], color=INK, lw=LW)
    ax.text(4.05, 2.0, "К", ha="left", va="center", fontsize=FONT)
    for x_, s in ((3.3, "1"), (3.9, "2")):
        dot(ax, x_, 1.52, r=0.05)
        ax.text(x_ + (-0.12 if s == "1" else 0.12), 1.45, s, ha="right" if s == "1" else "left", va="top", fontsize=FONT)
        c.wire((x_, 1.52), (x_, 1.2))
        c.resistor(x_, 0.85, w=0.7, h=0.28, vertical=True)
        c.wire((x_, 0.5), (x_, 0))
    ax.text(3.08, 0.85, "$R_1$", ha="right", va="center", fontsize=FONT + 1)
    ax.text(4.12, 0.85, "$R_2$", ha="left", va="center", fontsize=FONT + 1)
    c.wire((0, 0), (3.9, 0))
    save(fig, out("t15_key_R1_R2_AV"))

# №21: V–T: 1 (3T₀; V₀) → 2 (T₀; V₀) → 3 (2T₀; 2V₀) по прямой через 0 → 4 (2T₀; 3V₀)
if want("t21_VT_1234_isochor_isobar_isotherm"):
    p = Plot((0, 3.6), (0, 3.4), size=(4.4, 4.2), grid_x=rng(0, 3.5, 0.5), grid_y=rng(0, 3.0, 0.5), aspect="auto")
    p.axes("T", "V")
    p.xticks([1, 2, 3], ["T₀", "2T₀", "3T₀"])
    p.yticks([1, 2, 3], ["V₀", "2V₀", "3V₀"])
    p.line([(0, 0), (3, 3)], dashed=True, lw=1.1, color=MUTED, zorder=1)
    p.line([(3, 1), (1, 1), (2, 2), (2, 3)])
    p.arrow_mid((3, 1), (1, 1))
    p.arrow_mid((1, 1), (2, 2))
    p.arrow_mid((2, 2), (2, 3))
    for (x, y, s, dx, dy) in ((3, 1, "1", -0.2, -0.32), (1, 1, "2", -0.2, 0.08), (2, 2, "3", 0.22, -0.3), (2, 3, "4", 0.22, 0.0)):
        p.ax.plot(x, y, "o", color=ACCENT, ms=7, zorder=5)
        p.ax.text(x + dx, y + dy, s, color=ACCENT, weight="bold", ha="center", va="bottom", zorder=6)
    p.finish(out("t21_VT_1234_isochor_isobar_isotherm"))

# №23: источник ℰ, r внизу слева; резистор R и конденсатор C — параллельные ветви
if want("t23_R_C_parallel_emf"):
    fig, ax = scheme((4.4, 2.9), (-0.5, 3.9), (-0.8, 2.4))
    c = circ_on(ax)
    c.wire((0.72, 0), (0, 0), (0, 2.0), (3.2, 2.0), (3.2, 1.07))
    c.wire((3.2, 0.93), (3.2, 0), (0.88, 0))
    c.battery(0.8, 0)
    ax.text(0.8, -0.42, r"$\mathcal{E}, r$", ha="center", va="top", fontsize=FONT + 1)
    cap_v17(ax, 3.2, 1.0, w=0.5)
    ax.text(2.82, 1.0, "$C$", ha="right", va="center", fontsize=FONT + 2)
    c.wire((1.6, 2.0), (1.6, 1.5))
    c.resistor(1.6, 1.0, w=1.0, h=0.32, vertical=True)
    c.wire((1.6, 0.5), (1.6, 0))
    ax.text(1.32, 1.0, "$R$", ha="right", va="center", fontsize=FONT + 2)
    dot(ax, 1.6, 2.0)
    dot(ax, 1.6, 0)
    save(fig, out("t23_R_C_parallel_emf"))

# №24: два сосуда, соединённые трубкой с перегородкой: 1 — ν, V, T; 2 — 0,5ν, 2V, 4T
if want("t24_two_vessels_partition"):
    fig, ax = scheme((6.0, 2.4), (-0.2, 6.6), (-0.2, 2.4))
    GRV = "#8a979e"
    for (x0_, w_) in ((0, 1.9), (2.8, 3.6)):
        ax.add_patch(FancyBboxPatch((x0_, 0), w_, 2.0, boxstyle="round,pad=0,rounding_size=0.12", fc="white", ec=GRV,
                                    lw=4, zorder=2))
    ax.add_patch(Rectangle((1.85, 0.88), 1.0, 0.3, fc="white", ec="none", zorder=3))
    ax.plot([1.9, 2.8], [0.88, 0.88], color=GRV, lw=4, zorder=4)
    ax.plot([1.9, 2.8], [1.18, 1.18], color=GRV, lw=4, zorder=4)
    ax.add_patch(FancyBboxPatch((2.27, 0.76), 0.16, 0.54, boxstyle="round,pad=0,rounding_size=0.03", fc="#6b7880",
                                ec=INK, lw=1.2, zorder=5))
    ax.text(0.95, 1.75, "Сосуд 1", ha="center", va="center", weight="bold")
    ax.text(0.95, 1.38, r"$\nu,\ V,\ T$", ha="center", va="center")
    ax.text(4.6, 1.75, "Сосуд 2", ha="center", va="center", weight="bold")
    ax.text(4.6, 1.38, r"$0{,}5\nu,\ 2V,\ 4T$", ha="center", va="center")
    import random
    rnd = random.Random(7)
    for _ in range(7):
        ax.add_patch(Circle((rnd.uniform(0.2, 1.7), rnd.uniform(0.2, 0.75)), 0.06, fc="#7fb2ff", ec="#2f6fd0", lw=1, zorder=3))
    for _ in range(12):
        ax.add_patch(Circle((rnd.uniform(3.0, 6.2), rnd.uniform(0.2, 1.05)), 0.06, fc="#86d19a", ec="#1e9e48", lw=1, zorder=3))
    save(fig, out("t24_two_vessels_partition"))

# №25: груз на пружине колеблется перпендикулярно главной оси, за ним F и линза O
if want("t25_spring_load_lens"):
    fig, ax = scheme((5.4, 2.9), (-0.3, 5.6), (-1.6, 1.6))
    ax.plot([-0.1, 5.4], [0, 0], color=INK, lw=1.4)
    hatch(ax, 0.8, 2.1, 1.45, down=False, step=0.18)
    ax.plot([0.8, 2.1], [1.45, 1.45], color=INK, lw=1.4)
    xs_ = 1.45
    n_ = 7
    zz = [(xs_, 1.45), (xs_, 1.35)]
    for i in range(n_):
        zz.append((xs_ + (0.13 if i % 2 == 0 else -0.13), 1.35 - (i + 0.5) * 0.9 / n_))
    zz += [(xs_, 0.45), (xs_, 0.2)]
    ax.plot(*zip(*zz), color=INK, lw=1.4)
    ax.add_patch(FancyBboxPatch((1.2, -0.17), 0.5, 0.34, boxstyle="round,pad=0,rounding_size=0.05", fc=ACCENT, ec=INK,
                                lw=1.4, zorder=4))
    ax.annotate("", xy=(0.95, 0.2), xytext=(0.95, -0.2), arrowprops=dict(arrowstyle="<|-|>", color=ACCENT, lw=1.4,
                                                                         mutation_scale=10))
    xf, xl = 2.6, 4.0
    ax.plot([xf, xf], [-0.08, 0.08], color=INK, lw=1.4)
    ax.text(xf, -0.12, "$F$", ha="center", va="top")
    ax.annotate("", xy=(xl, 1.4), xytext=(xl, -1.4), arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=1.6, mutation_scale=14))
    ax.text(xl + 0.12, -0.12, "$O$", ha="left", va="top")
    save(fig, out("t25_spring_load_lens"))


# ═════════════ Резервная волна №1, Центр, вариант 1 ═════════════

# №1: vₓ(t): (0;2) (1;0) (2;−2) (3;0) (3,5;1); сетка 0,5 с × 0,5 м/с
if want("t1_vx_t_path_15_35"):
    p = Plot((0, 3.5), (-2, 2), size=(4.4, 4.4), grid_x=rng(0, 3.5, 0.5), grid_y=rng(-2, 2, 0.5), aspect="auto")
    p.axes("t, с", "vₓ, м/с", origin="0", yneg=-2)
    p.xticks([1, 2, 3])
    p.yticks([-2, -1, 1, 2], ["−2", "−1", "1", "2"])
    p.line([(0, 2), (1, 0), (2, -2), (3, 0), (3.5, 1)])
    p.finish(out("t1_vx_t_path_15_35"))

# №2: vₓ(t) — прямая из начала координат до (20 с; 40 м/с); сетка 10 с × 10 м/с
if want("t2_vx_t_linear_40_20"):
    p = Plot((0, 20), (0, 40), size=(4.0, 3.6), grid_x=rng(0, 20, 10), grid_y=rng(0, 40, 10), aspect="auto")
    p.axes("t, с", "vₓ, м/с")
    p.xticks([10, 20])
    p.yticks([10, 20, 30, 40])
    p.line([(0, 0), (20, 40)])
    p.finish(out("t2_vx_t_linear_40_20"))

# №6: пружинный маятник (положения 1, 2, 3; 0 оси x — в положении 2) и графики А (x: косинус) и Б (Eп: два горба)
if want("t6_spring_pendulum_graphs_x_Ep"):
    fig = plt.figure(figsize=(8.0, 3.6))
    ax = fig.add_axes([0.0, 0.0, 0.42, 1.0])
    ax.axis("off")
    ax.set_aspect("equal")
    ax.plot([0, 0], [0, 1.1], color=INK, lw=1.6)
    ax.plot([0, 4.6], [0, 0], color=INK, lw=1.6)
    zz = [(0, 0.45), (0.3, 0.45)]
    for i in range(13):
        zz.append((0.3 + (i + 0.5) * 2.2 / 13, 0.45 + (0.17 if i % 2 == 0 else -0.17)))
    zz += [(2.5, 0.45), (2.95, 0.45)]
    ax.plot(*zip(*zz), color=INK, lw=1.4)
    ax.add_patch(FancyBboxPatch((2.95, 0.02), 0.6, 0.85, boxstyle="round,pad=0,rounding_size=0.08", fc=ACCENT, ec=INK,
                                lw=1.4, zorder=4))
    for x_, s in ((2.35, "1"), (3.25, "2"), (4.15, "3")):
        ax.plot([x_, x_], [0, -0.14], color=INK, lw=1.4)
        ax.text(x_, -0.18, s, ha="center", va="top")
    ax.annotate("", xy=(4.95, -0.95), xytext=(0, -0.95), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.4,
                                                                         mutation_scale=14))
    ax.plot([3.25, 3.25], [-0.85, -1.05], color=MUTED, lw=1.4)
    ax.text(3.25, -1.1, "0", ha="center", va="top", color=MUTED)
    ax.text(4.85, -1.05, "$x$", ha="center", va="top", color=MUTED)
    ax.set_xlim(-0.3, 5.2)
    ax.set_ylim(-2.4, 1.6)
    ax = fig.add_axes([0.46, 0.0, 0.54, 1.0])
    ax.axis("off")

    def graph(y0, letter, fn, below):
        ax.annotate("", xy=(3.0, y0), xytext=(0, y0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=14))
        ax.annotate("", xy=(0, y0 + 1.05), xytext=(0, y0 - below), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6,
                                                                                   mutation_scale=14))
        ax.text(3.0, y0 - 0.1, "$t$", ha="center", va="top")
        ax.text(-0.1, y0 - 0.06, "0", ha="right", va="top", fontsize=FONT - 1)
        badge(ax, -0.55, y0 + 0.95, letter, r=0.17)
        xs = [2.4 * i / 200 for i in range(201)]
        ax.plot(xs, [y0 + fn(x) for x in xs], color=ACCENT, lw=LW + 0.4, solid_capstyle="round")
        ax.plot([2.4, 2.4], [y0, y0 + fn(2.4)], color=MUTED, lw=1.1, ls=(0, (4, 4)))
        ax.text(2.4, y0 - 0.1, "$T$", ha="center", va="top")

    graph(2.3, "А", lambda x: 0.7 * math.cos(2 * math.pi * x / 2.4), below=0.85)
    ax.plot([1.2, 1.2], [2.3, 2.3 - 0.7], color=MUTED, lw=1.1, ls=(0, (4, 4)))
    graph(0, "Б", lambda x: 0.8 * math.cos(2 * math.pi * x / 2.4) ** 2, below=0.1)
    ax.set_xlim(-0.9, 3.3)
    ax.set_ylim(-0.5, 3.6)
    ax.set_aspect("equal")
    save(fig, out("t6_spring_pendulum_graphs_x_Ep"))

# №9: аргон: 1 (5 л; 0,5) → 2 (1 л; 0,5), 3 (3 л; 1,0) → 4 (1 л; 1,0); сетка 1 л × 0,25·10⁵ Па
if want("t9_pV_argon_two_isobars"):
    p = Plot((0, 6), (0, 1.25), size=(5.6, 4), grid_x=rng(0, 5, 1), grid_y=rng(0, 1.0, 0.25), aspect="auto")
    p.axes("V, л", "p, 10⁵ Па")
    p.xticks([1, 2, 3, 4, 5])
    p.yticks([0.5, 1.0], ["0,5", "1,0"])
    for a_, b_ in (((5, 0.5), (1, 0.5)), ((3, 1.0), (1, 1.0))):
        p.line([a_, b_])
        p.arrow_mid(a_, b_)
        p.point(*a_)
        p.point(*b_)
    for x, y, s in ((5, 0.5, "1"), (1, 0.5, "2"), (3, 1.0, "3"), (1, 1.0, "4")):
        p.text(x, y + 0.07, s, ha="center", va="bottom", color=ACCENT, weight="bold")
    p.finish(out("t9_pV_argon_two_isobars"))

# №11: I(U) — прямая из 0 до (0,6 кВ; 6 А); сетка 0,1 кВ × 2 А
if want("t11_I_U_kV_100"):
    p = Plot((0, 0.6), (0, 6), size=(4.2, 2.8), grid_x=rng(0, 0.6, 0.1), grid_y=rng(0, 6, 2), aspect="auto")
    p.axes("U, кВ", "I, А")
    p.xticks([0.2, 0.4], ["0,2", "0,4"])
    p.yticks([2, 4, 6])
    p.line([(0, 0), (0.6, 6)])
    p.finish(out("t11_I_U_kV_100"))

# №14: d(t): прямая от d₀ (5 клеток) при t = 0 до 1 клетки при t₄; сетка 4 × 6 клеток
if want("t14_d_t_capacitor"):
    p = Plot((0, 4), (0, 6), size=(3.8, 4.2), grid_x=rng(0, 4, 1), grid_y=rng(0, 6, 1), aspect="auto")
    p.axes("t", "d")
    p.xticks([1, 2, 3, 4], ["t₁", "t₂", "t₃", "t₄"])
    p.yticks([5], ["d₀"])
    p.line([(0, 5), (4, 1)])
    p.point(0, 5)
    p.point(4, 1)
    p.finish(out("t14_d_t_capacitor"))

# №17: уровни E₀…E₄; переходы 1 (E₀→E₁) и 2 (E₀→E₂) вверх, 3 (E₃→E₀) и 4 (E₄→E₀) вниз
if want("t17_levels_numbered_up_up_down_down"):
    fig, ax = canvas((4.6, 4.4))
    lv = [(0, "$E_0$"), (2.2, "$E_1$"), (3.6, "$E_2$"), (4.5, "$E_3$"), (5.05, "$E_4$"), (5.9, "0")]
    wire(ax, (0, -0.35), (0, 6.25), lw=1.6)
    for y, s in lv:
        dashed = s == "0"
        wire(ax, (0, y), (4.2, y), lw=1.3 if dashed else LW, ls=(0, (6, 4)) if dashed else "-")
        ax.text(-0.15, y, s, ha="right", va="center", fontsize=FONT)
    for x, y1, y2, s in ((1.0, 0, 2.2, "1"), (1.8, 0, 3.6, "2"), (2.6, 4.5, 0, "3"), (3.4, 5.05, 0, "4")):
        arrow(ax, (x, y1), (x, y2), color=ACCENT, lw=2.2, ms=20)
        dot(ax, x, y1, r=0.06, color=ACCENT)
        ax.text(x, -0.12, s, ha="center", va="top", fontsize=FONT)
    ax.set_xlim(-1.4, 4.5)
    ax.set_ylim(-0.7, 6.5)
    save(fig, out("t17_levels_numbered_up_up_down_down"))

# №21: p–n: 1 (2; 6) → 2 (2; 2) вниз, 2 → 3 (4; 4) по прямой через 0, 3 → 4 (8; 4) вправо; сетка 9 × 8 клеток
if want("t21_p_n_1234_down_origin_right"):
    p = Plot((0, 9), (0, 8), size=(4.4, 4.0), grid_x=rng(0, 9, 1), grid_y=rng(0, 8, 1), aspect="auto")
    p.axes("n", "p")
    p.line([(0, 0), (2, 2)], dashed=True, lw=1.1, color=MUTED, zorder=1)
    p.line([(2, 6), (2, 2), (4, 4), (8, 4)])
    p.arrow_mid((2, 6), (2, 2))
    p.arrow_mid((2, 2), (4, 4))
    p.arrow_mid((4, 4), (8, 4))
    for (x, y, s, dx, dy) in ((2, 6, "1", -0.45, 0.05), (2, 2, "2", 0.4, -0.9), (4, 4, "3", -0.4, 0.2), (8, 4, "4", 0.1, 0.25)):
        p.ax.plot(x, y, "o", color=ACCENT, ms=7, zorder=5)
        p.ax.text(x + dx, y + dy, s, color=ACCENT, weight="bold", ha="center", va="bottom", zorder=6)
    p.finish(out("t21_p_n_1234_down_origin_right"))

# №25: источник S (высота H над осью, расстояние b до линзы), экран Э в фокальной плоскости с отверстием A ниже оси (h)
if want("t25_lens_screen_hole_A"):
    fig, ax = scheme((6.0, 3.4), (-0.9, 7.4), (-1.7, 1.9))
    ax.plot([-0.6, 7.2], [0, 0], color=INK, lw=1.4)
    xs_, ys_ = 0.0, 1.0
    ax.add_patch(Circle((xs_, ys_), 0.08, fc=ACCENT, ec=INK, lw=1.2, zorder=5))
    ax.text(xs_, ys_ + 0.15, "$S$", ha="center", va="bottom", color=ACCENT)
    ax.annotate("", xy=(xs_, 0.9), xytext=(xs_, 0), arrowprops=dict(arrowstyle="<|-|>", color=MUTED, lw=1.1, mutation_scale=10))
    ax.text(xs_ + 0.1, 0.5, "$H$", ha="left", va="center", color=MUTED)
    xe, xl = 3.4, 4.4
    ax.plot([xe, xe], [1.5, -0.62], color=INK, lw=3.2, solid_capstyle="butt", zorder=4)
    ax.plot([xe, xe], [-0.8, -1.3], color=INK, lw=3.2, solid_capstyle="butt", zorder=4)
    ax.text(xe + 0.15, 1.45, "Э", ha="left", va="center")
    ax.text(xe - 0.15, -0.72, "$A$", ha="right", va="center")
    ax.plot(xe, 0, "o", color=INK, ms=5, zorder=5)
    ax.text(xe - 0.15, 0.12, "$F$", ha="right", va="bottom")
    ax.annotate("", xy=(xe + 0.22, -0.71), xytext=(xe + 0.22, 0), arrowprops=dict(arrowstyle="<|-|>", color=MUTED, lw=1.1,
                                                                                  mutation_scale=10))
    ax.text(xe + 0.3, -0.36, "$h$", ha="left", va="center", color=MUTED)
    ax.annotate("", xy=(xl, 1.5), xytext=(xl, -1.5), arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=1.6, mutation_scale=14))
    ax.text(xl + 0.15, 1.45, "Л", ha="left", va="center")
    ax.annotate("", xy=(xl, -1.55), xytext=(xs_, -1.55), arrowprops=dict(arrowstyle="<|-|>", color=MUTED, lw=1.1,
                                                                         mutation_scale=10))
    ax.plot([xs_, xs_], [-0.05, -1.65], color=MUTED, lw=1.0, ls=(0, (4, 4)))
    ax.text((xs_ + xl) / 2, -1.5, "$b$", ha="center", va="bottom", color=MUTED)
    save(fig, out("t25_lens_screen_hole_A"))


# ═════════════ Резервная волна №1, Центр, вариант 2 ═════════════

# №1: vₓ(t): (0;2) (1;1) (1,5;−2) (3,5;0); сетка 0,5 с × 1 м/с
if want("t1_vx_t_path_15_35_b"):
    p = Plot((0, 4), (-3, 3), size=(4.6, 4.4), grid_x=rng(0, 4, 0.5), grid_y=rng(-3, 3, 1), aspect="auto")
    p.axes("t, с", "vₓ, м/с", origin="0", yneg=-3)
    p.xticks([1, 2, 3])
    p.yticks([-3, -2, -1, 1, 2, 3], ["−3", "−2", "−1", "1", "2", "3"])
    p.line([(0, 2), (1, 1), (1.5, -2), (3.5, 0)])
    p.finish(out("t1_vx_t_path_15_35_b"))

# №2: vₓ(t) — прямая из 0 через (5 с; 2 м/с) до 8 с; сетка 1 с × 0,5 м/с
if want("t2_vx_t_02kg_slope_04"):
    p = Plot((0, 8), (0, 4), size=(5.0, 4.2), grid_x=rng(0, 8, 1), grid_y=rng(0, 4, 0.5), aspect="auto")
    p.axes("t, с", "vₓ, м/с")
    p.xticks([1, 2, 3, 4, 5, 6, 7, 8])
    p.yticks([1, 2, 3, 4])
    p.line([(0, 0), (8, 3.2)])
    p.finish(out("t2_vx_t_02kg_slope_04"))


def pendulum_graphs17(name, fa, fb, below_a, below_b, guide_a=None):
    """Пружинный маятник (положения 1, 2, 3; 0 оси x — в положении 2) и графики А, Б за период T."""
    fig = plt.figure(figsize=(8.0, 3.6))
    ax = fig.add_axes([0.0, 0.0, 0.42, 1.0])
    ax.axis("off")
    ax.set_aspect("equal")
    ax.plot([0, 0], [0, 1.1], color=INK, lw=1.6)
    ax.plot([0, 4.6], [0, 0], color=INK, lw=1.6)
    zz = [(0, 0.45), (0.3, 0.45)]
    for i in range(13):
        zz.append((0.3 + (i + 0.5) * 2.2 / 13, 0.45 + (0.17 if i % 2 == 0 else -0.17)))
    zz += [(2.5, 0.45), (2.95, 0.45)]
    ax.plot(*zip(*zz), color=INK, lw=1.4)
    ax.add_patch(FancyBboxPatch((2.95, 0.02), 0.6, 0.85, boxstyle="round,pad=0,rounding_size=0.08", fc=ACCENT, ec=INK,
                                lw=1.4, zorder=4))
    for x_, s in ((2.35, "1"), (3.25, "2"), (4.15, "3")):
        ax.plot([x_, x_], [0, -0.14], color=INK, lw=1.4)
        ax.text(x_, -0.18, s, ha="center", va="top")
    ax.annotate("", xy=(4.95, -0.95), xytext=(0, -0.95), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.4,
                                                                         mutation_scale=14))
    ax.plot([3.25, 3.25], [-0.85, -1.05], color=MUTED, lw=1.4)
    ax.text(3.25, -1.1, "0", ha="center", va="top", color=MUTED)
    ax.text(4.85, -1.05, "$x$", ha="center", va="top", color=MUTED)
    ax.set_xlim(-0.3, 5.2)
    ax.set_ylim(-2.4, 1.6)
    ax = fig.add_axes([0.46, 0.0, 0.54, 1.0])
    ax.axis("off")
    for y0, letter, fn, below in ((2.3, "А", fa, below_a), (0, "Б", fb, below_b)):
        ax.annotate("", xy=(3.0, y0), xytext=(0, y0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=14))
        ax.annotate("", xy=(0, y0 + 1.05), xytext=(0, y0 - below), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6,
                                                                                   mutation_scale=14))
        ax.text(3.0, y0 - 0.1, "$t$", ha="center", va="top")
        ax.text(-0.1, y0 - 0.06, "0", ha="right", va="top", fontsize=FONT - 1)
        badge(ax, -0.55, y0 + 0.95, letter, r=0.17)
        xs = [2.4 * i / 200 for i in range(201)]
        ax.plot(xs, [y0 + fn(x) for x in xs], color=ACCENT, lw=LW + 0.4, solid_capstyle="round")
        ax.text(2.4, y0 - 0.1, "$T$", ha="center", va="top")
    ax.set_xlim(-0.9, 3.3)
    ax.set_ylim(-0.9, 3.6)
    ax.set_aspect("equal")
    save(fig, out(name))


# №6: тот же маятник; А — Eк (два горба от нуля), Б — vₓ (−sin)
if want("t6_spring_pendulum_graphs_Ek_vx"):
    pendulum_graphs17("t6_spring_pendulum_graphs_Ek_vx",
                      lambda x: 0.8 * math.sin(2 * math.pi * x / 2.4) ** 2,
                      lambda x: -0.55 * math.sin(2 * math.pi * x / 2.4), below_a=0.1, below_b=0.75)

# №13: падающий и отражённый лучи, угол γ между отражённым лучом и зеркалом
if want("t13_mirror_reflected_gamma"):
    fig, ax = scheme((3.6, 3.2), (-1.6, 1.8), (-0.5, 2.6))
    ax.plot([-1.3, 1.3], [0, 0], color=INK, lw=1.6)
    hatch(ax, -1.3, 1.3, 0, down=True, step=0.15)
    a = math.radians(18)
    L = 2.3
    P0 = (-L * math.sin(a), L * math.cos(a))
    P1 = (L * math.sin(a), L * math.cos(a))
    ax.plot([P0[0], 0, P1[0]], [P0[1], 0, P1[1]], color=ACCENT, lw=LW + 0.2, zorder=3)
    mid(ax, P0, (0, 0), at=0.45, ms=16)
    mid(ax, (0, 0), P1, at=0.55, ms=16)
    g = math.degrees(math.atan2(P1[1], P1[0]))
    ax.add_patch(Arc((0, 0), 0.6, 0.6, theta1=0, theta2=g, color=INK, lw=1.3))
    ax.text(0.42, 0.42, r"$\gamma$", ha="left", va="center")
    save(fig, out("t13_mirror_reflected_gamma"))

# №14: рис. 1 — пластины на расстоянии d подключены к источнику (− слева, + справа); рис. 2 — пластины на подставках, точки A, B, C
if want("t14_plates_disconnected_ABC"):
    fig, ax = scheme((7.0, 3.4), (-0.6, 9.2), (-1.0, 3.6))
    for x_ in (0.6, 3.0):
        ax.plot([x_, x_], [1.0, 2.6], color=INK, lw=4, solid_capstyle="round", zorder=3)
    ax.plot([0.6, 0.25, 0.25, 1.4], [1.7, 1.7, -0.1, -0.1], color=INK, lw=1.4)
    ax.plot([3.0, 3.35, 3.35, 2.2], [1.7, 1.7, -0.1, -0.1], color=INK, lw=1.4)
    for x_, s in ((1.5, "−"), (2.1, "+")):
        ax.add_patch(Circle((x_, -0.1), 0.07, fc="white", ec=INK, lw=1.3, zorder=4))
        ax.text(x_, 0.08, s, ha="center", va="bottom")
    for x0_, x1_, y_ in ((0.6, 3.0, 3.25), (5.6, 8.0, 2.95)):
        ax.plot([x0_, x0_], [y_ - 0.35, y_ + 0.15], color=MUTED, lw=1.0)
        ax.plot([x1_, x1_], [y_ - 0.35, y_ + 0.15], color=MUTED, lw=1.0)
        ax.annotate("", xy=(x1_, y_), xytext=(x0_, y_), arrowprops=dict(arrowstyle="<|-|>", color=MUTED, lw=1.1,
                                                                        mutation_scale=10))
        ax.text((x0_ + x1_) / 2, y_ + 0.05, "$d$", ha="center", va="bottom", color=MUTED,
                bbox=dict(fc="white", ec="none", pad=1))
    for x_ in (5.6, 8.0):
        ax.plot([x_, x_], [0.75, 2.45], color=INK, lw=4, solid_capstyle="round", zorder=3)
    ax.plot([5.1, 5.6], [1.6, 1.6], color=INK, lw=1.4)
    ax.plot([8.0, 8.5], [1.6, 1.6], color=INK, lw=1.4)
    for x_, y_, s in ((6.4, 1.2, "A"), (6.4, 2.0, "B"), (7.15, 1.6, "C")):
        ax.add_patch(Circle((x_, y_), 0.07, fc=ACCENT, ec=INK, lw=1.0, zorder=4))
        ax.text(x_, y_ + 0.12, f"${s}$", ha="center", va="bottom")
    ax.text(1.8, -0.5, "Рис. 1", ha="center", va="top")
    ax.text(6.8, -0.5, "Рис. 2", ha="center", va="top")
    save(fig, out("t14_plates_disconnected_ABC"))

# №21: p–ρ: 1 (8; 6) → 2 (4; 6) влево, 2 → 3 (2; 3) по прямой через 0, 3 → 4 (2; 1) вниз; сетка 9 × 8 клеток
if want("t21_p_rho_1234_left_origin_down"):
    p = Plot((0, 9), (0, 8), size=(4.4, 4.0), grid_x=rng(0, 9, 1), grid_y=rng(0, 8, 1), aspect="auto")
    p.axes("ρ", "p")
    p.line([(0, 0), (2, 3)], dashed=True, lw=1.1, color=MUTED, zorder=1)
    p.line([(8, 6), (4, 6), (2, 3), (2, 1)])
    p.arrow_mid((8, 6), (4, 6))
    p.arrow_mid((4, 6), (2, 3))
    p.arrow_mid((2, 3), (2, 1))
    for (x, y, s, dx, dy) in ((8, 6, "1", 0.2, 0.2), (4, 6, "2", 0.0, 0.25), (2, 3, "3", -0.45, 0.1), (2, 1, "4", 0.45, -0.4)):
        p.ax.plot(x, y, "o", color=ACCENT, ms=7, zorder=5)
        p.ax.text(x + dx, y + dy, s, color=ACCENT, weight="bold", ha="center", va="bottom", zorder=6)
    p.finish(out("t21_p_rho_1234_left_origin_down"))


# ═════════════ Резервная волна №2, Центр ═════════════

# №1: vₓ(t): (0;30) (20;−20) (30;−10) (60;−10); сетка 10 с × 10 м/с
if want("t1_vx_t_30_m20_m10"):
    p = Plot((0, 60), (-20, 30), size=(4.8, 4.0), grid_x=rng(0, 60, 10), grid_y=rng(-20, 30, 10), aspect="auto")
    p.axes("t, с", "vₓ, м/с", yneg=-20)
    p.xticks([10, 20, 30, 40, 50, 60])
    p.yticks([-20, -10, 10, 20, 30], ["−20", "−10", "10", "20", "30"])
    p.line([(0, 30), (20, -20), (30, -10), (60, -10)])
    p.finish(out("t1_vx_t_30_m20_m10"))

# №2: Fтр(N) — прямая из 0 в (5 Н; 2,5 Н); сетка 1 Н × 1 Н
if want("t2_Ftr_N_mu05"):
    p = Plot((0, 5), (0, 3), size=(4.8, 3.4), grid_x=rng(0, 5, 1), grid_y=rng(0, 3, 1), aspect="equal")
    p.axes("N, Н", "Fтр, Н")
    p.xticks([1, 2, 3, 4, 5])
    p.yticks([1, 2, 3])
    p.line([(0, 0), (5, 2.5)])
    p.finish(out("t2_Ftr_N_mu05"))


def puck_graphs17(name, fa, fb, below_a, below_b):
    """Шайба на гладкой наклонной плоскости (оси x, y) и графики А, Б до момента t₀."""
    fig, axs = plt.subplots(1, 2, figsize=(7.8, 4.0), gridspec_kw=dict(width_ratios=[1.3, 1.7]))
    ax = axs[0]
    ax.axis("off")
    ax.set_aspect("equal")
    ax.annotate("", xy=(3.0, 0), xytext=(-0.3, 0), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.4, mutation_scale=14))
    ax.annotate("", xy=(0, 2.2), xytext=(0, -0.3), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.4, mutation_scale=14))
    ax.text(3.0, -0.12, "$x$", ha="center", va="top")
    ax.text(-0.12, 2.2, "$y$", ha="right", va="center")
    ax.text(0.0, -0.15, "0", ha="center", va="top", fontsize=FONT - 1)
    ang = math.radians(15)
    ax.plot([-0.5, 2.6], [-0.5 * math.tan(ang), 2.6 * math.tan(ang)], color=INK, lw=1.6)
    c, s = math.cos(ang), math.sin(ang)
    w, h = 0.7, 0.32
    x0, y0 = -0.35, -0.35 * math.tan(ang)
    pts = [(x0, y0), (x0 + w * c, y0 + w * s), (x0 + w * c - h * s, y0 + w * s + h * c), (x0 - h * s, y0 + h * c)]
    ax.add_patch(Polygon(pts, closed=True, fc=ACCENT, ec=INK, lw=1.4, zorder=4))
    bx, by = x0 + w * c - h * s * 0.5 + 0.05, y0 + w * s + h * c * 0.5 + 0.05
    ax.annotate("", xy=(bx + 0.9 * c, by + 0.9 * s), xytext=(bx, by), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.8, mutation_scale=14))
    ax.text(bx + 0.4 * c - 0.05, by + 0.4 * s + 0.15, r"$\vec v_0$", ha="center", va="bottom")
    ax.set_xlim(-0.8, 3.2)
    ax.set_ylim(-0.6, 2.4)
    ax = axs[1]
    ax.axis("off")
    for y0_, letter, fn, below in ((2.6, "А", fa, below_a), (0.0, "Б", fb, below_b)):
        ax.annotate("", xy=(3.2, y0_), xytext=(-0.05, y0_), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=14))
        ax.annotate("", xy=(0, y0_ + 1.0), xytext=(0, y0_ - below), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6,
                                                                                    mutation_scale=14))
        ax.text(3.2, y0_ - 0.1, "$t$", ha="center", va="top")
        ax.text(-0.12, y0_ - 0.05, "0", ha="right", va="top", fontsize=FONT - 1)
        badge(ax, -0.6, y0_ + 0.8, letter, r=0.17)
        xs = [2.4 * i / 100 for i in range(101)]
        ax.plot(xs, [y0_ + fn(x) for x in xs], color=ACCENT, lw=LW + 0.6, solid_capstyle="round")
        ax.plot([2.4, 2.4], [y0_ + 0.12, y0_ + fn(2.4)], color=MUTED, lw=1.1, ls=(0, (4, 4)))
        ax.text(2.4, y0_ + 0.12, "$t_0$", ha="center", va="bottom")
    ax.set_xlim(-1.1, 3.5)
    ax.set_ylim(-1.3, 3.8)
    ax.set_aspect("equal")
    save(fig, out(name))


# №6: шайба на наклонной плоскости; А — постоянная отрицательная величина, Б — прямая сверху вниз через ноль
if want("t6_puck_incline_ay_py"):
    puck_graphs17("t6_puck_incline_ay_py", lambda x: -0.65, lambda x: 0.65 - 1.3 * x / 2.4,
                  below_a=1.0, below_b=0.9)

# №7: V–T: изотерма T = 350 К, 1 (6 м³) → 2 (2 м³), пунктиры к осям
if want("t7_VT_isotherm_350_6_2"):
    p = Plot((0, 500), (0, 7), size=(3.8, 3.6), aspect="auto")
    p.axes("T, К", "V, м³")
    p.xticks([350])
    p.yticks([2, 4, 6])
    p.guide(350, 6)
    p.guide(350, 2)
    p.line([(350, 6), (350, 2)])
    p.arrow_mid((350, 6), (350, 2))
    for (y, s) in ((6, "1"), (2, "2")):
        p.ax.plot(350, y, "o", color=ACCENT, ms=7, zorder=5)
        p.ax.text(370, y, s, color=ACCENT, weight="bold", ha="left", va="center", zorder=6)
    p.finish(out("t7_VT_isotherm_350_6_2"))

# №15: пучок выходит из стекла (сверху) в воздух (снизу); углы α (в стекле) и γ (в воздухе) от пунктирной нормали
if want("t15_glass_to_air_alpha_gamma"):
    fig, ax = scheme((4.0, 2.9), (-2.0, 2.2), (-1.6, 1.3))
    ax.add_patch(Rectangle((-2.0, 0), 4.0, 1.2, fc=FILL, ec="none", zorder=0))
    ax.plot([-2.0, 2.0], [0, 0], color=INK, lw=1.4)
    ax.plot([0, 0], [1.2, -1.5], color=MUTED, lw=1.0, ls=(0, (4, 4)))
    a, g = math.radians(30), math.radians(60)
    P0 = (-1.4 * math.sin(a), 1.4 * math.cos(a))
    P1 = (2.3 * math.sin(g), -2.3 * math.cos(g))
    ax.plot([P0[0], 0, P1[0]], [P0[1], 0, P1[1]], color=ACCENT, lw=LW + 0.2, zorder=3)
    mid(ax, P0, (0, 0), at=0.3, ms=16)
    mid(ax, (0, 0), P1, at=0.95, ms=16)
    ax.add_patch(Arc((0, 0), 1.3, 1.3, theta1=90, theta2=90 + 30, color=INK, lw=1.2))
    ax.text(-0.25, 0.8, r"$\alpha$", ha="center", va="bottom")
    ax.add_patch(Arc((0, 0), 1.1, 1.1, theta1=-90, theta2=-30, color=INK, lw=1.2))
    ax.add_patch(Arc((0, 0), 1.2, 1.2, theta1=-90, theta2=-30, color=INK, lw=1.2))
    ax.text(0.45, -0.75, r"$\gamma$", ha="left", va="top")
    ax.text(1.85, 1.05, "стекло", ha="right", va="top", color=MUTED, fontsize=FONT - 2)
    ax.text(-1.85, -0.15, "воздух", ha="left", va="top", color=MUTED, fontsize=FONT - 2)
    save(fig, out("t15_glass_to_air_alpha_gamma"))

# №19: шприц, шланг и манометр со вставкой-увеличением, показание 94 мм рт. ст. (как t19_manometer_given)
if want("t19_manometer_94"):
    import devices as dv  # noqa: E402
    fig, ax = dv.canvas_px(1687, 959)
    hx = [552 + (1130 - 552) * t / 60 for t in range(61)]
    hy = [150 - 128 * math.sin(math.pi * t / 60) ** 0.45 for t in range(61)]
    ax.plot(hx, hy, color=dv.DARK, lw=17, solid_capstyle="butt", zorder=1)
    ax.plot(hx, hy, color="#64748b", lw=13, solid_capstyle="butt", zorder=1.1)
    for x_ in (552, 1130):
        ax.add_patch(Rectangle((x_ - 18, 146), 36, 11, fc="#64748b", ec=dv.DARK, lw=1.4, zorder=2))
    ax.add_patch(Rectangle((467, 447), 171, 261, fc="#bfdbfe", ec="none", zorder=1))
    ax.add_patch(Rectangle((467, 400), 171, 47, fc="#64748b", ec=dv.DARK, lw=1.4, zorder=2))
    ax.add_patch(Rectangle((467, 157), 171, 551, fc="none", ec=dv.DARK, lw=2, zorder=3))
    for i in range(26):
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
    dv.gauge(ax, 1129, 399, 134, 94, FONT - 8)
    ia = dv.inset_px(fig, ax, 793, 628, 1118, 950)
    ia.add_patch(Rectangle((793, 628), 325, 322, fc="#16a34a", ec="none"))
    dv.gauge(ia, 1095, 925, 134 * 2.28, 94, FONT + 4, lw_k=2.2, lab_r=0.645, lab_dy=12)
    ax.add_patch(FancyBboxPatch((793, 628), 325, 322, boxstyle="round,pad=0,rounding_size=8", fc="none", ec=dv.DARK,
                                lw=2, zorder=8))
    save(fig, out("t19_manometer_94"))

# №21: p–V на сетке: 1 (1; 2) → 2 (1; 6) изохора вверх, 2 → 3 (6; 1) изотерма pV = 6, 3 → 4 (2; 1) изобара влево
if want("t21_pV_isochor_up_isotherm_isobar_left"):
    p = Plot((0, 8), (0, 8), size=(4.6, 4.4), grid_x=rng(0, 8, 1), grid_y=rng(0, 8, 1), aspect="auto")
    p.axes("V", "p")
    p.line([(1, 2), (1, 6)])
    p.curve(lambda v: 6 / v, 1, 6)
    p.line([(6, 1), (2, 1)])
    p.arrow_mid((1, 2), (1, 6))
    p.arrow_mid((2.45, 6 / 2.45), (2.5, 2.4), frac=0.0)
    p.arrow_mid((6, 1), (2, 1))
    for (x, y, s, dx, dy) in ((1, 2, "1", -0.3, -0.7), (1, 6, "2", 0.25, 0.2), (6, 1, "3", 0.25, 0.2), (2, 1, "4", -0.1, -0.75)):
        p.ax.plot(x, y, "o", color=ACCENT, ms=7, zorder=5)
        p.ax.text(x + dx, y + dy, s, color=ACCENT, weight="bold", ha="center", va="bottom", zorder=6)
    p.finish(out("t21_pV_isochor_up_isotherm_isobar_left"))

# №24: p–V: цикл из двух изохор (V₃, V₁) и двух адиабат: 1 → 2 вниз, 2 → 3 по нижней адиабате, 3 → 4 вверх, 4 → 1
if want("t24_pV_two_isochors_two_adiabats"):
    gam = 5 / 3
    V3, V1 = 1.0, 2.5
    p4, p3 = 6.0, 3.6
    up = lambda v: p4 * (V3 / v) ** gam    # noqa: E731
    lo = lambda v: p3 * (V3 / v) ** gam    # noqa: E731
    p1, p2 = up(V1), lo(V1)
    p = Plot((0, 3.2), (0, 7), size=(3.8, 4.4), aspect="auto")
    p.axes("V", "p")
    p.xticks([V3, V1], ["V₃", "V₁"])
    p.yticks([p1, p3, p4], ["p₁", "p₃", "p₄"])
    p.guide(V3, p4)
    p.guide(V1, p1)
    p.ax.plot([V3, V3], [0, p3], color=MUTED, lw=1.1, ls=(0, (4, 4)), zorder=1)
    p.curve(up, V3, V1)
    p.curve(lo, V3, V1)
    p.line([(V3, p3), (V3, p4)])
    p.line([(V1, p1), (V1, p2)])
    p.arrow_mid((V3, p3), (V3, p4), frac=0.45)
    p.arrow_mid((1.6, up(1.6)), (1.62, up(1.62)), frac=0.0)
    p.arrow_mid((1.8, lo(1.8)), (1.78, lo(1.78)), frac=0.0)
    for (x, y, s, dx, dy) in ((V1, p1, "1", 0.2, 0.05), (V1, p2, "2", 0.2, -0.6), (V3, p3, "3", -0.2, -0.75),
                              (V3, p4, "4", 0.0, 0.2)):
        p.ax.plot(x, y, "o", color=ACCENT, ms=7, zorder=5)
        p.ax.text(x + dx, y + dy, s, color=ACCENT, weight="bold", ha="center", va="bottom", zorder=6)
    p.finish(out("t24_pV_two_isochors_two_adiabats"))

# №25: квадрат со стороной a, симметричный относительно главной оптической оси, перед собирающей линзой; d₁ — от дальней стороны
if want("t25_square_lens_d1"):
    fig, ax = scheme((4.4, 3.0), (-0.9, 3.9), (-1.75, 1.55))
    ax.add_patch(Rectangle((0, -0.5), 1.0, 1.0, fc=FILL, ec=INK, lw=1.4, zorder=2))
    ax.plot([-0.2, 3.7], [0, 0], color=INK, lw=1.2, zorder=1)
    xl = 2.0
    ax.annotate("", xy=(xl, 1.4), xytext=(xl, -1.4), arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=1.6, mutation_scale=14))
    ax.plot([0, 0], [0.5, 1.15], color=MUTED, lw=1.0)
    ax.plot([1.0, 1.0], [0.5, 1.15], color=MUTED, lw=1.0)
    ax.annotate("", xy=(1.0, 1.0), xytext=(0, 1.0), arrowprops=dict(arrowstyle="<|-|>", color=MUTED, lw=1.1, mutation_scale=10))
    ax.text(0.5, 1.05, "$a$", ha="center", va="bottom")
    ax.plot([-0.65, 0], [0.5, 0.5], color=MUTED, lw=1.0)
    ax.plot([-0.65, 0], [-0.5, -0.5], color=MUTED, lw=1.0)
    ax.annotate("", xy=(-0.5, 0.5), xytext=(-0.5, -0.5), arrowprops=dict(arrowstyle="<|-|>", color=MUTED, lw=1.1, mutation_scale=10))
    ax.text(-0.58, 0, "$a$", ha="right", va="center")
    ax.plot([0, 0], [-0.5, -1.35], color=MUTED, lw=1.0)
    ax.annotate("", xy=(xl, -1.2), xytext=(0, -1.2), arrowprops=dict(arrowstyle="<|-|>", color=MUTED, lw=1.1, mutation_scale=10))
    ax.text(1.0, -1.27, "$d_1$", ha="center", va="top")
    save(fig, out("t25_square_lens_d1"))


# ═════════════ Резервная волна №3, Центр ═════════════

# №1: vₓ(t) — прямая из (0; 17,5) в (9; −5); сетка 1 с × 5 м/с
if want("t1_vx_t_path_3_9"):
    p = Plot((0, 9), (-5, 20), size=(5.0, 3.6), grid_x=rng(0, 9, 1), grid_y=rng(-5, 20, 5), aspect="auto")
    p.axes("t, с", "vₓ, м/с", yneg=-5)
    p.xticks([1, 2, 3, 4, 5, 6, 7, 8, 9])
    p.yticks([-5, 5, 10, 15, 20], ["−5", "5", "10", "15", "20"])
    p.line([(0, 17.5), (9, -5)])
    p.finish(out("t1_vx_t_path_3_9"))

# №2: vₓ(t) — прямая из 0 в (8 с; 40 м/с); сетка 1 с × 5 м/с
if want("t2_vx_t_0_40_8s"):
    p = Plot((0, 8), (0, 40), size=(4.6, 4.2), grid_x=rng(0, 8, 1), grid_y=rng(0, 40, 5), aspect="auto")
    p.axes("t, с", "vₓ, м/с")
    p.xticks([1, 2, 3, 4, 5, 6, 7, 8])
    p.yticks([10, 20, 30, 40])
    p.line([(0, 0), (8, 40)])
    p.finish(out("t2_vx_t_0_40_8s"))

# №5: vₓ(t): (0;4) (5;8) (10;4) (15;4) (20;8) (25;0); сетка 2,5 с × 2 м/с
if want("t5_vx_t_4_8_4_4_8_0"):
    p = Plot((0, 25), (0, 10), size=(5.2, 3.4), grid_x=rng(0, 25, 2.5), grid_y=rng(0, 10, 2), aspect="auto")
    p.axes("t, с", "vₓ, м/с")
    p.xticks([5, 10, 15, 20, 25])
    p.yticks([2, 4, 6, 8, 10])
    p.line([(0, 4), (5, 8), (10, 4), (15, 4), (20, 8), (25, 0)])
    p.finish(out("t5_vx_t_4_8_4_4_8_0"))

# №7: V–T: изотерма T = 300 К, 1 (0,5 м³) → 2 (2 м³); сетка 100 К × 0,5 м³
if want("t7_VT_isotherm_300_05_2"):
    p = Plot((0, 600), (0, 2.5), size=(3.8, 3.4), grid_x=rng(0, 600, 100), grid_y=rng(0, 2.5, 0.5), aspect="auto")
    p.axes("T, К", "V, м³")
    p.xticks([300])
    p.yticks([1, 2])
    p.line([(300, 0.5), (300, 2)])
    p.arrow_mid((300, 0.5), (300, 2))
    for (y, s, dx, va) in ((0.5, "1", 25, "top"), (2, "2", -25, "bottom")):
        p.ax.plot(300, y, "o", color=ACCENT, ms=7, zorder=5)
        p.ax.text(300 + dx, y + (0.05 if va == "bottom" else -0.05), s, color=ACCENT, weight="bold",
                  ha="left" if dx > 0 else "right", va=va, zorder=6)
    p.finish(out("t7_VT_isotherm_300_05_2"))

# №11: i(t) — прямая из (0; 8 А) в (24 с; 0); сетка 4 с × 2 А
if want("t11_i_t_8_24"):
    p = Plot((0, 24), (0, 8), size=(5.0, 3.0), grid_x=rng(0, 24, 4), grid_y=rng(0, 8, 2), aspect="auto")
    p.axes("t, с", "i, А")
    p.xticks([4, 8, 12, 16, 20, 24])
    p.yticks([2, 4, 6, 8])
    p.line([(0, 8), (24, 0)])
    p.finish(out("t11_i_t_8_24"))

# №13: контур: катушка L снизу, ключ К слева; положение 1 — конденсатор C, положение 2 — конденсатор Cₓ
if want("t13_key_C_Cx"):
    fig, ax = scheme((4.2, 2.6), (-0.4, 2.3), (-0.35, 1.75))
    c = circ_on(ax)

    def cap_h(x, y, h=0.3, gap=0.1):
        for dx in (-gap / 2, gap / 2):
            ax.plot([x + dx] * 2, [y - h / 2, y + h / 2], color=INK, lw=LW + 0.8, zorder=3)

    c.wire((0.35, 1.0), (0, 1.0), (0, 0), (0.35, 0))
    xs = [0.35 + 0.65 * i / 4 for i in range(5)]
    for i in range(4):
        ax.add_patch(Arc(((xs[i] + xs[i + 1]) / 2, 0), xs[i + 1] - xs[i], 0.2, theta1=0, theta2=180, color=INK,
                         lw=LW, zorder=3))
    c.wire((1.0, 0), (1.9, 0), (1.9, 1.0), (1.5, 1.0))
    ax.text(0.675, 0.13, "$L$", ha="center", va="bottom")
    for y_, lab, num in ((0.65, "$C$", "1"), (1.35, "$C_x$", "2")):
        c.wire((0.7, y_), (1.0, y_))
        c.wire((1.1, y_), (1.5, y_))
        cap_h(1.05, y_)
        ax.text(1.13, y_ + 0.12, lab, ha="left", va="bottom")
        dot(ax, 0.7, y_)
        ax.text(0.72, y_ + 0.07, num, ha="center", va="bottom", weight="bold")
    c.wire((1.5, 1.35), (1.5, 0.65))
    dot(ax, 0.35, 1.0)
    ax.plot([0.35, 0.7], [1.0, 0.65], color=INK, lw=LW, zorder=3)
    ax.text(0.3, 1.07, "К", ha="center", va="bottom")
    save(fig, out("t13_key_C_Cx"))

# №19: вольтметр — клеммы «0» и «6 В», стрелка на 2,0 В по верхней шкале
if want("t19_voltmeter_photo_2_0"):
    from style import dial_meter
    fig, _ = dial_meter(scales=[(-2, 6, 2, 10), (-1, 3, 1, 10)], needle_value=2.0, scale_index=0,
                        letter="V", terminals=["0", "3 В", "6 В"], connected=["0", "6 В"])
    save(fig, out("t19_voltmeter_photo_2_0"))

# №21: V–T без сетки: 1 → 2 по прямой через начало координат (вниз-влево), 2 → 3 вниз (T = const), 3 → 4 вправо (V = const)
if want("t21_VT_1234_origin_isotherm_isochor"):
    fig, ax = scheme((3.6, 3.4), (-0.4, 3.9), (-0.45, 3.9))
    mini_axes(ax, "$T$", "$V$", w=3.2, h=3.1)
    ax.plot([0, 1.3], [0, 1.4], color=MUTED, lw=1.1, ls=(0, (4, 4)), zorder=1)
    pts = [(2.7, 2.9), (1.3, 1.4), (1.3, 0.55), (2.6, 0.55)]
    ax.plot(*zip(*pts), color=ACCENT, lw=LW + 0.6, solid_joinstyle="round", zorder=3)
    for i in range(3):
        mid(ax, pts[i], pts[i + 1], at=0.5)
    label_pt(ax, *pts[0], "1", dx=0.12, dy=0.0, va="center")
    label_pt(ax, *pts[1], "2", dx=-0.1, dy=0.08, ha="right")
    label_pt(ax, *pts[2], "3", dx=-0.1, dy=-0.1, ha="right", va="top")
    label_pt(ax, *pts[3], "4", dx=0.1, dy=-0.1, va="top")
    save(fig, out("t21_VT_1234_origin_isotherm_isochor"))

# №25: прямоугольник (b — вдоль оси, a — поперёк), симметричный относительно главной оптической оси; d₁ — от дальней стороны
if want("t25_rect_lens_a_b_d1"):
    fig, ax = scheme((4.4, 3.0), (-0.9, 3.9), (-1.75, 1.55))
    ax.add_patch(Rectangle((0, -0.5), 0.5, 1.0, fc=FILL, ec=INK, lw=1.4, zorder=2))
    ax.plot([-0.4, 3.7], [0, 0], color=INK, lw=1.2, zorder=1)
    xl = 2.0
    ax.annotate("", xy=(xl, 1.4), xytext=(xl, -1.4), arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=1.6, mutation_scale=14))
    ax.plot([0, 0], [0.5, 1.15], color=MUTED, lw=1.0)
    ax.plot([0.5, 0.5], [0.5, 1.15], color=MUTED, lw=1.0)
    ax.annotate("", xy=(0.5, 1.0), xytext=(0, 1.0), arrowprops=dict(arrowstyle="<|-|>", color=MUTED, lw=1.1, mutation_scale=10))
    ax.text(0.25, 1.05, "$b$", ha="center", va="bottom")
    ax.plot([-0.65, 0], [0.5, 0.5], color=MUTED, lw=1.0)
    ax.plot([-0.65, 0], [-0.5, -0.5], color=MUTED, lw=1.0)
    ax.annotate("", xy=(-0.5, 0.5), xytext=(-0.5, -0.5), arrowprops=dict(arrowstyle="<|-|>", color=MUTED, lw=1.1, mutation_scale=10))
    ax.text(-0.58, 0, "$a$", ha="right", va="center")
    ax.plot([0, 0], [-0.5, -1.35], color=MUTED, lw=1.0)
    ax.annotate("", xy=(xl, -1.2), xytext=(0, -1.2), arrowprops=dict(arrowstyle="<|-|>", color=MUTED, lw=1.1, mutation_scale=10))
    ax.text(1.0, -1.27, "$d_1$", ha="center", va="top")
    save(fig, out("t25_rect_lens_a_b_d1"))

# №26: пружина k между двумя пластинами m на площадке; груз M кладут на верхнюю пластину (изогнутая стрелка)
if want("t26_spring_two_plates_M"):
    fig, ax = scheme((3.6, 3.4), (-1.9, 2.0), (-0.45, 3.3))
    ax.plot([-1.3, 1.3], [0, 0], color=INK, lw=1.6)
    hatch(ax, -1.3, 1.3, 0, down=True, step=0.15)
    for y_ in (0.0, 1.7):
        ax.add_patch(FancyBboxPatch((-0.6, y_), 1.2, 0.14, boxstyle="round,pad=0,rounding_size=0.03", fc=MUTED, ec=INK,
                                    lw=1.3, zorder=4))
        ax.text(0.75, y_ + (0.25 if y_ == 0 else 0.07), "$m$", ha="left", va="center")
    zz = [(0, 0.14), (0, 0.3)]
    for i in range(9):
        zz.append((0.13 if i % 2 == 0 else -0.13, 0.3 + (i + 0.5) * 1.1 / 9))
    zz += [(0, 1.4), (0, 1.7)]
    ax.plot(*zip(*zz), color=INK, lw=1.4, zorder=3)
    ax.text(0.28, 0.92, "$k$", ha="left", va="center")
    ax.add_patch(FancyBboxPatch((-1.25, 2.45), 0.7, 0.45, boxstyle="round,pad=0,rounding_size=0.05", fc=ACCENT, ec=INK,
                                lw=1.4, zorder=4))
    ax.text(-0.9, 2.675, "$M$", ha="center", va="center", color="white", zorder=5)
    ax.annotate("", xy=(0.0, 1.9), xytext=(-0.53, 2.7),
                arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.6, mutation_scale=14, connectionstyle="arc3,rad=-0.5"))
    save(fig, out("t26_spring_two_plates_M"))
