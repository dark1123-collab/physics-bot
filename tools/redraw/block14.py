"""Блок 14: картинки досрочного варианта ЕГЭ 2026 (Центр) — новые задачи №2, 12, 21, 25 и рисунки к решениям.

Расположение, сетки и подписи — как в оригиналах (inbox/«вар 2026 досрок центр»), стиль — наш.
Результат — tools/redraw/preview/ (имена как в images/).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon  # noqa: E402

from style import ACCENT, FONT, GRID, INK, LW, MUTED, save  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "preview")
ONLY = set(sys.argv[1:])


def want(name):
    return not ONLY or name in ONLY


def done(fig, name):
    save(fig, os.path.join(OUT, name + ".png"))


def arr(ax, p0, p1, color=INK, lw=1.6, ms=16, z=5):
    ax.annotate("", xy=p1, xytext=p0, zorder=z,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, mutation_scale=ms, shrinkA=0, shrinkB=0))


def mid_arrow(ax, p0, p1, color=ACCENT, at=0.55, ms=28):
    """Стрелка направления посередине отрезка p0 → p1."""
    x = p0[0] + (p1[0] - p0[0]) * at
    y = p0[1] + (p1[1] - p0[1]) * at
    dx, dy = (p1[0] - p0[0]) * 0.001, (p1[1] - p0[1]) * 0.001
    ax.annotate("", xy=(x + dx, y + dy), xytext=(x - dx, y - dy), zorder=6,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=0, mutation_scale=ms, shrinkA=0, shrinkB=0))


def grid(ax, xs, ys):
    for x in xs:
        ax.plot([x, x], [ys[0], ys[-1]], color=GRID, lw=1, zorder=0)
    for y in ys:
        ax.plot([xs[0], xs[-1]], [y, y], color=GRID, lw=1, zorder=0)


def frange(a, b, s):
    out, v = [], a
    while v <= b + 1e-9:
        out.append(round(v, 6))
        v += s
    return out


# №2: F(x) пружины — прямая из нуля до (3 см; 22,5 Н), сетка 0,5 см × 4,5 Н
if want("t2_spring_F_x_22_5"):
    fig, ax = plt.subplots(figsize=(5.2, 4.4))
    grid(ax, frange(0, 3, 0.5), frange(0, 27, 4.5))
    ax.plot([0, 3], [0, 22.5], color=ACCENT, lw=LW + 0.6, solid_capstyle="round", zorder=3)
    arr(ax, (0, 0), (4.0, 0))
    arr(ax, (0, 0), (0, 30.5))
    for x in frange(0.5, 3, 0.5):
        ax.plot([x, x], [-0.5, 0.5], color=INK, lw=1.4, zorder=2)
    for y in frange(4.5, 27, 4.5):
        ax.plot([-0.05, 0.05], [y, y], color=INK, lw=1.4, zorder=2)
    for x in (1, 2, 3):
        ax.text(x, -1.3, str(x), ha="center", va="top")
    ax.text(-0.08, -1.3, "0", ha="right", va="top")
    ax.text(-0.08, 22.5, "22,5", ha="right", va="center")
    ax.text(4.0, -1.3, "$x$, см", ha="right", va="top")
    ax.text(0.08, 30.5, "$F$, Н", ha="left", va="top")
    ax.set_xlim(-0.55, 4.1)
    ax.set_ylim(-4, 31)
    ax.axis("off")
    done(fig, "t2_spring_F_x_22_5")

# №12: I(t), мА — ломаная (0;−2) (1;3) (2;3) (3;2) (4;0), сетка 0,5 с × 1 мА
if want("t12_I_t_2mH"):
    fig, ax = plt.subplots(figsize=(5.8, 4.6))
    grid(ax, frange(0, 4.5, 0.5), frange(-3, 5, 1))
    ax.plot([0, 1, 2, 3, 4], [-2, 3, 3, 2, 0], color=ACCENT, lw=LW + 0.6, solid_joinstyle="round",
            solid_capstyle="round", zorder=3)
    arr(ax, (0, 0), (5.0, 0))
    arr(ax, (0, -3), (0, 6.0))
    for x in (1, 2, 3, 4):
        ax.text(x, -0.25, str(x), ha="center", va="top", bbox=dict(fc="white", ec="none", pad=1.0), zorder=4)
    for y in (-2, 2, 4):
        ax.text(-0.12, y, str(y).replace("-", "−"), ha="right", va="center")
    ax.text(-0.12, 0, "0", ha="right", va="center")
    ax.text(5.0, -0.25, "$t$, с", ha="right", va="top")
    ax.text(0.1, 6.0, "$I$, мА", ha="left", va="top")
    ax.set_xlim(-0.6, 5.1)
    ax.set_ylim(-3.3, 6.1)
    ax.axis("off")
    done(fig, "t12_I_t_2mH")


def cycle(ax, pts, curve23=None):
    """Цикл 1 → 2 → 3 → 1 с точками, подписями и стрелками; curve23 — точки кривой 2→3 (если не отрезок)."""
    P1, P2, P3 = pts
    segs = [(P1, P2), (P2, P3), (P3, P1)]
    for k, (a, b) in enumerate(segs):
        if k == 1 and curve23 is not None:
            xs, ys = zip(*curve23)
            ax.plot(xs, ys, color=ACCENT, lw=LW + 0.4, zorder=3)
            i = len(curve23) // 2
            mid_arrow(ax, curve23[i - 1], curve23[i + 1], at=0.5)
        else:
            ax.plot([a[0], b[0]], [a[1], b[1]], color=ACCENT, lw=LW + 0.4, zorder=3, solid_capstyle="round")
            mid_arrow(ax, a, b)
    for p in pts:
        ax.plot(*p, "o", color=ACCENT, ms=8, zorder=4)


# №21: V(T) — 1 (2; 3), 2 (4; 3), 3 (4; 6) в клетках; 3–1 на прямой через начало координат
if want("t21_VT_cycle_123"):
    fig, ax = plt.subplots(figsize=(3.9, 5.0))
    grid(ax, frange(0, 5, 1), frange(0, 7, 1))
    ax.plot([0, 2], [0, 3], color=MUTED, lw=1.3, ls=(0, (5, 4)), zorder=2)
    cycle(ax, [(2, 3), (4, 3), (4, 6)])
    arr(ax, (0, 0), (6.1, 0))
    arr(ax, (0, 0), (0, 8.1))
    kw = dict(fontsize=FONT + 3, fontweight="bold", color=ACCENT, zorder=7)
    ax.text(1.75, 3.35, "1", ha="right", va="bottom", **kw)
    ax.text(4.25, 2.75, "2", ha="left", va="top", **kw)
    ax.text(3.75, 6.25, "3", ha="right", va="bottom", **kw)
    ax.text(-0.2, -0.2, "0", ha="right", va="top")
    ax.text(6.1, -0.25, "$T$", ha="right", va="top", fontsize=FONT + 3)
    ax.text(-0.2, 8.1, "$V$", ha="right", va="top", fontsize=FONT + 3)
    ax.set_xlim(-0.8, 6.3)
    ax.set_ylim(-0.9, 8.3)
    ax.set_aspect("equal")
    ax.axis("off")
    done(fig, "t21_VT_cycle_123")

# к решению №21: тот же цикл в p–V — 1 (3; 2), 2 (3; 4), 3 (6; 2), 2–3 — изотерма pV = 12
if want("t21_VT_cycle_123_pV"):
    fig, ax = plt.subplots(figsize=(5.4, 4.2))
    grid(ax, frange(0, 6, 1), frange(0, 4, 1))
    curve = [(3 + 3 * i / 60, 12 / (3 + 3 * i / 60)) for i in range(61)]
    for a, b in (((0, 4), (3, 4)), ((0, 2), (3, 2)), ((3, 0), (3, 2)), ((6, 0), (6, 2))):
        ax.plot(*zip(a, b), color=MUTED, lw=1.3, ls=(0, (5, 4)), zorder=2)
    cycle(ax, [(3, 2), (3, 4), (6, 2)], curve23=curve)
    arr(ax, (0, 0), (7.1, 0))
    arr(ax, (0, 0), (0, 5.1))
    kw = dict(fontsize=FONT + 3, fontweight="bold", color=ACCENT, zorder=7)
    ax.text(2.8, 1.8, "1", ha="right", va="top", **kw)
    ax.text(3.0, 4.2, "2", ha="center", va="bottom", **kw)
    ax.text(6.2, 2.0, "3", ha="left", va="center", **kw)
    ax.text(-0.15, 4, "$2p_0$", ha="right", va="center")
    ax.text(-0.15, 2, "$p_0$", ha="right", va="center")
    ax.text(3, -0.2, "$3V_0$", ha="center", va="top")
    ax.text(6, -0.2, "$6V_0$", ha="center", va="top")
    ax.text(-0.15, -0.2, "0", ha="right", va="top")
    ax.text(7.1, -0.25, "$V$", ha="right", va="top", fontsize=FONT + 3)
    ax.text(-0.2, 5.1, "$p$", ha="right", va="top", fontsize=FONT + 3)
    ax.set_xlim(-1.0, 7.3)
    ax.set_ylim(-0.9, 5.3)
    ax.set_aspect("equal")
    ax.axis("off")
    done(fig, "t21_VT_cycle_123_pV")


def ceiling(ax, x0, x1, y, step=0.22):
    ax.plot([x0, x1], [y, y], color=INK, lw=LW, zorder=2)
    x = x0
    while x < x1 - 1e-9:
        ax.plot([x, x + 0.18], [y, y + 0.18], color=INK, lw=1.2, zorder=1)
        x += step


def force(ax, p, d, label, lx, ly, ha="left"):
    arr(ax, p, (p[0] + d[0], p[1] + d[1]), color=ACCENT, lw=2.4, ms=20, z=6)
    ax.text(p[0] + d[0] + lx, p[1] + d[1] + ly, label, ha=ha, va="center", fontsize=FONT + 2, zorder=7)


# к решению (проводник на двух нитях): 1 — тока нет (T₁, T₁, mg); 2 — ток есть (T₂, T₂, F_A вверх, mg)
if want("t25_rod_threads_forces"):
    fig, ax = plt.subplots(figsize=(8.6, 4.2))
    arr(ax, (-0.6, -1.6), (-0.6, 2.9), lw=1.4)
    ax.text(-0.45, 2.85, "$y$", ha="left", va="top", fontsize=FONT + 2)
    for k, (x0, T, lab) in enumerate(((0.3, 1.3, "T_1"), (5.3, 0.65, "T_2"))):
        x1 = x0 + 3.6
        ceiling(ax, x0 - 0.3, x1 + 0.3, 2.6)
        for x in (x0, x1):
            ax.plot([x, x], [0, 2.6], color=INK, lw=1.6, zorder=2)
        ax.plot([x0, x1], [0, 0], color=INK, lw=LW + 2.2, solid_capstyle="round", zorder=3)
        xm = (x0 + x1) / 2
        force(ax, (x0, 0), (0, T), f"$\\vec{{{lab}}}$", -0.1, -0.1, ha="right")
        force(ax, (x1, 0), (0, T), f"$\\vec{{{lab}}}$", 0.1, -0.1)
        force(ax, (xm, 0), (0, -1.3), r"$m\vec{g}$", 0.12, 0.25)
        if k == 1:
            force(ax, (xm, 0), (0, 0.65), r"$\vec{F}_A$", 0.12, 0.05)
        ax.text(xm, -2.05, str(k + 1), ha="center", va="center", color="white", fontsize=FONT - 1,
                fontweight="bold", bbox=dict(boxstyle="circle,pad=0.3", fc=INK, ec=INK))
    ax.set_xlim(-1.0, 9.5)
    ax.set_ylim(-2.5, 3.0)
    ax.set_aspect("equal")
    ax.axis("off")
    done(fig, "t25_rod_threads_forces")

# к решению (рассеивающая линза D = −5 дптр, источник в 2F, оправа r, экран на L = 2|F|)
if want("t25_diverging_lens_spot"):
    F, r, ky = 20.0, 2.0, 1.8          # см; ky — растяжение по вертикали для наглядности

    def Y(v):
        return v * ky

    fig, ax = plt.subplots(figsize=(9.2, 5.6))
    ax.plot([-46, 46], [0, 0], color=INK, lw=1.4, zorder=1)                       # главная оптическая ось
    # линза (рассеивающая: стрелки внутрь)
    ax.plot([0, 0], [Y(-4.2), Y(4.2)], color=INK, lw=LW, zorder=3)
    for s in (1, -1):
        ax.add_patch(Polygon([(0, Y(4.2 * s) - s * 0.9), (-0.9, Y(4.2 * s) + s * 0.25), (0.9, Y(4.2 * s) + s * 0.25)],
                             closed=True, fc=INK, ec=INK, zorder=3))
    # фокальная плоскость слева, экран справа
    ax.plot([-F, -F], [Y(-6.5), Y(4.5)], color=MUTED, lw=1.2, ls=(0, (5, 4)), zorder=1)
    ax.plot([40, 40], [Y(-6.5), Y(10.2)], color=INK, lw=LW, zorder=3)
    y = Y(-6.5)
    while y < Y(10.2) - 0.3:
        ax.plot([40, 41.1], [y, y + 1.1], color=INK, lw=1.1, zorder=2)
        y += 0.9
    S, A, M, E = (-2 * F, 0), (0, r), (-F, -r / 2), (-2 * F / 3, 0)
    B = (40, 4 * r)
    k = (A[1] - S[1]) / (A[0] - S[0])
    K = (-45, -45 * k)
    # лучи: S → A → B (продолжение назад — через M и E), K → O → экран
    ax.plot([S[0], A[0]], [Y(S[1]), Y(A[1])], color=ACCENT, lw=LW, zorder=4)
    ax.plot([A[0], B[0]], [Y(A[1]), Y(B[1])], color=ACCENT, lw=LW, zorder=4)
    ax.plot([M[0], A[0]], [Y(M[1]), Y(A[1])], color=ACCENT, lw=1.4, ls=(0, (5, 4)), zorder=4)
    ax.plot([K[0], 40], [Y(K[1]), Y(40 * k)], color=ACCENT, lw=LW, zorder=4)
    for a, b, t in ((S, A, 0.6), (A, B, 0.6), (K, (0, 0), 0.25), ((0, 0), (40, 40 * k), 0.6)):
        mid_arrow(ax, (a[0], Y(a[1])), (b[0], Y(b[1])), at=t)
    for p in (S, M, E):
        ax.plot(p[0], Y(p[1]), "o", color=ACCENT, ms=6, zorder=5)
    for x in (-F, F):
        ax.plot(x, 0, "o", color=INK, ms=4, zorder=5)
    kw = dict(fontsize=FONT + 1)
    ax.text(-40, Y(0.7), "$S$", ha="center", va="bottom", **kw)
    ax.text(-40, Y(-0.6), "$2F$", ha="center", va="top", fontsize=FONT - 1, color=MUTED)
    ax.text(-F - 0.6, Y(-0.25), "$F$", ha="right", va="top", fontsize=FONT - 1, color=MUTED)
    ax.text(F, Y(-0.6), "$F$", ha="center", va="top", fontsize=FONT - 1, color=MUTED)
    ax.text(38.6, Y(-0.6), "$2F$", ha="right", va="top", fontsize=FONT - 1, color=MUTED)
    ax.text(38.6, Y(0.2), "$C$", ha="right", va="bottom", **kw)
    ax.text(E[0], Y(0.25), "$E$", ha="center", va="bottom", **kw)
    ax.text(M[0] + 0.8, Y(M[1] - 0.5), "$M$", ha="left", va="top", **kw)
    ax.text(K[0] + 1, Y(K[1] - 0.6), "$K$", ha="left", va="top", **kw)
    ax.text(-0.8, Y(r + 0.3), "$A$", ha="right", va="bottom", **kw)
    ax.text(0.6, Y(-0.25), "$O$", ha="left", va="top", **kw)
    ax.text(39.4, Y(B[1] + 0.3), "$B$", ha="right", va="bottom", **kw)
    # размеры: 2r на линзе, D/2 у экрана, L под осью
    ax.plot([0, 5.2], [Y(r), Y(r)], color=MUTED, lw=1.0, ls=(0, (4, 3)), zorder=1)
    ax.plot([0, 5.2], [Y(-r), Y(-r)], color=MUTED, lw=1.0, ls=(0, (4, 3)), zorder=1)
    ax.annotate("", xy=(4.6, Y(r)), xytext=(4.6, Y(-r)),
                arrowprops=dict(arrowstyle="<|-|>", color=MUTED, lw=1.2, mutation_scale=12, shrinkA=0, shrinkB=0))
    ax.text(5.3, Y(-1.0), "$2r$", ha="left", va="center", fontsize=FONT - 1, color=MUTED)
    ax.plot([40, 45.5], [Y(B[1]), Y(B[1])], color=MUTED, lw=1.0, ls=(0, (4, 3)), zorder=1)
    ax.annotate("", xy=(44.5, Y(B[1])), xytext=(44.5, 0),
                arrowprops=dict(arrowstyle="<|-|>", color=MUTED, lw=1.2, mutation_scale=12, shrinkA=0, shrinkB=0))
    ax.text(45.3, Y(B[1] / 2), "$\\dfrac{D}{2}$", ha="left", va="center", fontsize=FONT, color=MUTED)
    ax.annotate("", xy=(40, Y(-5.6)), xytext=(0, Y(-5.6)),
                arrowprops=dict(arrowstyle="<|-|>", color=MUTED, lw=1.2, mutation_scale=12, shrinkA=0, shrinkB=0))
    ax.plot([0, 0], [Y(-4.6), Y(-6.0)], color=MUTED, lw=1.0, zorder=1)
    ax.text(20, Y(-5.0), "$L$", ha="center", va="bottom", fontsize=FONT, color=MUTED)
    ax.set_xlim(-47, 50)
    ax.set_ylim(Y(-7), Y(10.6))
    ax.axis("off")
    done(fig, "t25_diverging_lens_spot")
