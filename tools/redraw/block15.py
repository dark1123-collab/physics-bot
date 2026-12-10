"""Блок 15: картинки варианта ЕГЭ 2026, пересдача (Центр) — новые задачи №1, 6, 9, 11, 13, 21, 22, 24, 25, 26.

Расположение, сетки и подписи — как в оригиналах (inbox/«Реальный вариант ЕГЭ 2026 ПересдачаЦентр»), стиль — наш.
Результат — tools/redraw/preview/ (имена как в images/).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle  # noqa: E402

from block14 import arr, frange, grid, mid_arrow  # noqa: E402
from style import ACCENT, FILL, FONT, INK, LW, MUTED, save, spring  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "preview")
ONLY = set(sys.argv[1:])


def want(name):
    return not ONLY or name in ONLY


def done(fig, name):
    save(fig, os.path.join(OUT, name + ".png"))


def hatch_line(ax, x1, y1, x2, y2, side=(0.0, -1.0), step=0.28, length=0.28, lw=1.2):
    """Штриховка опоры вдоль отрезка; side — направление штрихов (наружу от опоры)."""
    ax.plot([x1, x2], [y1, y2], color=INK, lw=LW, zorder=3)
    L = math.hypot(x2 - x1, y2 - y1)
    n = int(L / step)
    for i in range(n + 1):
        t = i / max(n, 1)
        x, y = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
        ax.plot([x, x + (side[0] - 0.6) * length if side[0] == 0 else x + side[0] * length],
                [y, y + side[1] * length - (0.6 * length if side[1] == 0 else 0)], color=INK, lw=lw, zorder=2)


# №1: vₓ(t) — (0;10) (5;20) (10;0) (15;20), сетка 2,5 с × 5 м/с
if want("t1_v_t_75m"):
    fig, ax = plt.subplots(figsize=(5.6, 4.0))
    grid(ax, frange(0, 15, 2.5), frange(0, 20, 5))
    ax.plot([0, 5, 10, 15], [10, 20, 0, 20], color=ACCENT, lw=LW + 0.6, solid_joinstyle="round", zorder=3)
    arr(ax, (0, 0), (17.6, 0))
    arr(ax, (0, 0), (0, 24.5))
    for x in (5, 10, 15):
        ax.text(x, -1.2, str(x), ha="center", va="top")
    for y in (5, 10, 15, 20):
        ax.text(-0.5, y, str(y), ha="right", va="center")
    ax.text(-0.5, -1.2, "0", ha="right", va="top")
    ax.text(17.6, -1.2, "$t$, с", ha="right", va="top")
    ax.text(0.4, 24.5, "$v_x$, м/с", ha="left", va="top")
    ax.set_xlim(-2.6, 18)
    ax.set_ylim(-4, 25)
    ax.axis("off")
    done(fig, "t1_v_t_75m")

# №6: графики А (V-образный, минимум 0 в t₁) и Б (горизонталь ниже оси)
if want("t6_graphs_x_4_5t_2t2"):
    fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.4))
    for ax, name in zip(axs, ("А", "Б")):
        ax.add_patch(Circle((-0.55, 3.35), 0.3, fc=INK, ec=INK, zorder=5))
        ax.text(-0.55, 3.35, name, ha="center", va="center", color="white", fontsize=FONT - 1, fontweight="bold", zorder=6)
        ax.set_xlim(-0.9, 4.6)
        ax.set_ylim(-2.2, 3.8)
        ax.axis("off")
    a, b = axs
    arr(a, (0, 0), (4.3, 0))
    arr(a, (0, 0), (0, 3.2))
    a.plot([0, 1.5, 4.0], [1.6, 0, 2.6], color=ACCENT, lw=LW + 0.6, solid_joinstyle="round", zorder=3)
    a.plot([1.5, 1.5], [-0.1, 0.1], color=INK, lw=1.4)
    a.text(1.5, -0.2, "$t_1$", ha="center", va="top")
    a.text(4.3, -0.2, "$t$", ha="right", va="top")
    a.text(-0.12, -0.2, "0", ha="right", va="top")
    arr(b, (0, -2.0), (0, 3.0))
    arr(b, (0, 1.2), (4.3, 1.2))
    b.plot([0, 4.0], [-0.9, -0.9], color=ACCENT, lw=LW + 0.6, zorder=3)
    b.plot([1.5, 1.5], [1.1, 1.3], color=INK, lw=1.4)
    b.text(1.5, 1.0, "$t_1$", ha="center", va="top")
    b.text(4.3, 1.0, "$t$", ha="right", va="top")
    b.text(-0.12, 1.2, "0", ha="right", va="center")
    done(fig, "t6_graphs_x_4_5t_2t2")

# №9: p ∝ V — отрезок 1 → 2 на прямой через начало координат (продолжение к 0 пунктиром)
if want("t9_pV_direct_12"):
    fig, ax = plt.subplots(figsize=(4.6, 3.6))
    arr(ax, (0, 0), (4.4, 0))
    arr(ax, (0, 0), (0, 3.4))
    P1, P2 = (1.0, 0.65), (3.6, 2.35)
    ax.plot([0, P1[0]], [0, P1[1]], color=MUTED, lw=1.3, ls=(0, (5, 4)), zorder=2)
    ax.plot([P1[0], P2[0]], [P1[1], P2[1]], color=ACCENT, lw=LW + 0.4, zorder=3)
    mid_arrow(ax, P1, P2)
    for p in (P1, P2):
        ax.plot(*p, "o", color=ACCENT, ms=8, zorder=4)
    kw = dict(fontsize=FONT + 2, fontweight="bold", color=ACCENT)
    ax.text(P1[0], P1[1] + 0.2, "1", ha="center", va="bottom", **kw)
    ax.text(P2[0], P2[1] + 0.2, "2", ha="center", va="bottom", **kw)
    ax.text(-0.15, -0.15, "0", ha="right", va="top")
    ax.text(4.4, -0.15, "$V$", ha="right", va="top", fontsize=FONT + 2)
    ax.text(-0.15, 3.4, "$p$", ha="right", va="top", fontsize=FONT + 2)
    ax.set_xlim(-0.6, 4.6)
    ax.set_ylim(-0.6, 3.5)
    ax.axis("off")
    done(fig, "t9_pV_direct_12")

# №11: I(U) — прямая из нуля до (4 В; 0,04 А), сетка 1 В × 0,01 А до 5 В и 0,04 А
if want("t11_I_U_100ohm"):
    fig, ax = plt.subplots(figsize=(5.0, 4.0))
    grid(ax, frange(0, 5, 1), frange(0, 0.04, 0.01))
    ax.plot([0, 4], [0, 0.04], color=ACCENT, lw=LW + 0.6, solid_capstyle="round", zorder=3)
    ax.plot([0, 4], [0, 0.04], "o", color=ACCENT, ms=6, zorder=4)
    arr(ax, (0, 0), (6.0, 0))
    arr(ax, (0, 0), (0, 0.05))
    for x in (1, 3, 5):
        ax.text(x, -0.0025, str(x), ha="center", va="top")
    for y, s in ((0.01, "0,01"), (0.02, "0,02"), (0.03, "0,03")):
        ax.text(-0.15, y, s, ha="right", va="center")
    ax.text(-0.15, -0.0025, "0", ha="right", va="top")
    ax.text(6.0, 0.0015, "$U$, В", ha="center", va="bottom")
    ax.text(-0.15, 0.05, "$I$, А", ha="right", va="top")
    ax.set_xlim(-1.4, 6.2)
    ax.set_ylim(-0.007, 0.051)
    ax.axis("off")
    done(fig, "t11_I_U_100ohm")


def lens(ax, x, h, converging=True, angle=0.0, color=INK, dashed=False):
    """Тонкая линза — отрезок со стрелками на концах (собирающая — наружу); angle — поворот от вертикали, градусы."""
    a = math.radians(angle)
    dx, dy = h * math.sin(a), h * math.cos(a)
    ls = (0, (5, 4)) if dashed else "-"
    ax.plot([x - dx, x + dx], [-dy, dy], color=color, lw=LW, ls=ls, zorder=3)
    for s in (1, -1):
        tip = (x + s * dx, s * dy)
        base = (x + s * dx * 0.86, s * dy * 0.86)
        arrowstyle = "-|>" if converging else "<|-"
        ax.annotate("", xy=tip, xytext=base, arrowprops=dict(arrowstyle=arrowstyle, color=color, lw=0,
                                                              mutation_scale=22, shrinkA=0, shrinkB=0), zorder=4)


# №13: собирающая линза, F и 2F с обеих сторон; предмет AB справа между F и 2F; стрелки 1–4 слева
if want("t13_lens_arrows_1234"):
    F = 2.0
    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    ax.plot([-6.6, 6.6], [0, 0], color=INK, lw=1.4, zorder=1)
    lens(ax, 0, 2.3)
    for x, s in ((-2 * F, "$2F$"), (-F, "$F$"), (F, "$F$"), (2 * F, "$2F$")):
        ax.plot([x, x], [-0.12, 0.12], color=INK, lw=1.4)
        ax.text(x, -0.22, s, ha="center", va="top", bbox=dict(fc="white", ec="none", pad=0.6), zorder=6)
    # предмет AB при d = 1,5F справа → изображение слева при f = 3F, увеличенное в 2 раза, перевёрнутое
    ax.annotate("", xy=(1.5 * F, 0.8), xytext=(1.5 * F, 0), arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=2.4, mutation_scale=18))
    ax.text(1.5 * F + 0.15, 0.85, "$B$", ha="left", va="center")
    ax.text(1.5 * F + 0.15, 0.2, "$A$", ha="left", va="center")
    # пунктир — лучи через оптический центр (как в оригинале)
    for k in (0.8 / (1.5 * F), -0.8 / (1.5 * F)):
        ax.plot([-6.4, 6.4], [-6.4 * k, 6.4 * k], color=MUTED, lw=1.1, ls=(0, (5, 4)), zorder=1)
    k = 0.8 / (1.5 * F)
    arrows = [(-3 * F, 0, -1.6, "1"), (-3 * F, 0, 1.6, "2"), (-0.5 * F, 0, 0.6, "3"), (-1.5 * F, 0, -0.8, "4")]
    for x, y0, y1, lab in arrows:
        ax.annotate("", xy=(x, y1), xytext=(x, y0), arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=2.4, mutation_scale=18))
        ax.text(x - 0.3 if lab in "12" else x, y1 / 2 if lab in "12" else (y1 + (0.2 if y1 > 0 else -0.2)),
                lab, ha="right" if lab in "12" else "center", va="center" if lab in "12" else ("bottom" if y1 > 0 else "top"),
                fontsize=FONT + 1, fontweight="bold")
    ax.set_xlim(-6.8, 6.8)
    ax.set_ylim(-2.5, 2.5)
    ax.set_aspect("equal")
    ax.axis("off")
    done(fig, "t13_lens_arrows_1234")

# №21: U(p) — 1 → 2 горизонталь, 2 → 3 на прямой через начало (продолжение к 0 пунктиром)
if want("t21_U_p_123"):
    fig, ax = plt.subplots(figsize=(4.8, 3.9))
    arr(ax, (0, 0), (4.6, 0))
    arr(ax, (0, 0), (0, 4.4))
    P1, P2, P3 = (0.45, 1.35), (1.9, 1.35), (3.8, 2.7)
    ax.plot([0, P2[0]], [0, P2[1]], color=MUTED, lw=1.3, ls=(0, (5, 4)), zorder=2)
    for a, b in ((P1, P2), (P2, P3)):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=ACCENT, lw=LW + 0.4, zorder=3)
        mid_arrow(ax, a, b)
    for p in (P1, P2, P3):
        ax.plot(*p, "o", color=ACCENT, ms=8, zorder=4)
    kw = dict(fontsize=FONT + 2, fontweight="bold", color=ACCENT)
    ax.text(P1[0], P1[1] - 0.2, "1", ha="center", va="top", **kw)
    ax.text(P2[0] + 0.05, P2[1] - 0.2, "2", ha="left", va="top", **kw)
    ax.text(P3[0], P3[1] + 0.2, "3", ha="center", va="bottom", **kw)
    ax.text(-0.15, -0.15, "0", ha="right", va="top")
    ax.text(4.6, -0.15, "$p$", ha="right", va="top", fontsize=FONT + 2)
    ax.text(-0.15, 4.4, "$U$", ha="right", va="top", fontsize=FONT + 2)
    ax.set_xlim(-0.6, 4.8)
    ax.set_ylim(-0.6, 4.5)
    ax.axis("off")
    done(fig, "t21_U_p_123")

# №22: ящик (две стенки и дно со штриховкой), стержень из левого верхнего угла в правый нижний, угол α с вертикалью; шар на нити
if want("t22_rod_box_ball"):
    fig, ax = plt.subplots(figsize=(4.0, 4.4))
    W, H = 3.0, 3.2
    alpha = math.atan(W / H)
    for x0, sgn in ((0, -1), (W, 1)):
        ax.plot([x0, x0], [0, H + 0.2], color=INK, lw=LW, zorder=3)
        for y in frange(0.15, H + 0.1, 0.25):
            ax.plot([x0, x0 + sgn * 0.22], [y, y + 0.18], color=INK, lw=1.1, zorder=2)
    ax.plot([-0.25, W + 0.25], [0, 0], color=INK, lw=LW, zorder=3)
    for x in frange(-0.2, W + 0.1, 0.25):
        ax.plot([x, x + 0.18], [0, -0.22], color=INK, lw=1.1, zorder=2)
    top, bot = (0, H), (W, 0)
    ax.plot([top[0], bot[0]], [top[1], bot[1]], color=INK, lw=LW + 1.2, solid_capstyle="round", zorder=4)
    from matplotlib.patches import Arc
    ax.add_patch(Arc(top, 1.0, 1.0, theta1=-90, theta2=-90 + math.degrees(alpha), color=INK, lw=1.3))
    ax.text(0.17, H - 0.62, "$\\alpha$", ha="left", va="top")
    t = 0.3  # точка подвеса: 0,3 длины от верхнего конца (≈ 1,4 м из 4 м)
    px, py = top[0] + (bot[0] - top[0]) * t * 1.18, top[1] + (bot[1] - top[1]) * t * 1.18
    ax.plot([px, px], [py, py - 0.55], color=INK, lw=1.3, zorder=3)
    ax.add_patch(Circle((px, py - 0.72), 0.17, fc=ACCENT, ec=INK, lw=1.3, zorder=5))
    ax.set_xlim(-0.45, W + 0.45)
    ax.set_ylim(-0.4, H + 0.3)
    ax.set_aspect("equal")
    ax.axis("off")
    done(fig, "t22_rod_box_ball")

# №24: горизонтальная пробирка (запаяна справа), столбик ртути внутри; ось вращения — вертикальный пунктир слева
if want("t24_tube_mercury_rotating"):
    fig, ax = plt.subplots(figsize=(7.0, 2.6))
    ax.plot([-1.2, -1.2], [-1.1, 1.1], color=MUTED, lw=1.4, ls=(0, (6, 4)), zorder=1)
    from matplotlib.patches import Arc
    r = 0.12
    for y in (0.42, -0.42):
        ax.plot([0, 6.0 - r], [y, y], color=INK, lw=LW, solid_capstyle="round", zorder=2)
    ax.plot([6.0, 6.0], [-0.42 + r, 0.42 - r], color=INK, lw=LW, zorder=2)
    ax.add_patch(Arc((6.0 - r, 0.42 - r), 2 * r, 2 * r, theta1=0, theta2=90, color=INK, lw=LW, zorder=2))
    ax.add_patch(Arc((6.0 - r, -0.42 + r), 2 * r, 2 * r, theta1=270, theta2=360, color=INK, lw=LW, zorder=2))
    ax.add_patch(FancyBboxPatch((2.15, -0.41), 0.95, 0.82, boxstyle="round,pad=0,rounding_size=0.06",
                                fc="#cbd5e1", ec=INK, lw=1.3, zorder=4))
    ax.text(-1.2, 1.15, "ось вращения", ha="center", va="bottom", fontsize=FONT - 2, color=MUTED)
    ax.text(2.62, -0.6, "ртуть", ha="center", va="top", fontsize=FONT - 2, color=MUTED)
    ax.set_xlim(-2.4, 6.3)
    ax.set_ylim(-1.2, 1.5)
    ax.set_aspect("equal")
    ax.axis("off")
    done(fig, "t24_tube_mercury_rotating")

# №25: прямая AB, S слева, линза в центре и её положение после поворота на α (пунктир), F по обе стороны
if want("t25_lens_rotated_S"):
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ax.plot([-4.3, 4.3], [0, 0], color=INK, lw=1.4, zorder=1)
    lens(ax, 0, 1.9)
    lens(ax, 0, 1.75, angle=-30, color=INK, dashed=True)
    from matplotlib.patches import Arc
    ax.add_patch(Arc((0, 0), 1.6, 1.6, theta1=90, theta2=120, color=INK, lw=1.3))
    ax.text(-0.2, 0.86, "$\\alpha$", ha="center", va="bottom", fontsize=FONT + 3)
    for x in (-1.4, 1.4):
        ax.plot([x, x], [-0.1, 0.1], color=INK, lw=1.4)
        ax.text(x, -0.18, "$F$", ha="center", va="top", fontsize=FONT + 2)
    ax.plot(-2.8, 0, "o", color=ACCENT, ms=8, zorder=5)
    ax.text(-2.8, 0.14, "$S$", ha="center", va="bottom", fontsize=FONT + 3, color=ACCENT)
    ax.text(-4.2, -0.18, "$A$", ha="center", va="top", fontsize=FONT + 3)
    ax.text(4.2, -0.18, "$B$", ha="center", va="top", fontsize=FONT + 3)
    ax.set_xlim(-4.5, 4.5)
    ax.set_ylim(-2.1, 2.1)
    ax.set_aspect("equal")
    ax.axis("off")
    done(fig, "t25_lens_rotated_S")

# к решению №25: до поворота S в 2F → изображение S′ в 2F; после поворота — S″ на той же прямой AB дальше
if want("t25_lens_rotated_rays"):
    F, d = 1.0, 2.0
    a = math.radians(30)
    fig, axs = plt.subplots(2, 1, figsize=(8.0, 6.6))
    for ax in axs:
        ax.plot([-2.6, 4.4], [0, 0], color=INK, lw=1.4, zorder=1)
        ax.plot(-d, 0, "o", color=ACCENT, ms=7, zorder=5)
        ax.text(-d, 0.12, "$S$", ha="center", va="bottom", fontsize=FONT + 1, color=ACCENT)
        ax.set_xlim(-2.7, 4.5)
        ax.set_ylim(-1.5, 1.5)
        ax.set_aspect("equal")
        ax.axis("off")
    # 1) без поворота: луч S → верх линзы → S′ (2F), луч по оси
    ax = axs[0]
    lens(ax, 0, 1.2)
    for x in (-F, F, 2 * F):
        ax.plot([x, x], [-0.08, 0.08], color=INK, lw=1.3)
    ax.text(F, -0.12, "$F$", ha="center", va="top")
    ax.text(2 * F, -0.12, "$S'$", ha="center", va="top", color=ACCENT, fontsize=FONT + 1)
    for y in (0.9, -0.9):
        ax.plot([-d, 0, 2 * F], [0, y, 0], color=ACCENT, lw=1.8, zorder=4)
        mid_arrow(ax, (-d, 0), (0, y), at=0.55, ms=18)
        mid_arrow(ax, (0, y), (2 * F, 0), at=0.5, ms=18)
    ax.text(-2.6, 1.2, "до поворота: $f = 2F$", ha="left", va="center", fontsize=FONT - 1, color=MUTED)
    # 2) после поворота: своя оптическая ось линзы (пунктир), изображение на AB при f″ = f′/cos α
    ax = axs[1]
    lens(ax, 0, 1.2, angle=-30)
    ux, uy = math.cos(a), math.sin(a)           # новая главная оптическая ось (перпендикуляр к линзе)
    ax.plot([-2.6 * ux, 4.0 * ux], [-2.6 * uy, 4.0 * uy], color=MUTED, lw=1.1, ls=(0, (5, 4)), zorder=1)
    dp = d * math.cos(a)                        # расстояние до линзы вдоль её оси
    fp = dp * F / (dp - F)
    x_img = fp / math.cos(a)                    # изображение лежит на прямой AB (луч через оптический центр не преломляется)
    for s in (1, -1):
        P = (-0.95 * s * math.sin(a), 0.95 * s * math.cos(a))  # точка на повёрнутой линзе
        ax.plot([-d, P[0], x_img], [0, P[1], 0], color=ACCENT, lw=1.8, zorder=4)
        mid_arrow(ax, (-d, 0), P, at=0.55, ms=18)
        mid_arrow(ax, P, (x_img, 0), at=0.5, ms=18)
    ax.plot([2 * F, 2 * F], [-0.08, 0.08], color=INK, lw=1.3)
    ax.text(2 * F, -0.12, "$S'$", ha="center", va="top", color=MUTED, fontsize=FONT + 1)
    ax.plot(x_img, 0, "o", color=ACCENT, ms=6, zorder=5)
    ax.text(x_img + 0.05, -0.12, "$S''$", ha="left", va="top", color=ACCENT, fontsize=FONT + 1)
    ax.annotate("", xy=(x_img, -0.62), xytext=(2 * F, -0.62),
                arrowprops=dict(arrowstyle="<|-|>", color=MUTED, lw=1.2, mutation_scale=12, shrinkA=0, shrinkB=0))
    ax.text((x_img + 2 * F) / 2, -0.7, "$\\Delta f$", ha="center", va="top", color=MUTED)
    ax.text(-2.6, 1.2, "после поворота на $\\alpha$", ha="left", va="center", fontsize=FONT - 1, color=MUTED)
    done(fig, "t25_lens_rotated_rays")

# №26: груз на пружине, подвешенной к потолку
if want("t26_spring_hanging_block"):
    fig, ax = plt.subplots(figsize=(2.6, 3.6))
    ax.plot([-0.9, 0.9], [3.0, 3.0], color=INK, lw=LW, zorder=3)
    for x in frange(-0.85, 0.8, 0.2):
        ax.plot([x, x + 0.16], [3.0, 3.2], color=INK, lw=1.1)
    ax.plot([0, 0], [3.0, 2.8], color=INK, lw=1.6)
    n, amp, top, bot = 8, 0.16, 2.8, 1.15
    ys = [top - (top - bot) * i / (2 * n) for i in range(2 * n + 1)]
    xs = [0 if i in (0, 2 * n) else (amp if i % 2 else -amp) for i in range(2 * n + 1)]
    ax.plot(xs, ys, color=INK, lw=1.6, zorder=3)
    ax.plot([0, 0], [bot, 0.95], color=INK, lw=1.6)
    ax.add_patch(FancyBboxPatch((-0.35, 0.25), 0.7, 0.7, boxstyle="round,pad=0,rounding_size=0.06",
                                fc=ACCENT, ec=INK, lw=1.4, zorder=4))
    ax.set_xlim(-1.1, 1.1)
    ax.set_ylim(0.0, 3.4)
    ax.set_aspect("equal")
    ax.axis("off")
    done(fig, "t26_spring_hanging_block")

# №19: вольтметр (как на фото оригинала): клеммы «−» и «3 В», стрелка на 1,7 В по нижней шкале (по верхней — 3,4)
if want("t19_voltmeter_photo_1_7"):
    from style import dial_meter
    fig, _ = dial_meter(scales=[(-2, 6, 2, 10), (-1, 3, 1, 10)], needle_value=1.7, scale_index=1,
                        letter="V", terminals=["−", "3 В", "6 В"], connected=["−", "3 В"])
    done(fig, "t19_voltmeter_photo_1_7")
