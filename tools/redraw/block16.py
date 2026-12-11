"""Блок 16: картинки пробника СтатГрад 14.10.2026 (вариант 1) — задачи только для «Пробника».

Расположение, сетки и подписи — как в оригиналах (inbox/«Пробный вариант ЕГЭ 2027 от Статград Вариант № 1»), стиль — наш.
Результат — tools/redraw/preview/ (имена как в images/).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Arc, Circle, FancyBboxPatch, Polygon, Rectangle  # noqa: E402

from kit import arrow, battery, cap, dot, finish, resistor, wire  # noqa: E402
from style import ACCENT, FILL, FONT, INK, LW, MUTED, Plot, canvas, hatch  # noqa: E402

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


# №1: x(t) — (0;−15) (4;10) (10;10) (14;−5), сетка 2 с × 5 м
if want("sg1_x_t"):
    p = Plot((0, 14), (-15, 10), size=(6.2, 5.0), grid_x=rng(0, 14, 2), grid_y=rng(-15, 10, 5), aspect="auto")
    p.axes("t, с", "x, м", origin="0", yneg=-15)
    p.xticks([4, 8, 12])
    p.yticks([-15, -10, -5, 5, 10], ["−15", "−10", "−5", "5", "10"])
    p.line([(0, -15), (4, 10), (10, 10), (14, -5)])
    p.finish(out("sg1_x_t"))

# №5: доска AB на столе, конец B поднимают (поворот вокруг A), брусок на доске
if want("sg1_board_AB"):
    fig, ax = canvas((7.0, 2.9))
    hatch(ax, -0.6, 7.2, 0)
    a = math.radians(20)
    L = 6.6
    A = (0.0, 0.0)
    B = (L * math.cos(a), L * math.sin(a))
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    t = 0.16
    board = [(A[0], A[1]), (B[0], B[1]), (B[0] + nx * t, B[1] + ny * t), (A[0] + nx * t, A[1] + ny * t)]
    ax.add_patch(Polygon(board, closed=True, fc="#e5e7eb", ec=INK, lw=LW, zorder=3))
    s0, w, h = 3.3, 1.2, 0.5
    bx, by = A[0] + ux * s0 + nx * t, A[1] + uy * s0 + ny * t
    blk = [(bx, by), (bx + ux * w, by + uy * w), (bx + ux * w + nx * h, by + uy * w + ny * h), (bx + nx * h, by + ny * h)]
    ax.add_patch(Polygon(blk, closed=True, fc=FILL, ec=INK, lw=LW, zorder=4))
    dot(ax, *A, r=0.08)
    dot(ax, *B, r=0.08)
    ax.plot([B[0], B[0]], [0, B[1]], color=MUTED, lw=1.3, ls=(0, (5, 4)), zorder=1)
    ax.text(A[0] - 0.05, -0.2, "A", ha="center", va="top", fontsize=FONT + 1, style="italic",
            bbox=dict(fc="white", ec="none", pad=0.5))
    ax.text(B[0] + 0.2, B[1] + 0.05, "B", ha="left", va="center", fontsize=FONT + 1, style="italic")
    ax.add_patch(Arc(A, 1.4, 1.4, theta1=-25, theta2=75, color=INK, lw=1.5, zorder=5))
    th = math.radians(75)
    arrow(ax, (0.7 * math.cos(th) + 0.06, 0.7 * math.sin(th) - 0.04), (0.7 * math.cos(th) - 0.02, 0.7 * math.sin(th) + 0.01),
          lw=0, ms=16)
    ax.set_xlim(-0.9, 7.5)
    ax.set_ylim(-0.7, 2.9)
    finish(fig, ax, "sg1_board_AB")

# №8: p–V, процессы 1→2 и 3→4; сетка 6 × 4
if want("sg1_pV_12_34"):
    p = Plot((0, 6), (0, 4), size=(6.0, 4.4), grid_x=rng(0, 6, 1), grid_y=rng(0, 4, 1), aspect="auto")
    p.axes("V", "p")
    p.line([(1, 1), (5, 3)])
    p.line([(1, 4), (4, 4)])
    p.arrow_mid((1, 1), (5, 3))
    p.arrow_mid((1, 4), (4, 4))
    p.point(1, 1, "1", dx=0.1, dy=-0.12, va="top")
    p.point(5, 3, "2", dx=0.12, dy=-0.05, va="top")
    p.point(1, 4, "3", dx=-0.12, dy=-0.1, ha="right", va="top")
    p.point(4, 4, "4", dx=0.1, dy=-0.1, va="top")
    p.finish(out("sg1_pV_12_34"))

# №10: графики А (V–T, 1→2 по прямой через начало координат) и Б (p–V, 3→4 по гиперболе)
if want("sg1_graphs_A_B"):
    fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.9))
    for ax, letter in zip(axs, "АБ"):
        ax.axis("off")
        ax.set_aspect("equal")
        for v in range(4):
            ax.plot([v, v], [0, 3], color="#cbd5e1", lw=1, zorder=0)
            ax.plot([0, 3], [v, v], color="#cbd5e1", lw=1, zorder=0)
        ax.annotate("", xy=(3.6, 0), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=16))
        ax.annotate("", xy=(0, 3.6), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=16))
        ax.text(-0.15, -0.15, "0", ha="right", va="top", fontsize=FONT - 1)
        ax.add_patch(Circle((-0.9, 3.35), 0.28, fc=INK, ec=INK))
        ax.text(-0.9, 3.35, letter, ha="center", va="center", color="white", fontsize=FONT - 1, weight="bold")
        ax.set_xlim(-1.3, 4.0)
        ax.set_ylim(-0.6, 3.9)
    ax = axs[0]
    ax.text(3.6, 0.1, "$T$", ha="center", va="bottom")
    ax.text(0.15, 3.6, "$V$", ha="left", va="center")
    ax.plot([0, 1], [0, 1], color=MUTED, lw=1.2, ls=(0, (4, 4)))
    ax.plot([1, 3], [1, 3], color=ACCENT, lw=LW + 0.6, solid_capstyle="round", zorder=3)
    ax.annotate("", xy=(2.13, 2.13), xytext=(2.1, 2.1), arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=0, mutation_scale=22))
    for (x, y), s in (((1, 1), "1"), ((3, 3), "2")):
        ax.plot(x, y, "o", color=ACCENT, ms=7, zorder=5)
        ax.text(x - 0.12, y + 0.08, s, ha="right", va="bottom", weight="bold", color=ACCENT)
    ax = axs[1]
    ax.text(3.6, 0.1, "$V$", ha="center", va="bottom")
    ax.text(0.15, 3.6, "$p$", ha="left", va="center")
    xs = [3 - 2.25 * i / 200 for i in range(201)]          # от 3 (V = 3, p = 0,75) к 4 (V = 0,75, p = 3)
    ax.plot(xs, [2.25 / x for x in xs], color=ACCENT, lw=LW + 0.6, solid_capstyle="round", zorder=3)
    ax.annotate("", xy=(1.0, 2.25), xytext=(1.03, 2.18), arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=0, mutation_scale=22))
    for (x, y), s, ha in (((0.75, 3), "4", "left"), ((3, 0.75), "3", "left")):
        ax.plot(x, y, "o", color=ACCENT, ms=7, zorder=5)
        ax.text(x + 0.12, y + 0.08, s, ha=ha, va="bottom", weight="bold", color=ACCENT)
    fig.subplots_adjust(wspace=0.15)
    from style import save
    save(fig, out("sg1_graphs_A_B"))

# №14: источник ℰ, r сверху; конденсатор C посередине; снизу резистор R через ключ K справа
if want("sg1_circuit_C_R_K"):
    fig, ax = canvas((4.4, 4.6))
    xl, xr, yt, ym, yb = 0, 3.2, 3.2, 1.6, 0
    wire(ax, (xl, yt), (1.51, yt))
    wire(ax, (1.69, yt), (xr, yt))
    battery(ax, 1.6, yt, plus="left")
    ax.text(1.6, yt + 0.5, "ℰ, $r$", ha="center", va="bottom", fontsize=FONT + 1)
    wire(ax, (xl, yt), (xl, yb))
    wire(ax, (xr, yt), (xr, ym))
    wire(ax, (xl, ym), (1.5, ym))
    wire(ax, (1.7, ym), (xr, ym))
    cap(ax, 1.6, ym)
    ax.text(1.95, ym + 0.35, "$C$", ha="left", va="bottom", fontsize=FONT + 1)
    dot(ax, xl, ym)
    dot(ax, xr, ym)
    # ключ K (разомкнут) на правой стороне
    wire(ax, (xr, ym), (xr, ym - 0.45))
    dot(ax, xr, ym - 0.45, r=0.06)
    wire(ax, (xr, ym - 0.45), (xr + 0.35, ym - 1.05))
    dot(ax, xr, ym - 1.1, r=0.06)
    wire(ax, (xr, ym - 1.1), (xr, yb))
    ax.text(xr - 0.2, ym - 0.75, "$K$", ha="right", va="center", fontsize=FONT + 1)
    wire(ax, (xl, yb), (1.05, yb))
    wire(ax, (2.15, yb), (xr, yb))
    resistor(ax, 1.6, yb, fc="#e5e7eb")
    ax.text(1.6, yb - 0.35, "$R$", ha="center", va="top", fontsize=FONT + 1)
    finish(fig, ax, "sg1_circuit_C_R_K")

# №19: психрометр — «сухой» термометр (23 °C) и «влажный» (16 °C) в ткани, опущенной в стакан с водой
if want("sg1_psychrometer"):
    fig, ax = canvas((4.9, 8.2))
    lo, hi = -10, 30
    sy = 6.0 / (hi - lo)
    Y = lambda v: (v - lo) * sy  # noqa: E731
    for cx, val, wet in ((0, 23, False), (3.0, 16, True)):
        ax.add_patch(FancyBboxPatch((cx - 1.55, -1.5), 2.6, 8.6, boxstyle="round,pad=0,rounding_size=0.25",
                                    fc="#f8fafc", ec=INK, lw=LW))
        ax.add_patch(Rectangle((cx - 0.08, -0.9), 0.16, Y(val) + 0.9, fc=ACCENT, ec="none", zorder=3))
        ax.add_patch(Rectangle((cx - 0.08, -0.9), 0.16, Y(hi) + 1.5, fc="none", ec=INK, lw=1.0, zorder=3))
        ax.add_patch(Circle((cx, -1.05), 0.27, fc=ACCENT, ec=INK, lw=1.3, zorder=4))
        for v in range(lo, hi + 1):
            L = 0.38 if v % 10 == 0 else (0.27 if v % 5 == 0 else 0.16)
            lw = 1.4 if v % 10 == 0 else 0.8
            ax.plot([cx + 0.16, cx + 0.16 + L], [Y(v), Y(v)], color=INK, lw=lw, zorder=2)
            ax.plot([cx - 0.16, cx - 0.16 - L], [Y(v), Y(v)], color=INK, lw=lw, zorder=2)
            if v % 10 == 0:
                ax.text(cx - 0.62, Y(v), str(v).replace("-", "−"), ha="right", va="center", fontsize=FONT - 3)
        ax.text(cx - 0.62, Y(hi) + 0.5, "°C", ha="right", va="center", fontsize=FONT - 3)
        if wet:
            cloth = [(cx - 0.3, -0.75), (cx + 0.3, -0.75), (cx + 0.34, -1.4), (cx + 0.15, -2.2), (cx + 0.2, -3.2),
                     (cx - 0.05, -3.2), (cx - 0.12, -2.2), (cx - 0.34, -1.4)]
            ax.add_patch(Polygon(cloth, closed=True, fc="#e5e7eb", ec=INK, lw=1.3, zorder=5))
            gx0, gx1, gy0, gy1 = cx - 0.95, cx + 0.95, -4.3, -2.0
            ax.add_patch(Rectangle((gx0, gy0), gx1 - gx0, 1.75, fc=FILL, ec="none", zorder=1))
            ax.plot([gx0, gx0, gx1, gx1], [gy1, gy0, gy0, gy1], color=INK, lw=LW, zorder=6)
    ax.set_xlim(-1.8, 4.3)
    ax.set_ylim(-4.6, 7.4)
    finish(fig, ax, "sg1_psychrometer")

# №21: цикл 1–2–3–4 в координатах V–T: 1 (2T₀; 2V₀), 2 (3T₀; 2V₀), 3 (6T₀; 4V₀), 4 (4T₀; 4V₀)
if want("sg1_VT_cycle"):
    p = Plot((0, 7), (0, 5), size=(6.8, 4.8), grid_x=rng(0, 7, 1), grid_y=rng(0, 5, 1), aspect="auto")
    p.axes("T", "V")
    p.xticks([1, 2, 3, 4, 5, 6], ["T₀", "2T₀", "3T₀", "4T₀", "5T₀", "6T₀"])
    p.yticks([1, 2, 3, 4], ["V₀", "2V₀", "3V₀", "4V₀"])
    p.line([(0, 0), (2, 2)], color=MUTED, lw=1.2, dashed=True, zorder=2)
    p.line([(0, 0), (3, 2)], color=MUTED, lw=1.2, dashed=True, zorder=2)
    p.line([(2, 2), (3, 2), (6, 4), (4, 4), (2, 2)])
    p.point(2, 2, "1", dx=-0.12, dy=0.1, ha="right")
    p.point(3, 2, "2", dx=0.1, dy=-0.12, va="top")
    p.point(6, 4, "3", dx=0.1, dy=0.08)
    p.point(4, 4, "4", dx=-0.1, dy=0.1, ha="right")
    p.finish(out("sg1_VT_cycle"))
