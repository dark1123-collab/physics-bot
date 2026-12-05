"""Блок 8 (часть a): ОГЭ №5–6 — графики, векторы, линейки, мензурки. Результат — tools/redraw/preview/."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import (ACCENT, FILL, INK, LW, METAL, MUTED, OIL, WATER, Arc, Circle, Polygon,  # noqa: E402
                 Rectangle, arrow, canvas, dim, dot, finish, hatch_line, out, txt, wire)
from style import GRID, Plot, badge, cells  # noqa: E402

DASH = (0, (4, 3))


def rng(a, b, s):
    n = round((b - a) / s)
    return [round(a + i * s, 6) for i in range(n + 1)]


def it(ax, x, y, s, ha="center", va="center", size=1, **kw):
    txt(ax, x, y, s, ha=ha, va=va, size=size, style="italic", **kw)


def dl(ax, p1, p2, color=MUTED, lw=1.1):
    wire(ax, p1, p2, color=color, lw=lw, ls=DASH)


def graph(name, pts, xgrid, ygrid, xlab, ylab, xlabel="t, с", ylabel="x, м", size=(6.4, 4.4), labels=None,
          yneg=None, grid=True, guides=(), line_to=None):
    p = Plot((xgrid[0], xgrid[-1]), (ygrid[0], ygrid[-1]), size=size, grid_x=xgrid if grid else (),
             grid_y=ygrid if grid else ())
    p.axes(xlabel, ylabel, yneg=yneg)
    p.xticks(xlab)
    p.yticks([y for y in ylab if y != 0])
    p.line(pts)
    for g in guides:
        p.guide(*g)
    if labels:
        for (x, y), lab in zip(pts, labels):
            if lab:
                p.point(x, y, lab[0], dx=lab[1], dy=lab[2], ha="center", va="center")
    p.finish(out(name))
    return p


# ───────────── графики x(t), v(t) ─────────────
D = 0.32
graph("graph28", [(0, 3), (2, 0), (5, 0), (6, 3), (8, 3)], rng(0, 8, 1), rng(0, 3, 1), rng(1, 8, 1), [1, 2, 3],
      labels=[("A", 0.3, -0.3), ("B", 0.1, D), ("C", -0.1, D), ("D", 0, D), ("E", 0, D)], size=(6.6, 4.0))
graph("graph24", [(0, -20), (1, 20), (4, 20), (6, -20)], rng(0, 6, 1), rng(-20, 20, 10), rng(1, 6, 1),
      [-20, -10, 10, 20], labels=[("A", 0.3, -3), ("B", 0, 3), ("C", 0, 3), ("D", 0.3, -3)], yneg=-20)
graph("graph26", [(0, -5), (1, 5), (4, 5), (6, -5), (8, 0)], rng(0, 8, 1), rng(-5, 5, 1), rng(1, 8, 1),
      [-5, 5], labels=[("A", 0.3, -0.8), ("B", 0.3, 0.8), ("C", 0, 0.8), ("D", 0.3, -0.8), ("E", -0.3, 0.8)],
      yneg=-5, size=(6.6, 4.6))
graph("graph27", [(0, 0), (1, 10), (4, 10), (6, 0), (8, 0)], rng(0, 8, 1), rng(0, 10, 2), rng(1, 8, 1),
      [2, 4, 6, 8, 10], ylabel="vₓ, м/с",
      labels=[None, ("A", 0.3, 0.8), ("B", 0, 0.8), ("C", 0, 0.8), ("D", -0.3, 0.8)])
graph("graph29", [(0, 0), (1, 10), (4, 10), (6, 0), (8, 0)], rng(0, 8, 1), rng(0, 10, 2), rng(1, 8, 1),
      [2, 4, 6, 8, 10], labels=[None, ("A", 0.3, 0.8), ("B", 0, 0.8), ("C", 0, 0.8), ("D", -0.3, 0.8)])

graph("graph37", [(0, 0), (6, 12)], rng(0, 8, 1), rng(0, 12, 2), [2, 4, 6, 8], [4, 8, 12], xlabel="x, см",
      ylabel="Fупр, Н", size=(5.6, 4.6))
graph("oge_imp_v05", [(0, 0.5), (4.6, 2.8)], rng(0, 5, 1), rng(0, 3, 0.5), [1, 2, 3, 4, 5], [1, 2, 3],
      ylabel="v, м/с", grid=False, guides=[(2, 1.5), (4, 2.5)], size=(5.4, 4.4))
graph("oge_en_v05_4", [(0, 0.5), (4.6, 2.8)], rng(0, 5, 1), rng(0, 3, 0.5), [1, 2, 3, 4, 5], [1, 2, 3],
      ylabel="v, м/с", grid=False, guides=[(1, 1), (2, 1.5), (4, 2.5)], size=(5.4, 4.4))
graph("oge_imp_v0", [(0, 0), (5, 5)], rng(0, 5, 1), rng(0, 5, 1), rng(1, 5, 1), rng(1, 5, 1), ylabel="v, м/с",
      size=(5, 4.6))
graph("oge_imp_v1", [(0, 1), (4.5, 5.5)], rng(0, 4, 1), rng(0, 5, 1), rng(1, 4, 1), rng(1, 5, 1), ylabel="v, м/с",
      size=(4.6, 4.8))
graph("oge_en_v1_5", [(0, 1), (4.5, 5.5)], rng(0, 4, 1), rng(0, 5, 1), rng(1, 4, 1), rng(1, 5, 1),
      ylabel="v, м/с", size=(4.6, 4.8))
graph("oge_imp_v6", [(0, 6), (6, 18)], rng(0, 6, 2), rng(0, 18, 6), [2, 4, 6], [6, 12, 18], ylabel="v, м/с",
      size=(5, 4.4))
graph("oge_en_v10_2", [(0, 10), (5, 2)], rng(0, 5, 1), rng(0, 10, 2), rng(1, 5, 1), rng(2, 10, 2),
      ylabel="v, м/с", size=(5, 4.4))
graph("oge_en_Ek_h", [(0, 9), (5, 1.5)], rng(0, 5, 1), rng(0, 15, 3), rng(1, 5, 1), rng(3, 15, 3),
      xlabel="h, м", ylabel="Eₖ, Дж", size=(5, 4.6))
graph("o6_cyclists_distance", [(0, 27), (60, 0), (120, 27)], rng(0, 120, 60), rng(0, 27, 27), [60, 120], [27],
      xlabel="t, мин", ylabel="S, км", grid=False, guides=[(120, 27)], size=(7.0, 4.2))

# Fx(t): ступенька
p = Plot((0, 10), (0, 2), size=(6.6, 4.0))
p.axes("t, с", "Fₓ, Н")
p.xticks([5, 10])
p.yticks([2])
p.line([(0, 2), (5, 2)])
p.line([(5, 0), (10, 0)])
p.guide(5, 2, to_y=False)
p.finish(out("oge_imp_Fx"))

# Fтр(N): две прямые
p = Plot((0, 45), (0, 22.5), size=(5.6, 4.4), grid_x=rng(0, 40, 10), grid_y=rng(0, 20, 5))
p.axes("N, Н", "Fтр, Н")
p.xticks(rng(10, 40, 10))
p.yticks(rng(5, 20, 5))
p.line([(0, 0), (45, 22.5)])
p.line([(0, 0), (45, 11.25)], color=INK)
p.text(45.8, 22.5, "1", ha="left", va="center")
p.text(45.8, 11.25, "2", ha="left", va="center")
p.finish(out("graph38"))

# v(t) с пунктирной сеткой
p = Plot((0, 12), (0, 7), size=(6.4, 4.0))
for x in rng(1, 13, 1):
    p.ax.plot([x, x], [0, 7], color=GRID, lw=1, ls=(0, (1, 2)), zorder=0)
for y in rng(1, 7, 1):
    p.ax.plot([0, 13], [y, y], color=GRID, lw=1, ls=(0, (1, 2)), zorder=0)
p.axes("t, с", "v, м/с")
p.xticks(rng(2, 12, 2))
p.line([(0, 0), (2, 2), (4, 2), (5, 6), (11, 0)])
p.finish(out("o6_v_graph_accel"))

# Столбчатая диаграмма масс
p = Plot((0, 4), (0, 10), size=(4.4, 4.6), grid_y=rng(0, 10, 1))
p.axes("", "m, кг")
p.yticks(rng(1, 10, 1))
p.ax.add_patch(Rectangle((0.9, 0), 1.0, 3, fc=FILL, ec=ACCENT, lw=1.8, hatch="////", zorder=3))
p.ax.add_patch(Rectangle((1.9, 0), 1.0, 9, fc=ACCENT, ec=ACCENT, lw=1.8, zorder=3))
p.text(1.4, -0.35, "1", ha="center", va="top")
p.text(2.4, -0.35, "2", ha="center", va="top")
p.finish(out("o6_mass_bars"))

# Траектория велосипедиста A → B
p = Plot((0, 5.5), (0, 4), size=(5.6, 4.4), grid_x=rng(0.5, 5.5, 0.5), grid_y=rng(0.5, 4, 0.5), aspect="equal")
p.axes("x, км", "y, км")
p.xticks(rng(1, 5, 1))
p.yticks(rng(1, 4, 1))
import numpy as np  # noqa: E402

P = [(1, 0.5), (1.5, 1.15), (2.2, 1.55), (3.0, 2.1), (3.6, 2.85), (4.15, 3.12), (4.55, 2.98), (5, 3.5)]
tt = np.linspace(0, len(P) - 1, 300)
xs = np.interp(tt, range(len(P)), [q[0] for q in P])
ys = np.interp(tt, range(len(P)), [q[1] for q in P])
k = np.ones(25) / 25                                     # сглаживание ломаной
xs = np.convolve(np.pad(xs, 12, mode="edge"), k, mode="valid")
ys = np.convolve(np.pad(ys, 12, mode="edge"), k, mode="valid")
p.ax.plot(xs, ys, color=INK, lw=2.2, zorder=3)
p.point(1, 0.5, "A", dx=-0.12, dy=0.05, ha="right", va="center", color=INK)
p.point(5, 3.5, "B", dx=0.12, dy=0.05, ha="left", va="center", color=INK)
p.finish(out("o6_cyclist_path_ab"))


# ───────────── векторы ─────────────

def circle_task(name, A_deg, arrows, rot_at, label_A, o_lab=(-0.15, -0.2, "right")):
    """arrows: [(номер, направление (dx, dy), длина, смещение подписи)]."""
    fig, ax = canvas((4.6, 4.4))
    R = 2.0
    ax.add_patch(Circle((0, 0), R, fc="none", ec=INK, lw=LW))
    dot(ax, 0, 0, r=0.07)
    it(ax, o_lab[0], o_lab[1], "O", ha=o_lab[2], va="top")
    a = math.radians(A_deg)
    A = (R * math.cos(a), R * math.sin(a))
    for num, d, L, off in arrows:
        n = math.hypot(*d)
        e = (A[0] + d[0] / n * L, A[1] + d[1] / n * L)
        arrow(ax, A, e, color=ACCENT, lw=2.2, ms=18)
        txt(ax, e[0] + off[0], e[1] + off[1], num, size=1)
    dot(ax, *A, r=0.07)
    txt(ax, A[0] + label_A[0], A[1] + label_A[1], "A", size=1, style="italic")
    c, r0, t1, t2 = rot_at
    ax.add_patch(Arc(c, 2 * r0, 2 * r0, theta1=t1, theta2=t2, color=INK, lw=1.6))
    e = (c[0] + r0 * math.cos(math.radians(t1)), c[1] + r0 * math.sin(math.radians(t1)))
    e2 = (c[0] + r0 * math.cos(math.radians(t1 + 4)), c[1] + r0 * math.sin(math.radians(t1 + 4)))
    arrow(ax, e2, e, color=INK, lw=1.6, ms=16)
    finish(fig, ax, name)


# по часовой стрелке: дуга вне окружности слева-сверху, стрелка на конце t1 (меньший угол)
circle_task("scheme9_circular_motion", 0,
            [("1", (1, 0), 0.9, (0.2, 0.25)), ("2", (0, -1), 0.9, (0.25, -0.1)),
             ("3", (-1, -1), 0.9, (-0.15, -0.3)), ("4", (-1, 0), 0.9, (-0.1, 0.3))],
            ((0, 0), 2.45, 100, 160), (0.2, 0.3))
s2 = math.sqrt(0.5)
circle_task("graph31", 45,
            [("1", (-1, -1), 0.95, (-0.05, 0.35)), ("2", (0, -1), 0.95, (0.25, -0.1)),
             ("3", (1, -1), 0.8, (0.3, 0.05)), ("4", (-1, 1), 0.8, (-0.05, 0.3))],
            ((0, 0), 0.6, 110, 240), (0.3, 0.2), o_lab=(0.15, -0.15, "left"))

# брусок на наклонной: 1 — вниз, 2 — вниз вдоль плоскости, 3 — перпендикулярно, 4 — вверх вдоль
fig, ax = canvas((5.6, 3.6))
al = math.radians(30)
ax.add_patch(Polygon([(0, 0), (5, 0), (5, 5 * math.tan(al))], closed=True, fc="#f1f5f9", ec=INK, lw=LW))
u, n = (math.cos(al), math.sin(al)), (-math.sin(al), math.cos(al))
s, w, h = 3.3, 1.0, 0.55
c = (s * u[0] + h / 2 * n[0], s * u[1] + h / 2 * n[1])
pts = [(c[0] + a * u[0] * w / 2 + b * n[0] * h / 2, c[1] + a * u[1] * w / 2 + b * n[1] * h / 2)
       for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
ax.add_patch(Polygon(pts, closed=True, fc=METAL, ec=INK, lw=LW, zorder=3))
for num, d, L, off in (("1", (0, -1), 1.1, (0.25, 0.05)), ("2", (-u[0], -u[1]), 1.2, (-0.2, 0.2)),
                       ("3", n, 1.1, (-0.25, 0.1)), ("4", u, 1.2, (0.05, 0.3))):
    e = (c[0] + d[0] * L, c[1] + d[1] * L)
    arrow(ax, c, e, color=ACCENT, lw=2.2, ms=18, z=6)
    txt(ax, e[0] + off[0], e[1] + off[1], num, size=1)
dot(ax, *c, r=0.06)
finish(fig, ax, "graph30")

# мяч, брошенный под углом: стрелки в верхней точке A
fig, ax = canvas((6.2, 3.2))
xs = [i / 100 * 8 for i in range(101)]
ax.plot(xs, [2.2 - 0.14 * (x - 4) ** 2 for x in xs], color=MUTED, lw=1.3, ls=DASH)
x0, y0 = 0, 2.2 - 0.14 * 16
arrow(ax, (x0, y0), (x0 + 0.55, y0 + 0.55 * 0.14 * 8), color=ACCENT, lw=2.0, ms=16)
it(ax, x0 + 0.25, y0 + 0.75, "$\\vec{v}_0$", ha="right")
dot(ax, x0, y0, r=0.06)
A = (4, 2.2)
for num, d, L, off in (("1", (0, 1), 0.9, (0.0, 0.25)), ("2", (1, 1), 0.95, (0.2, 0.15)),
                       ("3", (1, 0), 0.9, (0.25, 0.0)), ("4", (0, -1), 0.9, (0.25, -0.05))):
    k = math.hypot(*d)
    e = (A[0] + d[0] / k * L, A[1] + d[1] / k * L)
    arrow(ax, A, e, color=ACCENT, lw=2.2, ms=18)
    txt(ax, e[0] + off[0], e[1] + off[1], num, size=0)
dot(ax, *A, r=0.07)
it(ax, A[0] - 0.2, A[1] - 0.15, "A", ha="right", va="top")
finish(fig, ax, "graph32")


def forces_grid(name, nx, ny, O, F):
    fig, ax = canvas((4.4, 4.4))
    cells(ax, 0, 0, nx, ny, 0.5)
    o = (O[0] * 0.5, O[1] * 0.5)
    for lab, d, off in F:
        e = (o[0] + d[0] * 0.5, o[1] + d[1] * 0.5)
        arrow(ax, o, e, color=ACCENT, lw=2.4, ms=18)
        it(ax, e[0] + off[0], e[1] + off[1], lab)
    ax.add_patch(Circle(o, 0.09, fc="white", ec=ACCENT, lw=2, zorder=7))
    finish(fig, ax, name, pad=0.2)


forces_grid("graph33", 10, 9, (5, 6), [("$\\vec{F}_1$", (-3, 0), (0.0, 0.3)), ("$\\vec{F}_2$", (0, 2), (0.3, -0.15)),
                                         ("$\\vec{F}_3$", (0, -6), (-0.3, 0.3))])
forces_grid("graph34", 8, 10, (4, 7), [("$\\vec{F}_1$", (0, 2), (-0.3, -0.2)), ("$\\vec{F}_2$", (3, 0), (0.0, 0.3)),
                                         ("$\\vec{F}_3$", (0, -6), (0.3, 0.4))])


def four_vectors(name, up_lab, right_lab):
    """Чёрные: вертикальный (длина 2) и горизонтальный (длина 2) вектор; синие 1–4."""
    fig, ax = canvas((4.0, 4.4))
    O = (0, 0)
    dl(ax, (0, 2.2), (2.2, 2.2))
    dl(ax, (2.2, 0), (2.2, 2.2))
    dl(ax, O, (2.2, 2.2))
    arrow(ax, O, (0, 2.2), color=INK, lw=2.2, ms=18, z=4)
    arrow(ax, O, (2.2, 0), color=INK, lw=2.2, ms=18, z=4)
    it(ax, 0.2, 2.15, up_lab, ha="left", va="top", size=3)
    it(ax, 2.15, 0.15, right_lab, ha="right", va="bottom", size=3)
    for num, e, off in (("1", (0, 1.1), (-0.25, 0.0)), ("2", (0.85, 0.85), (-0.1, 0.25)),
                        ("3", (1.1, 0), (0.0, 0.25)), ("4", (0, -1.1), (0.25, 0.05))):
        arrow(ax, O, e, color=ACCENT, lw=2.4, ms=18, z=6)
        txt(ax, e[0] + off[0], e[1] + off[1], num, size=2, color=ACCENT)
    dot(ax, 0, 0, r=0.06)
    finish(fig, ax, name)


four_vectors("oge_imp_vF_vec", "$\\vec{v}$", "$\\vec{F}$")
four_vectors("oge_imp_va_vec", "$\\vec{a}$", "$\\vec{v}$")

# нить растягивают в разные стороны
fig, ax = canvas((6.0, 1.3))
wire(ax, (0, 0), (4, 0), lw=2.2)
for x, d in ((0, -1), (4, 1)):
    ax.add_patch(Circle((x, 0), 0.14, fc=METAL, ec=INK, lw=1.8, zorder=4))
    arrow(ax, (x + d * 0.14, 0), (x + d * 1.1, 0), color=ACCENT, lw=2.4, ms=18)
    it(ax, x + d * 0.75, -0.25, "$\\vec{F}$", va="top")
finish(fig, ax, "graph39")

# шайбы во взаимно перпендикулярных направлениях
fig, ax = canvas((4.4, 2.6))
dot(ax, 0, 0, r=0.12)
arrow(ax, (0.12, 0), (1.3, 0), color=ACCENT, lw=2.2, ms=18)
it(ax, -0.05, 0.25, "$m_1$", va="bottom")
it(ax, 1.15, 0.2, "$\\vec{v}_1$", va="bottom")
dot(ax, 2.2, 0, r=0.12)
arrow(ax, (2.2, -0.12), (2.2, -1.0), color=ACCENT, lw=2.2, ms=18)
it(ax, 2.4, 0.05, "$m_2$", ha="left")
it(ax, 2.4, -0.85, "$\\vec{v}_2$", ha="left")
finish(fig, ax, "oge_en_pucks")


# ───────────── неупругий удар: четыре случая ─────────────
fig, ax = canvas((8.4, 3.6))
cases = [("1)", [("m", 0.9, 2), ("m", 2.8, 0)]), ("3)", [("m", 0.9, 2), ("m", 2.8, 1)]),
         ("2)", [("m", 0.9, 2), ("m", 2.8, -1)]), ("4)", [("m", 0.9, 1), ("2m", 2.8, 0)])]
for i, (lab, balls) in enumerate(cases):
    X, Y = (i % 2) * 4.6, -(i // 2) * 2.0
    txt(ax, X - 0.15, Y + 1.15, lab, ha="left")
    hatch_line(ax, X, Y, X + 3.7, Y, side=-1, step=0.18, L=0.14)
    arrow(ax, (X, Y), (X + 3.95, Y), color=INK, lw=1.4, ms=12)
    it(ax, X + 3.95, Y - 0.12, "X", va="top", size=0)
    it(ax, X, Y - 0.12, "O", va="top", size=0)
    for m, x, v in balls:
        ax.add_patch(Circle((X + x, Y + 0.13), 0.13, fc=ACCENT, ec=INK, lw=1.4, zorder=5))
        it(ax, X + x, Y + 0.72, f"${m}$", va="bottom", size=0)
        if v:
            d = 1 if v > 0 else -1
            x1 = X + x + d * 0.13
            arrow(ax, (x1, Y + 0.13), (x1 + d * 0.38 * abs(v), Y + 0.13), color=INK, lw=2, ms=14, z=6)
            it(ax, x1 + d * 0.19 * abs(v), Y + 0.3, "$2\\vec{v}$" if abs(v) == 2 else "$\\vec{v}$", va="bottom",
               size=0)
finish(fig, ax, "oge_imp_cases")


# ───────────── шары на разной высоте ─────────────

def balls(name, m1, m2):
    fig, ax = canvas((4.4, 3.8))
    hatch_line(ax, -0.6, 0, 3.4, 0, side=-1)
    for i, (x, H, m, r) in enumerate(((0.5, 2.4, m1, 0.2 if m1 == "m" else 0.27),
                                      (2.0, 1.2, m2, 0.2 if m2 == "m" else 0.27))):
        ax.add_patch(Circle((x, H + r), r, fc=METAL, ec=INK, lw=1.8, zorder=4))
        dim(ax, (x, 0), (x, H), "2h" if i == 0 else "h", off=(-0.15, 0), ha="right", va="center")
        it(ax, x + r + 0.1, H + r, f"${m}$", ha="left", size=1)
        txt(ax, x, H + 2 * r + 0.15, f"({i + 1})", va="bottom")
    finish(fig, ax, name)


balls("oge_en_balls_m2h", "m", "2m")
balls("oge_en_balls_2m2h", "2m", "m")


# ───────────── линейки с точками ─────────────

def ruler(ax, y, dots_at, x0=0.0, n=11, label_l=None, label_r=None, cm=0.55):
    L = (n + 0.7) * cm
    ax.add_patch(Polygon([(x0, y), (x0 + L, y), (x0 + L + 0.06, y + 0.45), (x0 - 0.06, y + 0.45)], closed=True,
                         fc="#f8fafc", ec=INK, lw=1.6, zorder=1))
    for k in range(1, n + 1):
        x = x0 + k * cm
        wire(ax, (x, y), (x, y + 0.14), lw=1.2, z=2)
        txt(ax, x, y - 0.1, str(k), va="top", size=-3)
    txt(ax, x0 + L + 0.15, y - 0.1, "см", ha="left", va="top", size=-3)
    for k in dots_at:
        dot(ax, x0 + k * cm, y + 0.3, r=0.06)
    if label_l:
        txt(ax, x0 - 0.25, y + 0.22, label_l, ha="right", size=-1)
    if label_r:
        txt(ax, x0 + L + 0.35, y + 0.22, label_r, ha="left", size=-1)


fig, ax = canvas((6.4, 1.2))
ruler(ax, 0, [1, 3, 5, 7, 9, 11])
finish(fig, ax, "graph25", pad=0.2)

fig, ax = canvas((7.0, 4.6))
for i, (t, step) in enumerate((("1 с", 1), ("1 с", 2), ("2 с", 1), ("2 с", 2))):
    ruler(ax, -i * 1.15, rng(1, 10 if step == 1 else 11, step), n=11, label_l=t, label_r=f"({i + 1})")
finish(fig, ax, "o6_rulers_dots", pad=0.2)

# участки пути велосипедиста
fig, ax = canvas((7.6, 1.6))
x = 0
for i, (k, tmin) in enumerate(((4, 2), (2, 3), (6, 2), (6, 3))):
    st = 0.3
    dot(ax, x, 0, r=0.07, color=ACCENT)
    wire(ax, (x + 0.12, 0), (x + k * st + 0.12, 0), color=ACCENT, lw=2.6)
    for j in range(1, k):
        wire(ax, (x + 0.12 + j * st, 0), (x + 0.12 + j * st, 0.22), color=ACCENT, lw=2)
    txt(ax, x + 0.12 + k * st / 2, 0.55, f"({i + 1})", va="bottom", size=-1)
    txt(ax, x + 0.12 + k * st / 2, -0.2, f"{tmin} мин", va="top", size=-1, color=ACCENT)
    x += k * st + 0.24
dot(ax, x, 0, r=0.07, color=ACCENT)
finish(fig, ax, "o6_cyclist_segments", pad=0.2)


# ───────────── шарик на наклонном жёлобе ─────────────

def chute(name, balls_at, marks=None, brace=False, n=18):
    fig, ax = canvas((7.4, 3.0))
    al = math.radians(-15)
    u, nn = (math.cos(al), math.sin(al)), (-math.sin(al), math.cos(al))
    cw, hh = 0.36, 0.2
    for k in range(n):
        p0 = (k * cw * u[0], k * cw * u[1])
        pts = [p0, (p0[0] + cw * u[0], p0[1] + cw * u[1]),
               (p0[0] + cw * u[0] - hh * nn[0], p0[1] + cw * u[1] - hh * nn[1]),
               (p0[0] - hh * nn[0], p0[1] - hh * nn[1])]
        ax.add_patch(Polygon(pts, closed=True, fc="#f1f5f9", ec=INK, lw=1.2))
    r = 0.15
    for k in balls_at:
        c = ((k + 0.5) * cw * u[0] + r * nn[0], (k + 0.5) * cw * u[1] + r * nn[1])
        ax.add_patch(Circle(c, r, fc="white", ec=INK, lw=1.6, zorder=4))
    for lab, k in (marks or {}).items():
        c = ((k + 0.5) * cw * u[0] + 0.35 * nn[0], (k + 0.5) * cw * u[1] + 0.35 * nn[1])
        txt(ax, *c, lab, size=-1)
    if brace:
        a = (0.5 * cw * u[0] - 0.3 * nn[0], 0.5 * cw * u[1] - 0.3 * nn[1])
        b = (1.5 * cw * u[0] - 0.3 * nn[0], 1.5 * cw * u[1] - 0.3 * nn[1])
        dim(ax, a, b, "", off=(0, 0))
        txt(ax, (a[0] + b[0]) / 2 - 0.1, (a[1] + b[1]) / 2 - 0.2, "5 см", va="top", size=-2)
    finish(fig, ax, name, pad=0.2)


chute("o6_ball_incline_marks", [0, 1, 4], marks={"1": 7, "2": 8, "3": 9, "4": 10})
chute("o6_ball_incline_5cm", [0, 1, 4, 9, 16], brace=True)


# ───────────── мензурки ─────────────

def cylinder(ax, x, w, H, top, step_lab, minor, level, num):
    """Мерный цилиндр: шкала 0..top мл на высоте H."""
    ax.add_patch(Rectangle((x, 0), w, H * level / top, fc=WATER, ec="none", zorder=0))
    wire(ax, (x, H + 0.25), (x, 0), (x + w, 0), (x + w, H + 0.25), lw=1.8, z=2)
    wire(ax, (x, H * level / top), (x + w, H * level / top), color=ACCENT, lw=1.6, z=2)
    ax.add_patch(Polygon([(x - 0.25, -0.18), (x + w + 0.25, -0.18), (x + w + 0.1, 0), (x - 0.1, 0)], closed=True,
                         fc="#475569", ec=INK, lw=1.2, zorder=1))
    k = 0
    while k <= top + 1e-9:
        y = H * k / top
        big = abs(k / step_lab - round(k / step_lab)) < 1e-9
        wire(ax, (x, y), (x + (0.22 if big else 0.12), y), lw=1.0, z=3)
        if big and k > 0:
            txt(ax, x + 0.28, y, f"{k:g}", ha="left", size=-5, zorder=4)
        k += minor
    txt(ax, x + 0.28, H + 0.12, "мл", ha="left", va="bottom", size=-5)
    txt(ax, x + w / 2, -0.3, num, va="top", size=0)


fig, ax = canvas((6.4, 3.8))
cylinder(ax, 0.0, 0.75, 1.2, 100, 20, 10, 70, "1")
cylinder(ax, 1.4, 0.9, 3.0, 500, 100, 25, 330, "2")
cylinder(ax, 3.0, 0.9, 3.0, 500, 100, 10, 270, "3")
cylinder(ax, 4.6, 0.75, 1.8, 100, 20, 5, 65, "4")
finish(fig, ax, "o6_four_beakers", pad=0.2)
