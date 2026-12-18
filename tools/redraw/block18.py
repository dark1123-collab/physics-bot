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
