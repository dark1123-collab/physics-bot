"""Блок 18: картинки вариантов ЕГЭ 2024–2025 (основная волна) и демоверсий — новые задачи.

Расположение, сетки и подписи — как в оригиналах (inbox/«Вариант ЕГЭ 2024 …»), стиль — наш.
Запуск: python tools/redraw/block18.py [имя …]; результат — tools/redraw/preview/ (имена как в images/).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_argv, sys.argv = sys.argv, [sys.argv[0], "__none__"]
import block17 as b17  # noqa: E402  (только помощники: при импорте ничего не рисует)
sys.argv = _argv
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Arc, Circle, Polygon, Rectangle  # noqa: E402

from kit import dot  # noqa: E402
from style import ACCENT, FILL, FONT, INK, LW, MUTED, Plot, Circuit, dynamometer, hatch, hatch_v, save  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "preview")
ONLY = set(sys.argv[1:])
scheme, mini_axes, label_pt, mid, rng = b17.scheme, b17.mini_axes, b17.label_pt, b17.mid, b17.rng


def want(name):
    return not ONLY or name in ONLY


def out(name):
    return os.path.join(OUT, name + ".png")


# ═════════════ ЕГЭ 2024, основная волна ═════════════

# №1: vₓ(t): (0;12) (2;4) (3;−12) (4;−12) (5;0) (6;−8); сетка 1 с × 4 м/с
if want("t1_vx_t_a_5_6"):
    p = Plot((0, 6), (-12, 12), size=(4.6, 5.0), grid_x=rng(0, 6, 1), grid_y=rng(-12, 12, 4), aspect="auto")
    p.axes("t, с", "vₓ, м/с", origin="", yneg=-13.5)
    p.xticks([2, 4, 6])
    p.ax.plot([1, 1], [-0.25, 0.25], color=INK, lw=1.4)
    p.ax.plot([3, 3], [-0.25, 0.25], color=INK, lw=1.4)
    p.ax.plot([5, 5], [-0.25, 0.25], color=INK, lw=1.4)
    p.yticks([-12, -8, -4, 0, 4, 8, 12])
    p.line([(0, 12), (2, 4), (3, -12), (4, -12), (5, 0), (6, -8)])
    p.finish(out("t1_vx_t_a_5_6"))

# №2: линейка (0…11 см) и динамометр 0…4 Н, шкала 1 Н = 2,5 см линейки, указатель на нуле
if want("t2_dynamometer_ruler_4n"):
    fig, ax = scheme((3.6, 4.6), (-1.6, 3.0), (-6.6, 1.2))
    # линейка: 0 см на y = 0, 1 см = 0,4
    k = 0.4
    ax.add_patch(Rectangle((-1.3, -11.6 * k - 0.5), 0.75, 11.6 * k + 1.3, fc="white", ec=INK, lw=1.6))
    ax.text(-0.95, 0.45, "см", ha="center", va="center", fontsize=FONT - 3)
    for i in range(23):
        y = -i * 0.5 * k
        big = i % 2 == 0
        ax.plot([-0.55 - (0.2 if big else 0.1), -0.55], [y, y], color=INK, lw=1.3 if big else 0.9)
        if big:
            ax.text(-0.8, y, str(i // 2), ha="right", va="center", fontsize=FONT - 5)
    # динамометр: 1 Н = 2,5 см = 1,0
    x0 = 0.9
    top, bot = 1.05, -4.4
    ax.add_patch(Rectangle((x0 - 0.75, bot), 1.6, top - bot, fc="white", ec=INK, lw=1.6))
    ax.text(x0 - 0.5, top - 0.25, "Н", ha="center", va="center", fontsize=FONT - 3)
    sx = x0 + 0.45
    n = 8
    ys = [top - 0.15 - i * 0.6 / n for i in range(n + 1)]
    xs = [sx + (0.1 if i % 2 else -0.1) for i in range(n + 1)]
    xs[0] = xs[-1] = sx
    ax.plot([sx, sx], [top, ys[0]], color=INK, lw=1.2)
    ax.plot(xs, ys, color=INK, lw=1.2)
    ax.plot([sx, sx], [ys[-1], bot - 1.0], color=INK, lw=1.2)
    ax.add_patch(Arc((sx - 0.1, bot - 1.0), 0.2, 0.2, theta1=180, theta2=360, color=INK, lw=1.4))
    ax.plot([sx - 0.2, sx - 0.2], [bot - 1.0, bot - 0.92], color=INK, lw=1.4)
    ax.add_patch(Polygon([(sx - 0.25, 0), (sx, 0.08), (sx, -0.08)], fc=ACCENT, ec=INK, lw=0.8, zorder=4))
    ax.plot([sx, x0 + 0.85], [0, 0], color=INK, lw=1.2)
    for i in range(41):
        y = -i * 0.1
        big = i % 10 == 0
        ax.plot([x0 - 0.75, x0 - 0.75 + (0.38 if big else 0.2)], [y, y], color=INK, lw=1.2 if big else 0.8)
        if big:
            ax.text(x0 - 0.2, y, str(i // 10), ha="left", va="center", fontsize=FONT - 4)
    save(fig, out("t2_dynamometer_ruler_4n"))

# №6: шайба на наклонной плоскости; А — парабола от 0 вверх и обратно в 0 в t₀, Б — прямая сверху вниз через ноль
if want("t6_puck_incline_y_py"):
    b17.OUT = OUT
    b17.puck_graphs17("t6_puck_incline_y_py", lambda x: 0.85 * 4 * (x / 2.4) * (1 - x / 2.4),
                      lambda x: 0.65 - 1.3 * x / 2.4, below_a=0.3, below_b=0.9)

# №9: p–V, цикл 1–2–3–4 — прямоугольник по клеткам: 1 (1;4), 2 (4;4), 3 (4;1), 4 (1;1); сетка 6 × 5 без делений
if want("t9_pV_rect_1_4_4_1"):
    p = Plot((0, 6), (0, 5), size=(4.6, 3.8), grid_x=rng(0, 6, 1), grid_y=rng(0, 5, 1), aspect="equal")
    p.axes("V", "p")
    pts = [(1, 4), (4, 4), (4, 1), (1, 1), (1, 4)]
    p.line(pts)
    for i in range(4):
        p.arrow_mid(pts[i], pts[i + 1], frac=0.6)
    for (x, y), s, dx, dy in (((1, 4), "1", -0.15, 0.15), ((4, 4), "2", 0.15, 0.15), ((4, 1), "3", 0.15, -0.15),
                              ((1, 1), "4", -0.15, -0.15)):
        p.ax.plot(x, y, "o", color=ACCENT, ms=7, zorder=5)
        p.ax.text(x + dx, y + dy, s, color=ACCENT, weight="bold", ha="right" if dx < 0 else "left",
                  va="bottom" if dy > 0 else "top", zorder=6)
    p.finish(out("t9_pV_rect_1_4_4_1"))

# №15: пучок входит из воздуха (сверху) в стекло (снизу); углы α и β от пунктирной нормали
if want("t15_air_to_glass_alpha_beta"):
    fig, ax = scheme((4.0, 2.9), (-2.0, 2.2), (-1.6, 1.3))
    ax.add_patch(Rectangle((-2.0, -1.5), 4.0, 1.5, fc=FILL, ec="none", zorder=0))
    ax.plot([-2.0, 2.0], [0, 0], color=INK, lw=1.4)
    ax.plot([0, 0], [1.25, -1.5], color=MUTED, lw=1.0, ls=(0, (4, 4)))
    a, g = math.radians(38), math.radians(22)
    P0 = (-1.55 * math.sin(a), 1.55 * math.cos(a))
    P1 = (1.6 * math.sin(g), -1.6 * math.cos(g))
    ax.plot([P0[0], 0, P1[0]], [P0[1], 0, P1[1]], color=ACCENT, lw=LW + 0.2, zorder=3)
    mid(ax, P0, (0, 0), at=0.45, ms=16)
    mid(ax, (0, 0), P1, at=0.95, ms=16)
    ax.add_patch(Arc((0, 0), 1.3, 1.3, theta1=90, theta2=90 + 38, color=INK, lw=1.2))
    ax.text(-0.25, 0.75, r"$\alpha$", ha="center", va="bottom")
    ax.add_patch(Arc((0, 0), 1.3, 1.3, theta1=-90, theta2=-90 + 22, color=INK, lw=1.2))
    ax.add_patch(Arc((0, 0), 1.4, 1.4, theta1=-90, theta2=-90 + 22, color=INK, lw=1.2))
    ax.text(0.08, -0.8, r"$\beta$", ha="left", va="top")
    ax.text(1.85, 1.05, "воздух", ha="right", va="top", color=MUTED, fontsize=FONT - 2)
    ax.text(-1.85, -1.4, "стекло", ha="left", va="bottom", color=MUTED, fontsize=FONT - 2)
    save(fig, out("t15_air_to_glass_alpha_beta"))

# №21: p–T без сетки: 1 → 2 по прямой через начало координат (пунктир к 0), 2 → 3 вправо (p = const), 3 → 4 вверх (T = const)
if want("t21_pT_1234_origin_isobar_isotherm"):
    fig, ax = scheme((3.6, 3.4), (-0.4, 3.9), (-0.45, 3.9))
    mini_axes(ax, "$T$", "$p$", w=3.2, h=3.1)
    ax.plot([0, 0.65], [0, 0.65], color=MUTED, lw=1.1, ls=(0, (4, 4)), zorder=1)
    pts = [(0.65, 0.65), (1.1, 1.1), (2.4, 1.1), (2.4, 2.85)]
    ax.plot(*zip(*pts), color=ACCENT, lw=LW + 0.6, solid_joinstyle="round", zorder=3)
    label_pt(ax, *pts[0], "1", dx=-0.1, dy=0.05, ha="right")
    label_pt(ax, *pts[1], "2", dx=-0.05, dy=0.12, ha="center")
    label_pt(ax, *pts[2], "3", dx=0.1, dy=-0.1, va="top")
    label_pt(ax, *pts[3], "4", dx=0.12, dy=0.0, va="center")
    save(fig, out("t21_pT_1234_origin_isobar_isotherm"))

# №25: C₁ слева, ключ К сверху, C₂ справа, R снизу
if want("t25_C1_K_C2_R"):
    c = Circuit(size=(4.6, 2.6))
    ax = c.ax
    c.wire((0, 1.07), (0, 2.0), (1.05, 2.0))
    c.wire((1.55, 2.0), (2.6, 2.0), (2.6, 1.07))
    c.key(1.05, 2.0, 1.55, label=None)
    ax.text(1.3, 2.4, "К", ha="center", va="bottom")
    for x, lab in ((0, "$C_1$"), (2.6, "$C_2$")):
        for y in (0.93, 1.07):
            ax.plot([x - 0.3, x + 0.3], [y, y], color=INK, lw=LW + 0.6, zorder=3)
        ax.text(x - 0.08, 1.2, lab, ha="right" if x == 0 else "left", va="bottom")
        ax.plot([x, x], [1.07, 1.0], color="white", lw=0)
    c.wire((0, 0.93), (0, 0), (2.6, 0), (2.6, 0.93))
    c.resistor(1.3, 0, label="$R$")
    c.save(out("t25_C1_K_C2_R"))

# №26: брусок M на гладком столе, сверху m₁ (μ), нить через блок на краю стола к висящему m₂
if want("t26_M_m1_m2_pulley"):
    fig, ax = scheme((5.0, 3.0), (-0.5, 5.2), (-2.6, 1.7))
    ax.plot([0, 3.9], [0, 0], color=INK, lw=1.6)
    hatch(ax, 0, 3.9, 0)
    ax.plot([3.9, 3.9], [0, -2.5], color=INK, lw=1.6)
    hatch_v(ax, 3.9, -2.5, 0, left=True)
    ax.add_patch(Rectangle((0.6, 0), 1.6, 0.85, fc=ACCENT, ec=INK, lw=1.6, zorder=3))
    ax.text(1.4, 0.42, "$M$", ha="center", va="center", color="white", zorder=4)
    ax.add_patch(Rectangle((1.1, 0.85), 0.7, 0.45, fc=ACCENT, ec=INK, lw=1.6, zorder=3))
    ax.text(1.45, 1.38, "$m_1$", ha="center", va="bottom")
    ax.plot([0.55, 1.1], [1.35, 0.87], color=INK, lw=1.1)
    ax.text(0.5, 1.38, r"$\mu$", ha="right", va="bottom")
    r = 0.2
    px, py = 4.12, 0.42 + r - r
    py = 0.65 - r
    ax.plot([3.9, px], [0, py], color=INK, lw=1.4)
    ax.add_patch(Circle((px, py), r, fc="white", ec=INK, lw=1.6, zorder=4))
    dot(ax, px, py, r=0.045)
    ax.plot([2.2, px], [py + r, py + r], color=INK, lw=1.4)
    ax.plot([px + r, px + r], [py, -1.4], color=INK, lw=1.4)
    ax.add_patch(Rectangle((px + r - 0.22, -2.2), 0.44, 0.8, fc=ACCENT, ec=INK, lw=1.6, zorder=3))
    ax.text(px + r + 0.32, -1.8, "$m_2$", ha="left", va="center")
    save(fig, out("t26_M_m1_m2_pulley"))


# ═════════════ Демоверсия ЕГЭ 2025 ═════════════

def smooth(pts, n=24):
    """Кривая Катмулла–Рома через точки."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out_ = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out_.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                     + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    out_.append(pts[-1])
    return out_


# №9: остывание двух тел t(Q): 1 — (0;8) (3;4) (5;4) (8;2); 2 — (0;8) (3;6) (7;6) (9;4); сетка 10 × 8 без делений
if want("t9_tQ_cooling_two_bodies"):
    p = Plot((0, 10), (0, 8), size=(4.8, 3.9), grid_x=rng(0, 10, 1), grid_y=rng(0, 8, 1), aspect="auto")
    p.axes("Q", "t")
    p.line([(0, 8), (3, 4), (5, 4), (8, 2)])
    p.line([(0, 8), (3, 6), (7, 6), (9, 4)])
    p.text(8.25, 1.75, "1", color=ACCENT, weight="bold", ha="left", va="top")
    p.text(9.25, 3.75, "2", color=ACCENT, weight="bold", ha="left", va="top")
    p.finish(out("t9_tQ_cooling_two_bodies"))

# №14: бусинки A (−3q) — C (середина) — B (+1,5q)
if want("t14_beads_m3q_p15q"):
    fig, ax = scheme((5.2, 1.6), (-0.6, 5.0), (-0.85, 0.85))
    ax.plot([0, 4.4], [0, 0], color=INK, lw=1.3, ls=(0, (5, 4)))
    ax.add_patch(Circle((0, 0), 0.14, fc=ACCENT, ec=INK, lw=1.4, zorder=4))
    ax.add_patch(Circle((4.4, 0), 0.14, fc=ACCENT, ec=INK, lw=1.4, zorder=4))
    dot(ax, 2.2, 0)
    ax.text(0, 0.3, "$-3q$", ha="center", va="bottom", fontsize=FONT + 1)
    ax.text(4.4, 0.3, "$+1{,}5q$", ha="center", va="bottom", fontsize=FONT + 1)
    for x, nm in ((0, "A"), (2.2, "C"), (4.4, "B")):
        ax.text(x, -0.3, nm, ha="center", va="top", fontsize=FONT + 1, style="italic")
    save(fig, out("t14_beads_m3q_p15q"))

# №15: пучок из воздуха в бензин — как t15_air_to_glass_alpha_beta, подпись «бензин»
if want("t15_air_to_benzene_alpha_beta"):
    fig, ax = scheme((4.0, 2.9), (-2.0, 2.2), (-1.6, 1.3))
    ax.add_patch(Rectangle((-2.0, -1.5), 4.0, 1.5, fc=FILL, ec="none", zorder=0))
    ax.plot([-2.0, 2.0], [0, 0], color=INK, lw=1.4)
    ax.plot([0, 0], [1.25, -1.5], color=MUTED, lw=1.0, ls=(0, (4, 4)))
    a, g = math.radians(38), math.radians(22)
    P0 = (-1.55 * math.sin(a), 1.55 * math.cos(a))
    P1 = (1.6 * math.sin(g), -1.6 * math.cos(g))
    ax.plot([P0[0], 0, P1[0]], [P0[1], 0, P1[1]], color=ACCENT, lw=LW + 0.2, zorder=3)
    mid(ax, P0, (0, 0), at=0.45, ms=16)
    mid(ax, (0, 0), P1, at=0.95, ms=16)
    ax.add_patch(Arc((0, 0), 1.3, 1.3, theta1=90, theta2=90 + 38, color=INK, lw=1.2))
    ax.text(-0.25, 0.75, r"$\alpha$", ha="center", va="bottom")
    ax.add_patch(Arc((0, 0), 1.3, 1.3, theta1=-90, theta2=-90 + 22, color=INK, lw=1.2))
    ax.add_patch(Arc((0, 0), 1.4, 1.4, theta1=-90, theta2=-90 + 22, color=INK, lw=1.2))
    ax.text(0.08, -0.8, r"$\beta$", ha="left", va="top")
    ax.text(1.85, 1.05, "воздух", ha="right", va="top", color=MUTED, fontsize=FONT - 2)
    ax.text(-1.85, -1.4, "бензин", ha="left", va="bottom", color=MUTED, fontsize=FONT - 2)
    save(fig, out("t15_air_to_benzene_alpha_beta"))

# №21: рис. 1 — n(p): 1 (2;2) → 2 (4;4) → 3 (8;4), сетка 9 × 6; рис. 2 — пустая сетка p–V 9 × 6 с точкой 1 (6;1)
if want("t21_n_p_to_pV"):
    fig, axs = plt.subplots(1, 2, figsize=(8.4, 3.6))
    for ax, (xl, yl, cap_) in zip(axs, (("$p$", "$n$", "Рис. 1"), ("$V$", "$p$", "Рис. 2"))):
        ax.axis("off")
        ax.set_aspect("equal")
        for i in range(10):
            ax.plot([i, i], [0, 6], color="#cbd5e1", lw=1, zorder=0)
        for j in range(7):
            ax.plot([0, 9], [j, j], color="#cbd5e1", lw=1, zorder=0)
        ax.annotate("", xy=(10.3, 0), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=14))
        ax.annotate("", xy=(0, 7.3), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=14))
        ax.text(10.3, -0.3, xl, ha="center", va="top")
        ax.text(-0.3, 7.3, yl, ha="right", va="center")
        ax.text(-0.3, -0.3, "0", ha="right", va="top", fontsize=FONT - 1)
        ax.text(4.5, -0.9, cap_, ha="center", va="top", fontsize=FONT - 1)
        ax.set_xlim(-1.0, 10.8)
        ax.set_ylim(-1.9, 7.8)
    ax = axs[0]
    ax.plot([2, 4, 8], [2, 4, 4], color=ACCENT, lw=LW + 0.4, solid_joinstyle="round", zorder=3)
    for (x, y), s, dx, dy in (((2, 2), "1", -0.25, -0.1), ((4, 4), "2", -0.1, 0.25), ((8, 4), "3", 0.1, 0.25)):
        ax.plot(x, y, "o", color=ACCENT, ms=6, zorder=5)
        ax.text(x + dx, y + dy, s, color=ACCENT, weight="bold", ha="center", va="bottom" if dy > 0 else "top")
    ax = axs[1]
    ax.plot(6, 1, "o", color=ACCENT, ms=6, zorder=5)
    ax.text(6.15, 1.2, "1", color=ACCENT, weight="bold", ha="left", va="bottom")
    save(fig, out("t21_n_p_to_pV"))

# №22: x(t) автомобиля, t в минутах 0…7, x 0…1800 м; гладкая кривая по точкам оригинала; сетка 1 мин × 200 м
if want("t22_x_t_car"):
    p = Plot((0, 7), (0, 1800), size=(5.0, 3.8), grid_x=rng(0, 7, 1), grid_y=rng(0, 1800, 200), aspect="auto")
    p.axes("t, мин", "x, м")
    p.xticks([1, 2, 3, 4, 5, 6])
    p.yticks([600, 1200, 1800])
    p.line(smooth([(0, 600), (1, 307), (1.7, 201), (2, 287), (2.5, 595), (3, 887), (4, 1197), (5, 1410), (6, 1610),
                   (7, 1800)]))
    p.finish(out("t22_x_t_car"))

# №23: вид сверху — рельсы, слева конденсатор C, стержень со скоростью v вправо, поле «от нас» (крестики)
if want("t23_rails_capacitor_top"):
    fig, ax = scheme((4.6, 3.0), (-0.9, 4.4), (-0.5, 2.9))
    for y in (0.3, 2.1):
        ax.add_patch(Rectangle((0, y - 0.05), 3.6, 0.1, fc="white", ec=INK, lw=1.4, zorder=2))
    ax.plot([0, 0], [0.3, 1.1], color=INK, lw=1.6)
    ax.plot([0, 0], [1.3, 2.1], color=INK, lw=1.6)
    for y in (1.1, 1.3):
        ax.plot([-0.4, 0.4], [y, y], color=INK, lw=LW + 0.6, zorder=3)
    ax.text(-0.3, 0.95, "$C$", ha="right", va="top")
    ax.add_patch(Rectangle((1.6, 0.25), 0.1, 1.9, fc="white", ec=INK, lw=1.4, zorder=3))
    ax.annotate("", xy=(2.6, 1.2), xytext=(1.7, 1.2), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=16), zorder=4)
    ax.text(2.6, 1.55, r"$\vec v$", ha="center", va="center")
    for x in (0.9, 2.3, 3.6):
        for y in (-0.15, 1.2, 2.55):
            if (x, y) != (2.3, 1.2):
                ax.text(x, y, "×", ha="center", va="center", color=ACCENT, fontsize=FONT - 1)
    ax.text(2.75, 2.6, r"$\vec B$", ha="center", va="center")
    save(fig, out("t23_rails_capacitor_top"))


# ═════════════ ЕГЭ 2025, основная волна, Центр ═════════════

# №1: vₓ(t): (0;15) (5;−10) (7;−10) (10;0) (12;5) (15;5) (19;−5); сетка 1 с × 2,5 м/с
if want("t1_vx_t_path_5_10"):
    p = Plot((0, 20), (-15, 15), size=(5.4, 4.4), grid_x=rng(0, 20, 1), grid_y=rng(-15, 15, 2.5), aspect="auto")
    p.axes("t, с", "vₓ, м/с", origin="", yneg=-16.5)
    p.xticks([5, 10, 15, 20])
    p.yticks([-15, -10, -5, 0, 5, 10, 15], ["−15", "−10", "−5", "0", "5", "10", "15"])
    p.line([(0, 15), (5, -10), (7, -10), (10, 0), (12, 5), (15, 5), (19, -5)])
    p.finish(out("t1_vx_t_path_5_10"))

# №5: пружинный маятник: стена слева, пружина, брусок; отметки A, O (пунктир), B на полу
if want("t5_spring_A_O_B"):
    fig, ax = scheme((5.6, 2.3), (-0.5, 6.3), (-0.95, 1.6))
    ax.plot([0, 6.0], [0, 0], color=INK, lw=1.6)
    hatch(ax, 0, 6.0, 0)
    ax.plot([0, 0], [0, 1.5], color=INK, lw=1.6)
    hatch_v(ax, 0, 0, 1.5, left=True)
    xs = [0, 1.2, 1.3] + [1.3 + 0.2 * i for i in range(1, 9)] + [3.1, 3.3]
    ys = [0.55, 0.55, 0.55] + [0.55 + (0.3 if i % 2 else -0.3) for i in range(1, 9)] + [0.55, 0.55]
    ax.plot(xs, ys, color=INK, lw=1.6, solid_joinstyle="round")
    ax.add_patch(Rectangle((3.3, 0), 1.0, 0.95, fc=ACCENT, ec=INK, lw=1.6, zorder=3))
    ax.annotate("", xy=(3.1, 0.55), xytext=(3.32, 0.55), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.4, mutation_scale=16), zorder=4)
    for x, s in ((1.6, "A"), (2.6, "O"), (3.8, "B")):
        ax.plot([x, x], [-0.15, 0.15 if s != "O" else 1.45], color=INK, lw=1.4, ls="-" if s != "O" else (0, (4, 3)), zorder=4)
        ax.text(x, -0.3, s, ha="center", va="top", fontsize=FONT + 1)
    save(fig, out("t5_spring_A_O_B"))

# №11: ВАХ лампы I(U): (0;0) … (30;2), выпуклая кривая; сетка 5 В × 0,5 А
if want("t11_lamp_IU_30_2"):
    p = Plot((0, 35), (0, 2.5), size=(4.6, 3.6), grid_x=rng(0, 35, 5), grid_y=rng(0, 2.5, 0.5), aspect="auto")
    p.axes("U, В", "I, А")
    p.xticks([10, 20, 30])
    p.yticks([1, 2])
    p.line(smooth([(0, 0), (10, 0.79), (20, 1.5), (30, 2.0), (35, 2.15)], n=30))
    p.finish(out("t11_lamp_IU_30_2"))

# №14: d(t): от d₀ (1 клетка) равномерно до 4d₀ в момент t₄; сетка 4 × 5
if want("t14_d_t_d0_4d0"):
    p = Plot((0, 4), (0, 5), size=(3.8, 3.6), grid_x=rng(0, 4, 1), grid_y=rng(0, 5, 1), aspect="auto")
    p.axes("t", "d")
    p.xticks([1, 2, 3, 4], ["t₁", "t₂", "t₃", "t₄"])
    p.yticks([1], ["d₀"])
    p.line([(0, 1), (4, 4)])
    p.ax.plot([0, 4], [1, 4], "o", color=ACCENT, ms=6, zorder=5)
    p.finish(out("t14_d_t_d0_4d0"))

# №19: миллиамперметр, шкалы −40…40 и −4…4, клеммы «−», «6 мА», «60 мА» (подключены «−» и «60 мА»), стрелка 36 мА
if want("t19_milliammeter_36"):
    from style import dial_meter
    fig, _ = dial_meter(scales=[(-40, 40, 20, 10), (-4, 4, 2, 10)], needle_value=36, scale_index=0,
                        letter="мА", terminals=["−", "6 мА", "60 мА"], connected=["−", "60 мА"])
    save(fig, out("t19_milliammeter_36"))

# №20: пять конденсаторов: 1) ε₂ S₂ d₂; 2) ε₂ S₁ d₂; 3) ε₂ S₂ d₁; 4) ε₁ S₁ d₁; 5) ε₁ S₂ d₂ (как в оригинале: 1, 3, 5 сверху; 2, 4 снизу)
if want("t20_capacitors_eps_S_d"):
    fig, ax = scheme((6.6, 3.6), (-0.3, 9.3), (-0.6, 4.6))

    def capac(x, y, n, eps, S, d, big, wide):
        h = 1.5 if big else 1.15
        w = 0.9 if wide else 0.5
        ax.plot([x - w / 2 - 0.5, x - w / 2], [y, y], color=INK, lw=1.2)
        ax.plot([x + w / 2, x + w / 2 + 0.5], [y, y], color=INK, lw=1.2)
        ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc="white", ec=INK, lw=1.0, hatch="\\\\\\" if eps == 2 else "///", zorder=1))
        for sx in (x - w / 2 - 0.08, x + w / 2):
            ax.add_patch(Rectangle((sx, y - h / 2), 0.08, h, fc=MUTED, ec=INK, lw=1.0, zorder=2))
        ax.text(x, y + h / 2 + 0.08, f"$\\varepsilon_{eps}$", ha="center", va="bottom", fontsize=FONT - 2)
        ax.text(x + w / 2 + 0.15, y + 0.08, f"$S_{S}$", ha="left", va="bottom", fontsize=FONT - 2)
        ax.annotate("", xy=(x + w / 2, y - h / 2 - 0.15), xytext=(x - w / 2, y - h / 2 - 0.15),
                    arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=1.0, mutation_scale=8))
        ax.text(x, y - h / 2 - 0.25, f"$d_{d}$", ha="center", va="top", fontsize=FONT - 2)
        ax.text(x - 1.4, y + h / 2 + 0.05, f"{n})", ha="left", va="center", fontsize=FONT - 1)

    capac(1.5, 3.1, 1, 2, 2, 2, True, True)
    capac(4.6, 3.1, 3, 2, 2, 1, True, False)
    capac(7.8, 3.1, 5, 1, 2, 2, True, True)
    capac(1.5, 0.8, 2, 2, 1, 2, False, True)
    capac(4.6, 0.8, 4, 1, 1, 1, False, False)
    save(fig, out("t20_capacitors_eps_S_d"))

# №22: давление насыщенного пара pн(t), гПа: кривая через (0;7,5) (10;13) (20;25) (22;30) (30;50) (38;80); точки 1 (38;80) и 2 (22;30)
if want("t22_vapor_pressure_38_22"):
    p = Plot((0, 40), (0, 80), size=(6.4, 3.6), grid_x=rng(0, 40, 2), grid_y=rng(0, 80, 10), aspect="auto")
    p.axes("t, °C", "pн, гПа")
    p.xticks([10, 20, 30, 40], mark=False)
    p.yticks([10, 20, 30, 40, 50, 60, 70, 80], mark=False)
    p.line(smooth([(0, 7.5), (10, 13), (22, 30), (30, 50), (38, 80)], n=30))
    for (x, y), s in (((38, 80), "1"), ((22, 30), "2")):
        p.ax.plot(x, y, "o", color=ACCENT, ms=6, zorder=5)
        p.ax.text(x + 0.6, y - 2, s, color=ACCENT, weight="bold", ha="left", va="top")
    p.finish(out("t22_vapor_pressure_38_22"))

# №26: стержень m с шарниром на потолке справа, нижний конец на доске под углом α = 30°; доска на полу, сила F влево, v = const
if want("t26_rod_hinge_board"):
    fig, ax = scheme((5.6, 2.9), (-0.4, 6.4), (-0.55, 2.75))
    ax.plot([0, 6.0], [0, 0], color=INK, lw=1.4)
    hatch(ax, 0, 6.0, 0, step=0.22)
    ax.add_patch(Rectangle((1.2, 0.02), 3.8, 0.38, fc="#e2e8f0", ec=INK, lw=1.6, zorder=2))
    x0, y0 = 2.0, 0.42
    L = 4.0
    x1, y1 = x0 + L * math.cos(math.radians(30)), y0 + L * math.sin(math.radians(30))
    ax.plot([x0, x1], [y0, y1], color=ACCENT, lw=7, solid_capstyle="round", zorder=3)
    ax.plot([x1 - 0.9, x1 + 0.8], [y1 + 0.2, y1 + 0.2], color=INK, lw=1.4)
    hatch(ax, x1 - 0.9, x1 + 0.8, y1 + 0.2, down=False, step=0.2)
    ax.add_patch(Polygon([(x1, y1), (x1 - 0.2, y1 + 0.2), (x1 + 0.2, y1 + 0.2)], fc="white", ec=INK, lw=1.4, zorder=4))
    dot(ax, x1, y1, r=0.07)
    ax.add_patch(Arc((x0, y0), 1.6, 1.6, theta1=0, theta2=30, color=INK, lw=1.2, zorder=4))
    ax.text(x0 + 0.95, y0 + 0.2, r"$\alpha$", ha="left", va="center")
    ax.text((x0 + x1) / 2 - 0.15, (y0 + y1) / 2 + 0.3, "$m$", ha="right", va="bottom")
    ax.annotate("", xy=(0.2, 0.21), xytext=(1.2, 0.21), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=14), zorder=4)
    dot(ax, 1.2, 0.21, r=0.06)
    ax.text(0.6, 0.35, r"$\vec F$", ha="center", va="bottom")
    ax.text(5.9, 0.75, r"$\vec v = \mathrm{const}$", ha="right", va="bottom")
    save(fig, out("t26_rod_hinge_board"))


# ═════════════ Демоверсия ЕГЭ 2024 ═════════════

# №1: vₓ(t): (0;5) (3;5) (5;15) (10;−10) (12;−10) (18;5) (20;5); сетка 1 с × 2,5 м/с
if want("t1_vx_t_demo24_8_10"):
    p = Plot((0, 20), (-15, 15), size=(5.6, 4.6), grid_x=rng(0, 20, 1), grid_y=rng(-15, 15, 2.5), aspect="auto")
    p.axes("t, с", "vₓ, м/с", origin="", yneg=-15)
    p.xticks([5, 10, 15, 20])
    p.yticks([-15, -10, -5, 0, 5, 10, 15])
    p.line([(0, 5), (3, 5), (5, 15), (10, -10), (12, -10), (18, 5), (20, 5)])
    p.finish(out("t1_vx_t_demo24_8_10"))

# №2: a(F): прямая из 0 в (7; 0,25); сетка 1 Н × 0,05 м/с²
if want("t2_a_F_28kg"):
    p = Plot((0, 7), (0, 0.25), size=(4.8, 3.6), grid_x=rng(0, 7, 1), grid_y=rng(0, 0.25, 0.05), aspect="auto")
    p.axes("F, Н", "a, м/с²")
    p.xticks([2, 4, 6])
    p.yticks([0.1, 0.2], ["0,1", "0,2"])
    p.line([(0, 0), (7, 0.25)])
    p.finish(out("t2_a_F_28kg"))

# №4: коромысло на подвесе, d₁ = 2d₂, грузы m₁ слева и m₂ справа
if want("t4_beam_d1_d2"):
    fig, ax = scheme((5.4, 2.6), (-0.6, 7.6), (-2.3, 1.6))
    ax.add_patch(Rectangle((0, -0.08), 6.9, 0.16, fc="#e2e8f0", ec=INK, lw=1.4, zorder=3))
    sx = 4.6
    ax.plot([sx - 0.8, sx + 0.8], [1.3, 1.3], color=INK, lw=1.4)
    hatch(ax, sx - 0.8, sx + 0.8, 1.3, down=False, step=0.2)
    ax.plot([sx, sx], [1.3, 0.08], color=INK, lw=1.4)
    for x0, x1, lab in ((0, sx, "$d_1$"), (sx, 6.9, "$d_2$")):
        ax.annotate("", xy=(x0, 0.45), xytext=(x1, 0.45), arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=1.2, mutation_scale=12))
        ax.text((x0 + x1) / 2, 0.55, lab, ha="center", va="bottom")
    for x, lab, fc, ha, dx in ((0, "$m_1$", ACCENT, "right", -0.4), (6.9, "$m_2$", FILL, "left", 0.4)):
        ax.plot([x, x], [-0.08, -1.5], color=INK, lw=1.2)
        ax.add_patch(Circle((x, -1.8), 0.3, fc=fc, ec=INK, lw=1.4, zorder=3))
        ax.text(x + dx, -1.8, lab, ha=ha, va="center")
    save(fig, out("t4_beam_d1_d2"))

# №5: маятник, положения 3 (слева), 2 (внизу), 1 (справа, отпущен отсюда)
if want("t5_pendulum_1_2_3"):
    fig, ax = scheme((3.6, 3.4), (-2.0, 2.0), (-3.6, 0.5))
    ax.plot([-0.6, 0.6], [0, 0], color=INK, lw=1.4)
    hatch(ax, -0.6, 0.6, 0, down=False, step=0.18)
    L, a = 3.0, math.radians(32)
    pts = {"1": (L * math.sin(a), -L * math.cos(a)), "2": (0, -L), "3": (-L * math.sin(a), -L * math.cos(a))}
    for k, (x, y) in pts.items():
        ax.plot([0, x], [0, y], color=INK, lw=1.4 if k == "1" else 1.0, ls="-" if k == "1" else (0, (4, 4)), zorder=2)
    th = [math.radians(-32 + 64 * i / 40) for i in range(41)]
    ax.plot([L * math.sin(t) for t in th], [-L * math.cos(t) for t in th], color=MUTED, lw=1.0, ls=(0, (4, 4)), zorder=1)
    for k, (x, y) in pts.items():
        ax.add_patch(Circle((x, y), 0.22, fc=ACCENT if k == "1" else "white", ec=INK, lw=1.4, zorder=4))
        ax.text(x, y - 0.32, k, ha="center", va="top")
    save(fig, out("t5_pendulum_1_2_3"))

# №13: собирающая линза, S справа сверху (за 2F), точки 1–4 (в единицах F)
if want("t13_lens_S_1_4"):
    fig, ax = scheme((5.0, 3.0), (-3.0, 3.2), (-1.6, 1.6))
    ax.plot([-2.8, 3.0], [0, 0], color=INK, lw=1.4)
    ax.annotate("", xy=(0, 1.5), xytext=(0, -1.5), arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=2.0, mutation_scale=16))
    dot(ax, 0, 0, r=0.05)
    ax.text(0.12, -0.12, "$O$", ha="left", va="top")
    for x in (-1, 1):
        ax.plot([x, x], [-0.07, 0.07], color=INK, lw=1.4)
        ax.text(x, -0.14, "$F$", ha="center", va="top")
    ax.text(2.28, 0.95, "✱", ha="center", va="center", color=ACCENT, fontsize=FONT + 4)
    ax.text(2.45, 0.85, "$S$", ha="left", va="top")
    for k, (x, y, dx, dy) in {"1": (2.28, -0.78, 0.1, -0.08), "2": (-1.77, 0.97, -0.12, 0.08),
                              "3": (-1.77, -0.78, -0.12, 0.08), "4": (-0.58, -0.25, 0.1, -0.1)}.items():
        dot(ax, x, y, r=0.06, color=ACCENT)
        ax.text(x + dx, y + dy, k, ha="left" if dx > 0 else "right", va="top" if dy < 0 else "bottom", color=ACCENT, weight="bold")
    save(fig, out("t13_lens_S_1_4"))

# №24: цикл 1 (V₀; p₀) → 2 (V₀; 2p₀) → 3 (4V₀; 3p₀) → 1; сетка V₀ × p₀
if want("t24_pV_cycle_1_2_3"):
    p = Plot((0, 4), (0, 3), size=(4.2, 3.4), grid_x=rng(0, 4, 1), grid_y=rng(0, 3, 1), aspect="auto")
    p.axes("V", "p")
    p.xticks([1, 4], ["V₀", "4V₀"])
    p.yticks([1, 3], ["p₀", "3p₀"])
    pts = [(1, 1), (1, 2), (4, 3), (1, 1)]
    p.line(pts)
    for a_, b_ in zip(pts, pts[1:]):
        p.arrow_mid(a_, b_)
    for (x, y), s, dx, dy, ha in (((1, 1), "1", -0.1, -0.1, "right"), ((1, 2), "2", -0.1, 0.05, "right"), ((4, 3), "3", 0.1, 0.0, "left")):
        p.text(x + dx, y + dy, s, ha=ha, va="center", color=ACCENT, weight="bold")
    p.finish(out("t24_pV_cycle_1_2_3"))

# №25: вид сверху — П-образный стержень (закрыт слева), перемычка справа, v вправо, поле «от нас»
if want("t25_P_rod_jumper_B"):
    fig, ax = scheme((4.6, 3.0), (-0.3, 5.3), (-0.3, 3.3))
    ax.plot([3.4, 0, 0, 3.4], [3.0, 3.0, 0, 0], color=INK, lw=2.0, zorder=2)
    ax.add_patch(Rectangle((2.9, -0.05), 0.14, 3.1, fc=ACCENT, ec=INK, lw=1.2, zorder=3))
    for x in (0.55, 1.45, 2.35):
        for y in (0.5, 1.5, 2.5):
            ax.add_patch(Circle((x, y), 0.24, fc="white", ec=ACCENT, lw=1.4, zorder=2))
            ax.text(x, y, "×", ha="center", va="center", color=ACCENT, fontsize=FONT + 2, zorder=3)
    ax.text(1.9, 1.0, r"$\vec B$", ha="center", va="center")
    ax.annotate("", xy=(4.9, 1.5), xytext=(3.6, 1.5), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.8, mutation_scale=16))
    ax.text(4.25, 1.65, r"$\vec v$", ha="center", va="bottom")
    save(fig, out("t25_P_rod_jumper_B"))

# №26: брусок M на столе, сила F под углом α вверх-вправо, нить влево через блок на краю стола к грузу m
if want("t26_M_F_alpha_pulley_m"):
    fig, ax = scheme((5.0, 2.8), (-0.9, 5.4), (-2.4, 1.7))
    ax.plot([0, 4.0], [0, 0], color=INK, lw=1.6)
    hatch(ax, 0, 4.0, 0)
    ax.plot([0, 0], [0, -2.3], color=INK, lw=1.6)
    hatch_v(ax, 0, -2.3, 0, left=False)
    ax.add_patch(Rectangle((1.6, 0), 1.3, 0.9, fc=FILL, ec=INK, lw=1.6, zorder=3))
    ax.text(2.25, 0.45, "$M$", ha="center", va="center")
    r = 0.22
    px, py = -0.22, 0.45 - r + 0.0
    py = 0.45 - r
    ax.plot([0, px], [0, py], color=INK, lw=1.4)
    ax.add_patch(Circle((px, py), r, fc="white", ec=INK, lw=1.6, zorder=4))
    dot(ax, px, py, r=0.045)
    ax.plot([px, 1.6], [py + r, py + r], color=INK, lw=1.4)
    ax.plot([px - r, px - r], [py, -1.5], color=INK, lw=1.4)
    ax.add_patch(Rectangle((px - r - 0.25, -2.1), 0.5, 0.6, fc=FILL, ec=INK, lw=1.6, zorder=3))
    ax.text(px - r - 0.4, -1.8, "$m$", ha="right", va="center")
    x0, y0 = 2.9, 0.6
    ax.plot([x0, x0 + 1.9], [y0, y0], color=MUTED, lw=1.1, ls=(0, (4, 4)))
    a = math.radians(30)
    ax.annotate("", xy=(x0 + 1.6 * math.cos(a), y0 + 1.6 * math.sin(a)), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=2.0, mutation_scale=16), zorder=5)
    ax.text(x0 + 0.95, y0 + 0.75, r"$\vec F$", ha="right", va="bottom")
    ax.add_patch(Arc((x0, y0), 1.3, 1.3, theta1=0, theta2=30, color=INK, lw=1.2))
    ax.text(x0 + 0.8, y0 + 0.17, r"$\alpha$", ha="left", va="center")
    save(fig, out("t26_M_F_alpha_pulley_m"))
