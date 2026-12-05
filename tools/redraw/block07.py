"""Блок 7: ЕГЭ №26 (условия и рисунки сил в решениях). Результат — tools/redraw/preview/ (имена как в images/)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import (ACCENT, FILL, INK, LW, METAL, MUTED, WATER, Arc, Circle, Ellipse, Polygon,  # noqa: E402
                 Rectangle, arrow, canvas, dim, dot, finish, force, hatch_line, txt, vessel, wire)
from style import block  # noqa: E402

DASH = (0, (4, 3))
R30 = math.radians(30)


# ───────────── общие детали ─────────────

def it(ax, x, y, s, ha="center", va="center", size=1, **kw):
    txt(ax, x, y, s, ha=ha, va=va, size=size, style="italic", **kw)


def dl(ax, p1, p2, color=MUTED, lw=1.1):
    wire(ax, p1, p2, color=color, lw=lw, ls=DASH)


def rot(v, a):
    c, s = math.cos(a), math.sin(a)
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def rblock(ax, c, w, h, ang=0.0, fc=FILL, label=None, size=1, z=3):
    """Брусок с центром c, повёрнутый на ang (радианы)."""
    pts = [rot(p, ang) for p in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    ax.add_patch(Polygon([(c[0] + x, c[1] + y) for x, y in pts], closed=True, fc=fc, ec=INK, lw=LW, zorder=z))
    if label:
        it(ax, c[0], c[1], label, size=size, zorder=z + 1)


def pul(ax, c, r):
    ax.add_patch(Circle(c, r, fc="white", ec=INK, lw=LW, zorder=4))
    dot(ax, *c, r=0.045)


def arc(ax, c, r, a1, a2, label=None, lr=None, size=0, color=INK, lw=1.3):
    """Дуга угла (градусы) и подпись на биссектрисе."""
    ax.add_patch(Arc(c, 2 * r, 2 * r, theta1=a1, theta2=a2, color=color, lw=lw, zorder=5))
    if label:
        am = math.radians((a1 + a2) / 2)
        rr = lr or r + 0.22
        it(ax, c[0] + rr * math.cos(am), c[1] + rr * math.sin(am), label, size=size)


def axes_xy(ax, o, xd, yd, L=0.9, xl="x", yl="y", Ly=None):
    """Оси координат (серые) из точки o по направлениям xd, yd."""
    Ly = Ly or L
    for d, ln, lab in ((xd, L, xl), (yd, Ly, yl)):
        if d is None:
            continue
        n = math.hypot(*d)
        e = (o[0] + d[0] / n * ln, o[1] + d[1] / n * ln)
        arrow(ax, o, e, color=MUTED, lw=1.2, ms=12)
        it(ax, e[0] + d[0] / n * 0.2, e[1] + d[1] / n * 0.2, lab, color=MUTED, size=0)


def f(ax, p, d, L, label=None, side=(0.1, 0.0), ha="left", va="center", color=INK, lw=2.0):
    """Сила из точки p в направлении d (вектор любой длины) длиной L."""
    n = math.hypot(*d)
    force(ax, p[0], p[1], d[0] / n * L, d[1] / n * L, label, lx=side[0], ly=side[1], ha=ha, va=va, color=color,
          lw=lw)


def acc(ax, p, d, L, label, side=(0.1, 0.0), ha="left", va="center"):
    f(ax, p, d, L, label, side, ha, va, color=ACCENT, lw=1.8)


def ceiling(ax, x1, x2, y):
    hatch_line(ax, x1, y, x2, y, side=1)


def ground(ax, x1, x2, y=0.0):
    hatch_line(ax, x1, y, x2, y, side=-1)


def vspring(ax, x, y_top, y_bot, coils=7, amp=0.14, lead=0.12, color=INK, lw=1.6):
    pts = [(x, y_top), (x, y_top - lead)]
    body = y_top - y_bot - 2 * lead
    for i in range(coils * 2):
        pts.append((x + (amp if i % 2 == 0 else -amp), y_top - lead - body * (i + 0.5) / (coils * 2)))
    pts += [(x, y_bot + lead), (x, y_bot)]
    ax.plot(*zip(*pts), color=color, lw=lw, zorder=2)


def spring_line(ax, p1, p2, coils=8, amp=0.12, lead=0.1, lw=1.5):
    L = math.dist(p1, p2)
    ux, uy = (p2[0] - p1[0]) / L, (p2[1] - p1[1]) / L
    nx, ny = -uy, ux
    pts = [p1, (p1[0] + ux * lead, p1[1] + uy * lead)]
    for i in range(coils * 2):
        s = lead + (L - 2 * lead) * (i + 0.5) / (coils * 2)
        a = amp if i % 2 == 0 else -amp
        pts.append((p1[0] + ux * s + nx * a, p1[1] + uy * s + ny * a))
    pts += [(p2[0] - ux * lead, p2[1] - uy * lead), p2]
    ax.plot(*zip(*pts), color=INK, lw=lw, zorder=3)


def caption(ax, x, y, s):
    txt(ax, x, y, s, va="top", size=-1)


# ───────────── №26: импульс (снаряды, пуля, шарики) ─────────────

def shell(name):
    """Разрыв снаряда на траектории: импульсы 2mv₀ = mv₁ − mv₂ вдоль оси x."""
    fig, ax = canvas((6.4, 4.0))
    k = 0.55
    xs = [-3.4 + i * 0.05 for i in range(140)]
    ax.plot(xs, [k * x - 0.06 * x * x for x in xs], color=MUTED, lw=1.1, ls=DASH, zorder=1)
    a = math.atan(k)
    u = (math.cos(a), math.sin(a))
    nrm = (-u[1], u[0])
    # ось x вдоль скорости снаряда
    arrow(ax, (-2.6 * u[0], -2.6 * u[1]), (5.2 * u[0], 5.2 * u[1]), color=MUTED, lw=1.2, ms=12)
    it(ax, 5.4 * u[0], 5.4 * u[1], "x", color=MUTED, size=0)
    # вспышка разрыва
    star = []
    for i in range(16):
        r = 0.42 if i % 2 == 0 else 0.2
        t = math.pi * i / 8
        star.append((r * math.cos(t), r * math.sin(t)))
    ax.add_patch(Polygon(star, closed=True, fc="#fde68a", ec=INK, lw=1.2, zorder=4))
    # осколки: передний (заострённый) и задний
    c1 = (2.1 * u[0], 2.1 * u[1])
    nose = [(-0.3, -0.13), (0.12, -0.13), (0.34, 0), (0.12, 0.13), (-0.3, 0.13)]
    ax.add_patch(Polygon([(c1[0] + rot(p, a)[0], c1[1] + rot(p, a)[1]) for p in nose], closed=True, fc=INK,
                         ec=INK, zorder=5))
    c2 = (-1.6 * u[0], -1.6 * u[1])
    rblock(ax, c2, 0.5, 0.26, a, fc=INK, z=5)
    # импульсы (масштаб: mv₁ = 2,0; mv₂ = 0,5; 2mv₀ = 1,5)
    o = 0.42
    p0 = (0.3 * u[0] + o * nrm[0], 0.3 * u[1] + o * nrm[1])
    force(ax, *p0, 1.5 * u[0], 1.5 * u[1], None, color=ACCENT, lw=2.0)
    it(ax, p0[0] + 0.75 * u[0] + 0.48 * nrm[0], p0[1] + 0.75 * u[1] + 0.48 * nrm[1], "$2m\\vec{v}_0$")
    p1 = (c1[0] + 0.4 * u[0], c1[1] + 0.4 * u[1])
    force(ax, *p1, 2.0 * u[0], 2.0 * u[1], None, color=ACCENT, lw=2.0)
    it(ax, p1[0] + 1.0 * u[0] + 0.5 * nrm[0], p1[1] + 1.0 * u[1] + 0.5 * nrm[1], "$m\\vec{v}_1$")
    p2 = (c2[0] - 0.3 * u[0], c2[1] - 0.3 * u[1])
    force(ax, *p2, -0.5 * u[0], -0.5 * u[1], None, color=ACCENT, lw=2.0)
    it(ax, p2[0] - 0.3 * u[0] + 0.5 * nrm[0], p2[1] - 0.3 * u[1] + 0.5 * nrm[1], "$m\\vec{v}_2$")
    finish(fig, ax, name)


shell("t26_shell_v1_s0")
shell("t26_shell_mass_s0")

# Пуля застревает в шаре на нити; шар делает полный оборот (рис. 1), силы в верхней точке (рис. 2)
fig, ax = canvas((7.6, 4.8))
l = 1.6
ax.add_patch(Circle((0, 0), l, fc="none", ec=MUTED, lw=1.2, ls=(0, (1.5, 2.5)), zorder=1))
wire(ax, (0, 0), (0, l - 0.22), lw=1.6)
ax.add_patch(Circle((0, l), 0.22, fc=FILL, ec=INK, lw=LW, zorder=4))
dl(ax, (0, 0), (0, -l + 0.22), color=INK)
ax.add_patch(Circle((0, -l), 0.22, fc="white", ec=INK, lw=1.6, ls=DASH, zorder=4))
dot(ax, 0, 0, r=0.06)
it(ax, 0.32, -l - 0.15, "M", ha="left", va="top")
it(ax, 0.12, -0.75, "l", ha="left")
ax.add_patch(Polygon([(-2.6, -l - 0.07), (-2.3, -l - 0.07), (-2.2, -l), (-2.3, -l + 0.07), (-2.6, -l + 0.07)],
                     closed=True, fc=INK, zorder=4))
it(ax, -2.72, -l, "m", ha="right")
acc(ax, (-2.55, -l + 0.32), (1, 0), 0.75, "$\\vec{v}_0$", side=(-0.38, 0.28), ha="center", va="bottom")
caption(ax, 0, -2.2, "рис. 1")
X = 3.6
ax.add_patch(Circle((X, l), 0.22, fc=FILL, ec=INK, lw=LW, zorder=4))
wire(ax, (X, l + 0.22), (X, l + 0.9), lw=1.6)
it(ax, X - 0.2, l + 0.55, "$\\vec{T} = 0$", ha="right", size=0)
f(ax, (X, l - 0.22), (0, -1), 1.1, "$m\\vec{g}$", side=(0.1, 0.15))
acc(ax, (X - 0.45, l - 0.1), (0, -1), 0.8, "$\\vec{a}_ц$", side=(-0.1, 0.1), ha="right")
axes_xy(ax, (X + 2.0, l + 0.6), (-1, 0), (0, -1), L=0.9, Ly=1.1)
caption(ax, X + 0.5, -2.2, "рис. 2")
finish(fig, ax, "t26_bullet_loop_s0")


def ball_thread(name, sol):
    """Шарик на нити отводят и отпускают; в нижней точке нить рвётся, шарик налетает на брусок M."""
    fig, ax = canvas((7.6, 4.2) if sol else (4.6, 4.0))
    S = (0, 3.0)
    r = 0.18
    L = 3.0 - r - 0.02
    ceiling(ax, -0.7, 0.7, 3.0)
    ground(ax, -2.6, 2.0)
    a = math.radians(55)
    Pd = (S[0] - L * math.sin(a), S[1] - L * math.cos(a))
    wire(ax, S, (0, r * 2 + 0.02 - r), lw=1.4) if not sol else wire(ax, S, (0, 2 * r), lw=1.4)
    block(ax, r, 0, 0.9, 0.5, None)
    it(ax, r + 0.45, 0.72, "M", va="bottom")
    if not sol:
        wire(ax, S, Pd, lw=1.4)
        ax.add_patch(Circle(Pd, r, fc=FILL, ec=INK, lw=LW, zorder=4))
        it(ax, Pd[0] - 0.25, Pd[1] + 0.15, "m", ha="right")
        it(ax, (S[0] + Pd[0]) / 2 - 0.15, (S[1] + Pd[1]) / 2 + 0.15, "l", ha="right", va="bottom")
        finish(fig, ax, name)
        return
    dl(ax, S, Pd, color=INK)
    ax.add_patch(Circle(Pd, r, fc="white", ec=INK, lw=1.4, ls=DASH, zorder=4))
    it(ax, Pd[0] - 0.25, Pd[1] + 0.15, "m", ha="right")
    it(ax, (S[0] + Pd[0]) / 2 - 0.15, (S[1] + Pd[1]) / 2 + 0.15, "l", ha="right", va="bottom")
    ax.add_patch(Circle((0, r), r, fc=FILL, ec=INK, lw=LW, zorder=4))
    caption(ax, -0.4, -0.45, "рис. 1")
    X = 4.2
    ax.add_patch(Circle((X, 1.2), 0.2, fc=FILL, ec=INK, lw=LW, zorder=4))
    wire(ax, (X, 1.4), (X, 3.0), lw=1.4)
    f(ax, (X, 1.4), (0, 1), 1.2, "$\\vec{T}$", side=(0.12, -0.3))
    f(ax, (X, 1.0), (0, -1), 0.8, "$m\\vec{g}$", side=(0.12, 0.1))
    acc(ax, (X - 0.45, 1.3), (0, 1), 0.5, "$\\vec{a}$", side=(-0.1, -0.1), ha="right")
    axes_xy(ax, (X + 1.2, 0.2), None, (0, 1), Ly=2.6)
    caption(ax, X, -0.45, "рис. 2")
    finish(fig, ax, name)


ball_thread("t26_ball_breaks_thread", False)
ball_thread("t26_ball_breaks_thread_s0", True)

# Снаряд разрывается в верхней точке (масштаб 1 : 600 м)
fig, ax = canvas((7.8, 3.8))
K = 1 / 600
v0, al = 200, math.radians(60)
xt, H = v0 ** 2 * math.sin(2 * al) / 20 * K, v0 ** 2 * math.sin(al) ** 2 / 20 * K
ts = [i / 60 * v0 * math.sin(al) / 10 for i in range(61)]
ax.plot([v0 * math.cos(al) * t * K for t in ts], [(v0 * math.sin(al) * t - 5 * t * t) * K for t in ts],
        color=MUTED, lw=1.1, ls=DASH)
T = v0 * math.sin(al) / 10
ts = [i / 60 * T for i in range(61)]
ax.plot([xt + 200 * t * K for t in ts], [H - 5 * t * t * K for t in ts], color=MUTED, lw=1.1, ls=DASH)
ax.plot([xt - 50 * t * K for t in ts], [H - 5 * t * t * K for t in ts], color=MUTED, lw=1.1, ls=DASH)
axes_xy(ax, (0, 0), (1, 0), (0, 1), L=9.4, Ly=3.4)
rblock(ax, (0.12, 0.2), 0.55, 0.26, al, fc=METAL)
acc(ax, (0.3, 0.5), (math.cos(al), math.sin(al)), 0.7, "$\\vec{v}_0$", side=(-0.1, 0.1), ha="right")
arc(ax, (0, 0), 0.6, 0, 60, "α", lr=0.85)
rblock(ax, (xt - 0.22, H), 0.28, 0.2, fc=METAL)
rblock(ax, (xt + 0.22, H), 0.28, 0.2, fc=METAL)
acc(ax, (xt - 0.38, H), (-1, 0), 0.45, "$\\vec{v}_2$", side=(-0.05, 0.25), ha="right", va="bottom")
acc(ax, (xt + 0.38, H), (1, 0), 1.1, "$\\vec{v}_1$", side=(-0.3, 0.25), ha="center", va="bottom")
dim(ax, (xt, 0.03), (xt, H - 0.12), "h", off=(0.12, 0), ha="left", va="center")
dim(ax, (xt - 50 * T * K, -0.35), (xt, -0.35), "$s_2$", off=(0, -0.08), va="top")
dl(ax, (xt - 50 * T * K, 0), (xt - 50 * T * K, -0.45))
dl(ax, (xt, 0), (xt, -0.45))
finish(fig, ax, "t26_shell_top_explosion_s0")

# Пластилиновые шарики: первый брошен под 30°, второй падает; через 1 с удар, скорость общая — горизонтальна
fig, ax = canvas((7.4, 4.4))
K = 1 / 8
vx, vy = 40 * math.cos(R30), 40 * math.sin(R30)
C = (vx * K, (vy - 5) * K)
ground(ax, -1.2, 7.6)
ts = [i / 50 for i in range(51)]
ax.plot([vx * t * K for t in ts], [(vy * t - 5 * t * t) * K for t in ts], color=ACCENT, lw=1.3, ls=DASH)
dl(ax, (C[0], 20 * K), C, color=ACCENT)
ax.add_patch(Circle((0, 0.09), 0.09, fc=FILL, ec=INK, lw=1.4, zorder=5))
ax.add_patch(Circle((C[0], 20 * K), 0.09, fc=FILL, ec=INK, lw=1.4, zorder=5))
ax.add_patch(Circle(C, 0.1, fc=FILL, ec=INK, lw=1.4, zorder=6))
it(ax, -0.2, 0.15, "m", ha="right")
it(ax, C[0] + 0.15, 20 * K + 0.05, "m", ha="left")
acc(ax, (0.05, 0.12), (vx, vy), 1.2, "$\\vec{v}_0$", side=(-0.1, 0.15), ha="right")
arc(ax, (0, 0.09), 0.5, 0, 30, "α", lr=0.72)
it(ax, 1.6, 1.4, "$t_1$", color=ACCENT)
it(ax, C[0] - 0.2, 2.1, "$t_1$", ha="right", color=ACCENT)
s = 1 / 20
f(ax, C, (vx, 10), math.hypot(vx, 10) * s, "$m\\vec{v}_1$", side=(0.08, 0.12), va="bottom")
f(ax, C, (0, -1), 10 * s, "$m\\vec{v}_2$", side=(0.12, 0.0))
f(ax, C, (1, 0), vx * s, "$2m\\vec{u}$", side=(0.1, -0.08), va="top", color=ACCENT)
arc(ax, C, 0.9, 0, math.degrees(math.atan2(10, vx)), "β", lr=1.1, size=-1)
dim(ax, (C[0] - 0.35, 0.02), (C[0] - 0.35, C[1]), "h", off=(-0.12, 0), ha="right", va="center")
dl(ax, (C[0], 0), (C[0], C[1] - 0.12))
f(ax, (-0.8, 2.6), (0, -1), 0.7, "$\\vec{g}$", side=(0.1, 0.25), color=MUTED, lw=1.6)
axes_xy(ax, (8.3, 0.3), (1, 0), (0, 1), L=0.9, Ly=0.9)
finish(fig, ax, "t26_plasticine_balls_s0")

# ───────────── пружина: отрыв фрагмента ─────────────

fig, ax = canvas((2.6, 4.0))
ceiling(ax, -0.7, 0.7, 3.2)
vspring(ax, 0, 3.2, 1.3)
block(ax, -0.4, 0.6, 0.8, 0.7, None)
finish(fig, ax, "t26_spring_fragment")

fig, ax = canvas((7.6, 5.2))
TOP, Y0LINE, YP, Y0, YTOP = 4.0, 3.0, 1.6, 1.0, 2.2
ceiling(ax, -0.6, 3.8, TOP)
for y, lab in ((Y0LINE, "0"), (YP, "y′"), (Y0, "y₀")):
    dl(ax, (-0.6, y), (4.45, y))
    it(ax, -0.75, y, lab, ha="right", size=0)
dl(ax, (2.4, YTOP), (4.45, YTOP))
arrow(ax, (-0.6, TOP), (-0.6, -0.2), color=MUTED, lw=1.2, ms=12)
it(ax, -0.75, -0.15, "y", ha="right", color=MUTED, size=0)
for x, yb, lab, h in ((0.4, Y0, "M + m", 0.6), (1.7, YP, "M", 0.45), (3.0, YTOP, "M", 0.45)):
    vspring(ax, x, TOP, yb, coils=8 if yb < 1.5 else 6)
    block(ax, x - 0.32, yb - h, 0.64, h, None)
    it(ax, x, yb - h - 0.12, lab, va="top", size=0)
it(ax, 3.42, YTOP - 0.22, "v = 0", ha="left", size=0)
dim(ax, (4.3, Y0), (4.3, YTOP), "h", off=(0.12, 0), ha="left", va="center")
txt(ax, 4.2, 3.55, "положение\nнедеформированной\nпружины", ha="left", va="center", size=-3)
arrow(ax, (4.15, 3.25), (3.6, Y0LINE + 0.05), color=MUTED, lw=1.1, ms=11)
finish(fig, ax, "t26_spring_fragment_s0")

# ───────────── статика: стержни, рычаги, блоки ─────────────


def rod(ax, p1, p2, w=0.14, fc=METAL):
    d = (p2[0] - p1[0], p2[1] - p1[1])
    L = math.hypot(*d)
    n = (-d[1] / L * w / 2, d[0] / L * w / 2)
    ax.add_patch(Polygon([(p1[0] + n[0], p1[1] + n[1]), (p2[0] + n[0], p2[1] + n[1]), (p2[0] - n[0], p2[1] - n[1]),
                          (p1[0] - n[0], p1[1] - n[1])], closed=True, fc=fc, ec=INK, lw=1.6, zorder=3))


def hinge(ax, p):
    ax.add_patch(Circle(p, 0.09, fc="white", ec=INK, lw=1.6, zorder=6))


def rod_hinge(name, sol):
    fig, ax = canvas((5.4, 4.8) if sol else (3.8, 4.0))
    A = (0, 0)
    a = math.atan(0.8)
    L = 3.2
    B = (L * math.sin(a), -L * math.cos(a))
    Mm = (B[0] / 2, B[1] / 2)
    ceiling(ax, -0.7, 0.7, 0)
    wire(ax, A, (0, B[1] - 0.3), color=INK, lw=1.0)
    rod(ax, A, B)
    hinge(ax, A)
    arc(ax, A, 0.8, 270, 270 + math.degrees(a), "α", lr=1.05, size=0)
    it(ax, 0.3, -0.1, "A", ha="left", va="top") if sol else it(ax, -0.2, -0.2, "A", ha="right", va="top")
    it(ax, B[0] - 0.15, B[1] - 0.12, "B", ha="right", va="top")
    if not sol:
        it(ax, Mm[0] + 0.2, Mm[1] + 0.1, "m", ha="left")
        f(ax, B, (1, 0), 0.9, "$\\vec{F}$", side=(-0.3, 0.25), ha="center", va="bottom")
        finish(fig, ax, name)
        return
    s = 0.12
    f(ax, B, (1, 0), 4 * s, "$\\vec{F}$", side=(0.1, 0))
    f(ax, Mm, (0, -1), 10 * s, "$m\\vec{g}$", side=(0.1, 0.2))
    f(ax, A, (-4, 10), math.hypot(4, 10) * s, "$\\vec{N}$", side=(-0.1, 0.0), ha="right")
    f(ax, A, (-1, 0), 4 * s, "$\\vec{N}_x$", side=(-0.08, -0.25), ha="right", lw=1.5)
    f(ax, A, (0, 1), 10 * s, "$\\vec{N}_y$", side=(0.12, -0.15), lw=1.5)
    dl(ax, (-4 * s, 0), (-4 * s, 10 * s))
    dl(ax, (0, 10 * s), (-4 * s, 10 * s))
    dot(ax, *Mm, r=0.05)
    # плечи
    dl(ax, Mm, (Mm[0], 0.25))
    dim(ax, (0, 0.2), (Mm[0], 0.2), "$\\frac{l}{2}\\sin\\alpha$", off=(0.05, 0.05), ha="left")
    dl(ax, B, (B[0] + 0.9, B[1]))
    dl(ax, (0.2, 0), (B[0] + 0.9, 0))
    dim(ax, (B[0] + 0.75, B[1]), (B[0] + 0.75, 0), "$l\\cos\\alpha$", off=(0.1, 0), ha="left", va="center")
    n = (-math.cos(a), -math.sin(a))
    dim(ax, (0.7 * n[0], 0.7 * n[1]), (B[0] + 0.7 * n[0], B[1] + 0.7 * n[1]), "l", off=(-0.15, 0), ha="right",
        va="center")
    axes_xy(ax, (-2.0, -2.8), (1, 0), (0, 1), L=0.8)
    finish(fig, ax, name)


rod_hinge("t26_rod_hinge_force", False)
rod_hinge("t26_rod_hinge_force_s0", True)


def plate(ax, x, top):
    """Пластина с отверстиями на нити."""
    wire(ax, (x, 0), (x, top), lw=1.2)
    ax.add_patch(Polygon([(x - 0.22, top), (x + 0.22, top), (x + 0.24, top - 1.0), (x - 0.2, top - 1.03)],
                         closed=True, fc=METAL, ec=INK, lw=1.6, zorder=3))
    for k in range(5):
        ax.add_patch(Circle((x + 0.01, top - 0.15 - k * 0.17), 0.045, fc="white", ec=INK, lw=0.8, zorder=4))


def protractor(ax, c, R=1.6):
    ax.add_patch(Polygon([(c[0] + R * math.cos(math.radians(t)), c[1] + R * math.sin(math.radians(t)))
                          for t in range(0, 181, 3)], closed=True, fc="#f1f5f9", ec=INK, lw=1.3, zorder=2))
    ax.add_patch(Arc(c, 1.2 * R, 1.2 * R, theta1=0, theta2=180, color=INK, lw=0.9, zorder=2))
    for t in range(0, 181, 5):
        ln = 0.2 if t % 10 == 0 else 0.11
        p = (math.cos(math.radians(t)), math.sin(math.radians(t)))
        ax.plot([c[0] + R * p[0], c[0] + (R - ln) * p[0]], [c[1] + R * p[1], c[1] + (R - ln) * p[1]], color=INK,
                lw=0.8, zorder=3)
        if t % 30 == 0:
            txt(ax, c[0] + (R - 0.45) * p[0], c[1] + (R - 0.45) * p[1], str(t), size=-4, rotation=t - 90, zorder=4)


def dynamometer_on(ax, A, d, s0, s1, reading, zoom_at):
    """Динамометр вдоль нити (направление d) между s0 и s1 от точки A; увеличенная шкала в кружке."""
    n = math.hypot(*d)
    u = (d[0] / n, d[1] / n)
    a = math.atan2(u[1], u[0])
    c = (A[0] + u[0] * (s0 + s1) / 2, A[1] + u[1] * (s0 + s1) / 2)
    rblock(ax, c, s1 - s0, 0.42, a, fc="#f8fafc")
    for k in range(11):
        p = (A[0] + u[0] * (s0 + 0.15 + k * (s1 - s0 - 0.3) / 10), A[1] + u[1] * (s0 + 0.15 + k * (s1 - s0 - 0.3) / 10))
        nn = (-u[1], u[0])
        ln = 0.12 if k % 5 == 0 else 0.07
        ax.plot([p[0] + nn[0] * 0.02, p[0] + nn[0] * (0.02 + ln)], [p[1] + nn[1] * 0.02, p[1] + nn[1] * (0.02 + ln)],
                color=INK, lw=0.7, zorder=4)
    sp = (A[0] + u[0] * (s0 + 0.15 + (s1 - s0 - 0.3) * reading / 2.5), A[1] + u[1] * (s0 + 0.15 + (s1 - s0 - 0.3) * reading / 2.5))
    ax.plot([sp[0] - u[1] * 0.14, sp[0] + u[1] * 0.02], [sp[1] + u[0] * 0.14, sp[1] - u[0] * 0.02], color=ACCENT, lw=2.2,
            zorder=5)
    top = (A[0] + u[0] * (s1 + 0.25), A[1] + u[1] * (s1 + 0.25))
    wire(ax, (A[0] + u[0] * s1, A[1] + u[1] * s1), top, lw=1.4)
    ax.add_patch(Circle(top, 0.07, fc="white", ec=INK, lw=1.4, zorder=5))
    # увеличенная шкала: 1,0 … 2,0 Н, указатель на reading
    Z, RZ = zoom_at, 0.95
    ax.add_patch(Circle(Z, RZ, fc="white", ec=INK, lw=1.4, zorder=6))
    for k in range(11):
        v = 1.0 + k * 0.1
        y = Z[1] + (v - 1.5) * 1.3
        ln = 0.3 if k % 5 == 0 else 0.16
        ax.plot([Z[0] - 0.05, Z[0] - 0.05 + ln], [y, y], color=INK, lw=1.0 if k % 5 else 1.4, zorder=7)
        if k % 5 == 0:
            txt(ax, Z[0] + 0.32, y, ("%.1f" % v).replace(".", ","), ha="left", size=-5, zorder=7)
    yv = Z[1] + (reading - 1.5) * 1.3
    ax.add_patch(Polygon([(Z[0] - 0.55, yv - 0.05), (Z[0] - 0.05, yv - 0.05), (Z[0] - 0.05, yv + 0.05),
                          (Z[0] - 0.55, yv + 0.05)], closed=True, fc=ACCENT, ec=INK, lw=0.8, zorder=8))
    txt(ax, Z[0] - 0.35, Z[1] - 0.6, "Н", size=-4, zorder=7)
    wire(ax, (Z[0] + RZ * (sp[0] - Z[0]) / math.dist(sp, Z), Z[1] + RZ * (sp[1] - Z[1]) / math.dist(sp, Z)), sp,
         color=MUTED, lw=1.0)


def lever_fig(name, kind, sol):
    """kind="45": A·C·(середина)·D·B на 0, 2, 3, 5, 6 делений, нить из A вверх-вправо под 45°.
    kind="demo": A·C·(середина)·O·B на 0, 2, 3,5, 6, 7 делений, нить из A вверх-влево под 45° к вертикали."""
    x = 0.85
    if kind == "45":
        pos = {"A": 0, "C": 2, "D": 5, "B": 6}
        piv, mid, d, M, m = "D", 3.0, (1, 1), 0.04, 0.16
    else:
        pos = {"A": 0, "C": 2, "O": 6, "B": 7}
        piv, mid, d, M, m = "O", 3.5, (-1, 1), 0.05, 0.14
    nb = pos["B"]
    fig, ax = canvas((8.0, 5.2) if not sol else (7.6, 5.0))
    X = {k: v * x for k, v in pos.items()}
    yb = 0.0
    if not sol:
        ax.add_patch(Rectangle((0, yb - 0.12), nb * x, 0.24, fc="white", ec=INK, lw=1.6, zorder=3))
        for k in range(1, nb):
            ax.plot([k * x, k * x], [yb - 0.12, yb + 0.12], color=INK, lw=1.0, zorder=4)
        for k, v in X.items():
            if k == "A":
                it(ax, v - 0.1, yb - 0.25, k, ha="right", va="top", size=0)
            elif k == "C":
                it(ax, v + 0.12, yb + 0.2, k, ha="left", va="bottom", size=0)
            else:
                it(ax, v, yb + 0.22, k, va="bottom", size=0)
        ax.add_patch(Circle((X[piv], yb), 0.07, fc=INK, zorder=5))
        protractor(ax, (0, yb + 0.12))
        dot(ax, 0, yb, r=0.05)
        wire(ax, (0, yb), (d[0] * 2.0 / math.sqrt(2), 2.0 / math.sqrt(2)), lw=1.2)
        z = (4.0, 3.9) if kind == "45" else (-4.4, 2.4)
        dynamometer_on(ax, (0, yb), d, 2.0, 4.2, 1.6, z)
        plate(ax, X["C"], -0.9)
        wire(ax, (X["C"], yb - 0.12), (X["C"], -0.9), lw=1.2)
        finish(fig, ax, name)
        return
    rod(ax, (0, yb), (nb * x, yb), w=0.2)
    for k, v in X.items():
        dot(ax, v, yb, r=0.05)
    it(ax, -0.12, yb + 0.15, "A", ha="right", va="bottom", size=0)
    it(ax, X["B"] + 0.1, yb - 0.15, "B", ha="left", va="top", size=0)
    it(ax, X["C"] - 0.12, yb + 0.15, "C", ha="right", va="bottom", size=0)
    it(ax, X[piv] + 0.15, yb - 0.18, piv, ha="left", va="top", size=0)
    hinge(ax, (X[piv], yb))
    s = 1.0
    u = (d[0] / math.sqrt(2), d[1] / math.sqrt(2))
    f(ax, (0, yb), u, 1.6 * s, "$\\vec{F}$", side=(0.12 if d[0] > 0 else -0.12, 0.0),
      ha="left" if d[0] > 0 else "right")
    if kind == "45":
        arc(ax, (0, yb), 0.5, 0, 45, "45°", lr=0.8, size=-2)
    if kind == "demo":
        dl(ax, (0, yb), (0, 1.3))
        arc(ax, (0, yb), 0.75, 90, 135, "α", lr=1.0, size=-1)
    f(ax, (mid * x, yb), (0, -1), M * 10 * s * 2, "$M\\vec{g}$", side=(0.1, 0.1))
    dot(ax, mid * x, yb, r=0.05)
    f(ax, (X["C"], yb), (0, -1), 0.6, "$\\vec{T}_2$", side=(-0.08, 0.15), ha="right", lw=1.6)
    yp = -1.5
    plate(ax, X["C"], yp)
    ax.plot([X["C"], X["C"]], [yb, yp], color=INK, lw=1.2, zorder=2)
    f(ax, (X["C"], yp), (0, 1), 0.6, "$\\vec{T}_1$", side=(-0.08, -0.15), ha="right", lw=1.6)
    f(ax, (X["C"], yp - 0.5), (0, -1), m * 10 * s, "$m\\vec{g}$", side=(0.1, 0.2))
    Fx, Fy = 1.6 * u[0], 1.6 * u[1]
    R = (-Fx, (M + m) * 10 - Fy)
    f(ax, (X[piv], yb), R, math.hypot(*R) * s, "$\\vec{R}$", side=(-0.12 if R[0] < 0 else 0.12, 0.05),
      ha="right" if R[0] < 0 else "left")
    dl(ax, (X[piv] + R[0] * s, yb), (X[piv] + R[0] * s, yb + R[1] * s))
    dl(ax, (X[piv], yb + R[1] * s), (X[piv] + R[0] * s, yb + R[1] * s))
    # размеры в делениях x
    yd, yd2 = 1.75, 2.35
    for xm in (0, 2, mid, pos[piv], nb):
        dl(ax, (xm * x, yb + 0.15), (xm * x, yd2 if xm in (mid, pos[piv]) else yd), lw=0.8)
    if kind == "45":
        segs = [(0, 2, "2x"), (2, 5, "3x"), (5, 6, "x")]
        dim(ax, (mid * x, yd2), (5 * x, yd2), "2x", off=(0, 0.05))
    else:
        segs = [(0, 2, "2x"), (2, 6, "4x"), (6, 7, "x")]
        dim(ax, (mid * x, yd2), (6 * x, yd2), "2,5x", off=(0, 0.05))
        # плечо силы F относительно O
        O = (X["O"], yb)
        t = O[0] * u[0] + O[1] * u[1]
        P = (t * u[0], t * u[1])
        dl(ax, (0, yb), (P[0] * 1.15, P[1] * 1.15), color=ACCENT)
        dl(ax, O, P, color=ACCENT)
        it(ax, (O[0] + P[0]) / 2 + 0.25, (O[1] + P[1]) / 2 + 0.25, "6x·sin α", ha="left", color=ACCENT, size=0)
    for a, b, lab in segs:
        dim(ax, (a * x, yd), (b * x, yd), lab, off=(0, 0.05))
    axes_xy(ax, (nb * x + 1.1, -1.6), None, (0, 1), Ly=1.0)
    finish(fig, ax, name)


lever_fig("t26_lever_plate_45", "45", False)
lever_fig("t26_lever_plate_45_s0", "45", True)
lever_fig("t26_lever_plate_demo", "demo", False)
lever_fig("t26_lever_plate_demo_s0", "demo", True)


def rod_weights(name, sol):
    fig, ax = canvas((5.8, 5.2) if sol else (5.0, 4.6))
    A = (0, 0)
    L, b = 3.0, 3.0 * 25 / 68.3
    al = R30
    B = (L * math.sin(al), -L * math.cos(al))
    C = (b * math.sin(al), -b * math.cos(al))
    d = (math.sin(R30), math.cos(R30))
    r = 0.3
    t = (-0.15 - B[1]) / d[1]
    Q = (B[0] + t * d[0], B[1] + t * d[1])
    P = (Q[0] + r * math.cos(R30), -0.3)
    ceiling(ax, -0.6, 0.5, 0)
    ceiling(ax, P[0] - 0.5, P[0] + 0.5, 0.35)
    wire(ax, (P[0], 0.35), P, lw=1.4)
    wire(ax, B, Q, lw=1.4)
    yM = -3.4
    wire(ax, (P[0] + r, P[1]), (P[0] + r, yM + 0.4), lw=1.4)
    pul(ax, P, r)
    block(ax, P[0] + r - 0.35, yM, 0.7, 0.4, None)
    it(ax, P[0] + r + 0.5, yM + 0.2, "M", ha="left")
    wire(ax, A, B, lw=2.6)
    hinge(ax, A)
    for p in (B, C):
        ax.add_patch(Circle(p, 0.08, fc=INK, zorder=6))
    dl(ax, A, (0, -3.0))
    dl(ax, Q, (Q[0], -3.0))
    arc(ax, A, 0.7, 270, 300, "α", lr=0.95, size=0)
    arc(ax, Q, 0.6, 240, 270, None)
    arc(ax, Q, 0.68, 240, 270, "β", lr=0.95, size=0)
    it(ax, -0.2, -0.15, "A", ha="right", va="top")
    it(ax, B[0] - 0.2, B[1] - 0.1, "B", ha="right", va="top")
    it(ax, C[0] + 0.2, C[1] + 0.05, "C", ha="left")
    if sol:
        s = 0.55
        f(ax, C, (0, -1), 2 * s, "$m_1\\vec{g}$", side=(-0.1, 0.25), ha="right")
        f(ax, B, (0, -1), 1 * s, "$m_2\\vec{g}$", side=(0.1, 0.1))
        f(ax, B, d, 1 * s * 1.2, "$\\vec{T}_2$", side=(0.12, 0.0))
        f(ax, A, (-0.5, 3 - 0.866), math.hypot(0.5, 2.134) * s, "$\\vec{F}$", side=(-0.08, 0), ha="right")
        f(ax, (P[0] + r, yM + 0.4), (0, 1), 1 * s * 1.2, "$\\vec{T}_1$", side=(0.1, -0.1))
        f(ax, (P[0] + r, yM), (0, -1), 1 * s * 1.2, "$M\\vec{g}$", side=(0.1, 0.1))
        arc(ax, B, 0.45, 60, 120, "φ", lr=0.68, size=0)
        axes_xy(ax, (-1.4, -3.3), (1, 0), (0, 1), L=0.9)
    finish(fig, ax, name)


rod_weights("t26_rod_two_weights", False)
rod_weights("t26_rod_two_weights_s0", True)


def rod_water(name, sol):
    fig, ax = canvas((5.0, 4.6))
    al = math.radians(35)
    A = (0.9, 0.06)
    L = 3.6
    u = (math.sin(al), math.cos(al))
    B = (A[0] + L * u[0], A[1] + L * u[1])
    L1 = L * math.sqrt(0.13)
    wl = A[1] + L1 * u[1]
    ground(ax, -0.6, 3.8, -0.12)
    vessel(ax, 0, 3.2, -0.12, 2.6, wl)
    rod(ax, A, B, w=0.13)
    hinge(ax, A)
    it(ax, A[0] - 0.12, A[1] + (0.08 if sol else 0.3), "A", ha="right", va="bottom", size=0)
    it(ax, B[0] - 0.15, B[1], "B", ha="right", size=0)
    if sol:
        s = 5.0
        pA = (A[0] + u[0] * L1 / 2, A[1] + u[1] * L1 / 2)
        pm = (A[0] + u[0] * L / 2, A[1] + u[1] * L / 2)
        f(ax, pA, (0, 1), 0.25 * s, "$\\vec{F}_A$", side=(-0.1, -0.1), ha="right")
        f(ax, pm, (0, -1), 0.09 * s, "$m\\vec{g}$", side=(0.1, 0.05))
        dot(ax, *pA, r=0.05)
        dot(ax, *pm, r=0.05)
        f(ax, A, (0, -1), 0.16 * s, "$\\vec{N}$", side=(0.12, 0.1))
        f(ax, (A[0] - 0.6, A[1]), (0, 1), 0.16 * s, "$\\vec{F}$", side=(-0.08, -0.1), ha="right", color=MUTED,
          lw=1.6)
        dl(ax, A, (A[0], 2.0))
        arc(ax, A, 0.6, 55, 90, "α", lr=0.85, size=0)
        axes_xy(ax, (-1.3, 1.6), (1, 0), (0, 1), L=0.8)
    finish(fig, ax, name)


rod_water("t26_rod_in_water", False)
rod_water("t26_rod_in_water_s0", True)


def compound(name, sol):
    fig, ax = canvas((5.6, 4.6) if sol else (5.0, 4.2))
    ground(ax, -0.8, 3.2)
    hatch_line(ax, 3.2, 0, 3.2, -1.0, side=1)
    AB = 3.6
    rod(ax, (0, 0.08), (AB, 0.08), w=0.16)
    r, Rb = 0.25, 0.55
    P = (AB + r, 3.0)
    ceiling(ax, P[0] - 0.7, P[0] + 0.7, 3.9)
    ax.add_patch(Polygon([(P[0] - 0.18, 3.9), (P[0] + 0.18, 3.9), (P[0] + 0.08, P[1]), (P[0] - 0.08, P[1])],
                         closed=True, fc=METAL, ec=INK, lw=1.3, zorder=5.5))
    ax.add_patch(Circle(P, Rb, fc="white", ec=INK, lw=LW, zorder=4))
    ax.add_patch(Circle(P, r, fc=FILL, ec=INK, lw=1.6, zorder=5))
    dot(ax, *P, r=0.05)
    wire(ax, (AB, 0.16), (AB, P[1]), lw=1.4)
    ym = 0.3
    wire(ax, (P[0] + Rb, P[1]), (P[0] + Rb, ym + 0.55), lw=1.4)
    block(ax, P[0] + Rb - 0.22, ym, 0.44, 0.55, None)
    it(ax, -0.15, 0.3, "A", ha="right", va="bottom", size=0)
    it(ax, AB + 0.15, 0.3, "B", ha="left", va="bottom", size=0)
    if not sol:
        it(ax, AB / 2, 0.35, "M", va="bottom", size=0)
        it(ax, P[0] + Rb + 0.35, ym + 0.27, "m", ha="left")
        arrow(ax, (P[0] - 1.3, P[1] + 0.55), (P[0] - r * 0.7, P[1] + r * 0.7), color=INK, lw=1.0, ms=11)
        it(ax, P[0] - 1.35, P[1] + 0.6, "r", ha="right", size=0)
        arrow(ax, (P[0] - 1.3, P[1] - 0.6), (P[0] - Rb * 0.75, P[1] - Rb * 0.66), color=INK, lw=1.0, ms=11)
        it(ax, P[0] - 1.35, P[1] - 0.6, "R", ha="right", size=0)
        finish(fig, ax, name)
        return
    s = 0.09
    f(ax, (0, 0.16), (0, 1), 1.1, "$\\vec{N}$", side=(0.1, -0.1))
    f(ax, (AB / 2, 0.08), (0, -1), 1.3, "$M\\vec{g}$", side=(0.1, 0.1))
    dot(ax, AB / 2, 0.08, r=0.05)
    f(ax, (AB, 0.16), (0, 1), 1.0, "$\\vec{T}_1$", side=(-0.08, -0.1), ha="right")
    f(ax, (AB, P[1]), (0, -1), 0.9, "$\\vec{T}_3$", side=(-0.08, 0.1), ha="right")
    f(ax, (P[0] + Rb, P[1]), (0, -1), 0.5, "$\\vec{T}_4$", side=(0.1, 0.1))
    f(ax, (P[0] + Rb, ym + 0.55), (0, 1), 0.5, "$\\vec{T}_2$", side=(0.1, -0.05))
    f(ax, (P[0] + Rb, ym), (0, -1), 0.5, "$m\\vec{g}$", side=(0.1, 0.1))
    arrow(ax, P, (P[0], P[1] + 1.1), color=INK, lw=2.0, ms=18, z=7)
    it(ax, P[0] + 0.3, P[1] + 0.85, "$\\vec{F}$", ha="left")
    axes_xy(ax, (-0.6, 2.4), (1, 0), (0, 1), L=0.8)
    finish(fig, ax, name)


compound("t26_block_compound_pulley", False)
compound("t26_block_compound_pulley_s0", True)

# Гладкий цилиндр между вертикальной стенкой и плоскостью под углом α = 30° к ней
CY = (1.0, (1.0 + 1.0 * math.cos(R30)) / math.sin(R30))


def cylinder(name, sol):
    fig, ax = canvas((4.4, 5.0))
    r = 1.0
    d = (math.sin(R30), math.cos(R30))
    Ltop = 5.3
    hatch_line(ax, 0, Ltop, 0, 0, side=1)
    hatch_line(ax, 0, 0, d[0] * Ltop, d[1] * Ltop, side=-1)
    ax.add_patch(Circle(CY, r, fc=FILL, ec=INK, lw=LW, zorder=3))
    arc(ax, (0, 0), 0.7, 60, 90, "α", lr=0.95, size=0)
    if not sol:
        it(ax, *CY, "m")
        finish(fig, ax, name)
        return
    dot(ax, *CY, r=0.05)
    s = 0.75
    f(ax, CY, (0, -1), 1 * s, "$m\\vec{g}$", side=(0.1, 0.1))
    f(ax, CY, (1, 0), math.sqrt(3) * s, "$\\vec{N}_2$", side=(-0.05, 0.25), ha="right", va="bottom")
    f(ax, CY, (-math.sqrt(3), 1), 2 * s, "$\\vec{N}_1$", side=(-0.08, 0.1), ha="right")
    dl(ax, CY, (CY[0] - 1.0, CY[1]))
    arc(ax, CY, 0.7, 150, 180, "α", lr=0.5, size=-1)
    f(ax, (0, CY[1]), (-1, 0), math.sqrt(3) * s * 0.6, "$\\vec{F}_д$", side=(0.0, -0.2), ha="center", va="top",
      color=MUTED, lw=1.6)
    axes_xy(ax, (2.4, 0.6), (1, 0), (0, 1), L=0.8)
    finish(fig, ax, name)


cylinder("t26_cylinder_two_planes", False)
cylinder("t26_cylinder_two_planes_s0", True)

# Треугольник сил для цилиндра
fig, ax = canvas((4.2, 3.0))
k = 1.5
S0, S1, S2 = (0, 0), (math.sqrt(3) * k, 0), (math.sqrt(3) * k, -k)
arrow(ax, S0, S1, color=INK, lw=2.0, ms=18)
arrow(ax, S1, S2, color=INK, lw=2.0, ms=18)
arrow(ax, S2, S0, color=INK, lw=2.0, ms=18)
ax.add_patch(Rectangle((S1[0] - 0.18, -0.18), 0.18, 0.18, fc="none", ec=INK, lw=1.0))
arc(ax, S0, 0.6, -30, 0, "α", lr=0.85, size=0)
it(ax, S1[0] / 2, 0.2, "$\\vec{N}_2$", va="bottom")
it(ax, S1[0] + 0.15, -k / 2, "$m\\vec{g}$", ha="left")
it(ax, S1[0] / 2 - 0.25, -k / 2 - 0.15, "$\\vec{N}_1$", ha="right", va="top")
finish(fig, ax, "t26_cylinder_two_planes_s1")


# Рычаг с грузами в воздухе и в воде
def lever_water():
    fig, ax = canvas((9.6, 4.6))
    x1, x2, dx = 0.8, 3.2, 0.4
    for X0, piv, wet, cap in ((0.0, x1, False, "Состояние 1"), (5.6, x1 - dx, True, "Состояние 2")):
        yb = 2.4
        wire(ax, (X0, yb), (X0 + x1 + x2, yb), lw=3.2)
        P = (X0 + piv, yb)
        ax.add_patch(Polygon([P, (P[0] - 0.22, yb - 0.38), (P[0] + 0.22, yb - 0.38)], closed=True, fc="white",
                             ec=INK, lw=1.6, zorder=4))
        hatch_line(ax, P[0] - 0.4, yb - 0.38, P[0] + 0.4, yb - 0.38, side=-1)
        it(ax, P[0] + 0.25, yb - 0.25, "O" if not wet else "O₁", ha="left", va="top", size=0)
        f(ax, P, (0, 1), 0.6, "$\\vec{N}$", side=(-0.1, -0.1), ha="right", lw=1.6)
        for xe, lab, fc in ((X0, "M", METAL), (X0 + x1 + x2, "m", FILL)):
            wire(ax, (xe, yb), (xe, 0.85), lw=1.2)
            block(ax, xe - 0.25, 0.35, 0.5, 0.5, None, fc=fc)
            f(ax, (xe, 0.35), (0, -1), 0.65 if lab == "M" else 0.4, f"${lab}\\vec{{g}}$", side=(0.1, 0.12), lw=1.6)
            if wet:
                vessel(ax, xe - 0.75, xe + 0.75, -0.55, 1.45, 1.2)
                f(ax, (xe - 0.15, 0.85), (0, 1), 0.4, "$\\vec{F}_A$", side=(-0.08, -0.05), ha="right", lw=1.6,
                  color=ACCENT)
        lx = "x₁" if not wet else "x₁ − Δx"
        rx = "x₂" if not wet else "x₂ + Δx"
        for xm in (X0, P[0], X0 + x1 + x2):
            dl(ax, (xm, yb + 0.1), (xm, yb + 1.25), lw=0.8)
        dim(ax, (X0, yb + 1.1), (P[0], yb + 1.1), lx, off=(0, 0.05))
        dim(ax, (P[0], yb + 1.1), (X0 + x1 + x2, yb + 1.1), rx, off=(0, 0.05))
        txt(ax, X0 + (x1 + x2) / 2, -0.85, cap, va="top", size=-1, fontweight="bold")
    finish(fig, ax, "t26_lever_in_water_s0")


lever_water()


# ───────────── динамика: доски, блоки, наклонные ─────────────

def board_mu(name, sol):
    fig, ax = canvas((6.8, 4.4) if sol else (6.2, 2.4))
    ground(ax, -0.4, 5.6)
    block(ax, 0, 0, 5.0, 0.4, None, fc=METAL)
    it(ax, 0.3, 0.2, "M", ha="left", size=0)
    f(ax, (5.0, 0.2), (1, 0), 0.9, "$\\vec{F}$", side=(-0.3, 0.25), ha="center", va="bottom")
    if not sol:
        block(ax, 3.6, 0.4, 0.8, 0.5, None)
        it(ax, 4.0, 0.65, "m", size=0)
        dl(ax, (0, 0.4), (0, 1.15))
        dim(ax, (0, 1.05), (3.6, 1.05), "L", off=(0, 0.05))
        finish(fig, ax, name)
        return
    yb = 1.9                                   # брусок нарисован отдельно над доской
    block(ax, 3.6, yb, 0.8, 0.5, None)
    it(ax, 3.45, yb + 0.25, "m", ha="right", size=0)
    dl(ax, (3.6, 0.4), (3.6, yb))
    dl(ax, (4.4, 0.4), (4.4, yb))
    c = (4.0, yb + 0.25)
    f(ax, c, (0, 1), 0.8, "$\\vec{N}_1$", side=(0.1, -0.1), lw=1.6)
    f(ax, c, (0, -1), 0.75, "$m\\vec{g}$", side=(0.1, 0.0), lw=1.6)
    f(ax, (4.4, yb + 0.03), (1, 0), 0.6, "$\\vec{F}_{тр}$", side=(0.08, 0.05), va="bottom", lw=1.6)
    acc(ax, (2.3, yb + 0.9), (1, 0), 0.55, "$\\vec{a}_1$", side=(0.1, 0))
    f(ax, (4.0, 0.4), (0, -1), 0.75, None, lw=1.6)
    it(ax, 4.1, -0.25, "$\\vec{N}'_1$", ha="left", va="top")
    f(ax, (3.7, 0.4), (-1, 0), 0.6, "$\\vec{F}'_{тр}$", side=(-0.05, 0.15), ha="right", va="bottom", lw=1.6)
    f(ax, (1.6, 0.4), (0, 1), 0.9, "$\\vec{N}_2$", side=(0.1, -0.1), lw=1.6)
    f(ax, (1.6, 0.0), (0, -1), 0.8, "$M\\vec{g}$", side=(0.1, 0.1), lw=1.6)
    acc(ax, (0.2, 1.0), (1, 0), 0.55, "$\\vec{a}_2$", side=(0.1, 0))
    axes_xy(ax, (-1.2, 1.6), (1, 0), (0, 1), L=0.7)
    finish(fig, ax, name)


board_mu("t26_board_block_mu", False)
board_mu("t26_board_block_mu_s0", True)


def board_pulley(name, sol):
    fig, ax = canvas((7.0, 4.6) if sol else (6.2, 2.4))
    hatch_line(ax, 0, 0, 0, 1.6, side=1)
    ground(ax, 0, 6.2)
    r = 0.21
    P = (0.5, 0.6 - r)
    block(ax, 1.2, 0, 4.0, 0.35, None, fc=METAL)
    f(ax, (5.2, 0.17), (1, 0), 0.8, "$\\vec{F}$", side=(-0.3, 0.25), ha="center", va="bottom")
    if not sol:
        wire(ax, (0, P[1]), P, lw=1.4)
        block(ax, 4.5, 0.35, 0.6, 0.45, None)
        wire(ax, (P[0], 0.6), (4.5, 0.6), lw=1.2)
        wire(ax, (P[0], P[1] - r), (1.2, P[1] - r), lw=1.2)
        pul(ax, P, r)
        it(ax, 3.0, 0.17, "M", size=0)
        it(ax, 4.8, 0.95, "m", va="bottom", size=0)
        finish(fig, ax, name)
        return
    it(ax, 3.4, 0.17, "M", ha="left", size=0)
    yb = 1.9                                   # брусок нарисован отдельно над доской
    block(ax, 4.5, yb, 0.6, 0.45, None)
    it(ax, 4.42, yb + 0.5, "m", ha="right", va="bottom", size=0)
    dl(ax, (4.5, 0.35), (4.5, yb))
    dl(ax, (5.1, 0.35), (5.1, yb))
    c = (4.8, yb + 0.22)
    f(ax, (4.5, c[1]), (-1, 0), 0.8, "$\\vec{T}_1$", side=(-0.08, 0.0), ha="right", lw=1.6)
    f(ax, (5.1, yb + 0.03), (1, 0), 0.6, "$\\vec{F}_{тр1}$", side=(0.08, 0.05), va="bottom", lw=1.6)
    f(ax, c, (0, 1), 0.8, "$\\vec{N}_1$", side=(0.1, -0.1), lw=1.6)
    f(ax, c, (0, -1), 0.7, "$m\\vec{g}$", side=(0.1, 0.0), lw=1.6)
    acc(ax, (4.3, yb + 1.25), (-1, 0), 0.5, "$\\vec{a}$", side=(-0.1, 0), ha="right")
    f(ax, (4.6, 0.35), (-1, 0), 0.6, "$\\vec{F}'_{тр1}$", side=(-0.05, 0.15), ha="right", va="bottom", lw=1.6)
    f(ax, (4.95, 0.35), (0, -1), 0.75, None, lw=1.6)
    it(ax, 5.05, -0.25, "$\\vec{P}$", ha="left", va="top")
    f(ax, (1.2, 0.17), (-1, 0), 0.55, "$\\vec{T}_2$", side=(0.0, 0.2), ha="center", va="bottom", lw=1.6)
    f(ax, (1.9, 0.0), (-1, 0), 0.6, "$\\vec{F}_{тр2}$", side=(0.0, -0.2), ha="center", va="top", lw=1.6)
    f(ax, (3.0, 0.35), (0, 1), 1.0, "$\\vec{N}_2$", side=(0.1, -0.15), lw=1.6)
    f(ax, (3.0, 0.0), (0, -1), 0.9, "$M\\vec{g}$", side=(0.1, 0.1), lw=1.6)
    acc(ax, (0.9, 1.0), (1, 0), 0.5, "$\\vec{a}$", side=(0.1, 0))
    axes_xy(ax, (6.3, 2.5), (1, 0), (0, 1), L=0.7)
    finish(fig, ax, name)


board_pulley("t26_board_block_pulley", False)
board_pulley("t26_board_block_pulley_s0", True)


def two_blocks_table(name, sol):
    fig, ax = canvas((6.6, 6.0) if sol else (4.6, 4.8))
    ground(ax, -3.4, 0)
    hatch_line(ax, 0, 0, 0, -4.6, side=1)
    r = 0.25
    P = (0.25, 0.25)
    block(ax, -2.8, 0, 1.4, 0.8, None)
    wire(ax, (-1.4, 0.5), (0.25, 0.5), lw=1.2)
    xm = 0.5
    wire(ax, (xm, 0.25), (xm, -0.9), lw=1.2)
    pul(ax, P, r)
    block(ax, xm - 0.35, -1.5, 0.7, 0.6, None)
    vspring(ax, xm, -1.5, -3.3, coils=7, amp=0.14)
    block(ax, xm - 0.35, -3.9, 0.7, 0.6, None)
    if not sol:
        it(ax, -2.1, 0.4, "M", size=0)
        it(ax, xm + 0.5, -1.2, "m", ha="left", size=0)
        it(ax, xm + 0.5, -3.6, "m", ha="left", size=0)
        finish(fig, ax, name)
        return
    c = (-2.1, 0.4)
    f(ax, c, (0, 1), 0.9, "$\\vec{N}$", side=(0.1, -0.1), lw=1.6)
    f(ax, c, (0, -1), 0.9, "$M\\vec{g}$", side=(0.1, 0.0), lw=1.6)
    f(ax, (-2.8, 0.05), (-1, 0), 0.7, "$\\vec{F}_{тр}$", side=(-0.05, 0.08), ha="right", va="bottom", lw=1.6)
    f(ax, (-1.4, 0.5), (1, 0), 0.7, "$\\vec{T}_1$", side=(0.0, 0.2), ha="center", va="bottom", lw=1.6)
    acc(ax, (-3.0, 1.6), (1, 0), 0.7, "$\\vec{a}_1$", side=(0.1, 0))
    f(ax, (xm, -0.9), (0, 1), 0.7, "$\\vec{T}_2$", side=(0.12, -0.15), lw=1.6)
    f(ax, (xm - 0.15, -1.2), (0, -1), 0.75, None, lw=1.6)
    it(ax, xm - 0.45, -1.75, "$m\\vec{g}$", ha="right")
    f(ax, (xm + 0.12, -1.5), (0, -1), 0.55, None, lw=1.6)
    it(ax, xm + 0.4, -1.85, "$\\vec{F}_{упр2}$", ha="left")
    f(ax, (xm + 0.12, -3.3), (0, 1), 0.55, None, lw=1.6)
    it(ax, xm + 0.4, -2.95, "$\\vec{F}_{упр3}$", ha="left")
    f(ax, (xm, -3.9), (0, -1), 0.75, "$m\\vec{g}$", side=(0.12, 0.1), lw=1.6)
    acc(ax, (2.4, -0.9), (0, -1), 0.7, "$\\vec{a}_2$", side=(0.1, 0.1))
    acc(ax, (2.4, -3.2), (0, -1), 0.7, "$\\vec{a}_3$", side=(0.1, 0.1))
    axes_xy(ax, (-3.0, -1.5), (1, 0), (0, -1), L=0.9)
    finish(fig, ax, name)


two_blocks_table("t26_spring_two_blocks_table", False)
two_blocks_table("t26_spring_two_blocks_table_s0", True)


def incline(ax, x1, x2, al, fc="#e2e8f0"):
    """Наклонная плоскость-треугольник с прямым углом справа; возвращает вершину."""
    top = (x2, (x2 - x1) * math.tan(al))
    ax.add_patch(Polygon([(x1, 0), (x2, 0), top], closed=True, fc=fc, ec=INK, lw=LW, zorder=1))
    return top


def on_incline(al, s, h):
    """Точка на расстоянии s вдоль плоскости от нижней вершины (0, 0) и h по нормали."""
    return (s * math.cos(al) - h * math.sin(al), s * math.sin(al) + h * math.cos(al))


def spring_incline(name, sol):
    fig, ax = canvas((6.4, 4.4) if sol else (5.6, 3.6))
    al = R30
    ground(ax, -0.5, 5.8)
    top = incline(ax, 0, 5.0, al)
    arc(ax, (0, 0), 0.7, 0, 30, "α", lr=0.95, size=0)
    r = 0.2
    sp = 5.0 / math.cos(al) + 0.45
    P = on_incline(al, sp, r)
    wire(ax, top, P, lw=2.4)
    u = (math.cos(al), math.sin(al))
    nrm = (-math.sin(al), math.cos(al))
    b1, b2 = 2.0, 4.3
    w, h = 0.55, 0.34
    for s in (b1, b2):
        rblock(ax, on_incline(al, s, h / 2), w, h, al)
    spring_line(ax, on_incline(al, b1 + w / 2, h / 2), on_incline(al, b2 - w / 2, h / 2), coils=8, amp=0.09)
    wire(ax, on_incline(al, b2 + w / 2, r), on_incline(al, sp, r), lw=1.2)
    xM = P[0] + r
    wire(ax, (xM, P[1]), (xM, 1.7), lw=1.2)
    pul(ax, P, r)
    block(ax, xM - 0.22, 0.9, 0.44, 0.8, None)
    if not sol:
        finish(fig, ax, name)
        return
    c1, c2 = on_incline(al, b1, h / 2), on_incline(al, b2, h / 2)
    for c, lab in ((c1, "1"), (c2, "2")):
        f(ax, c, nrm, 0.75, "$\\vec{N}$", side=(-0.05, 0.12), ha="right", va="bottom", lw=1.6)
        f(ax, c, (0, -1), 0.8, "$m\\vec{g}$", side=(0.08, 0.0), lw=1.6)
    f(ax, on_incline(al, b1 + w / 2 - 0.1, h + 0.1), u, 0.5, None, lw=1.6)
    it(ax, *on_incline(al, b1 + 0.6, h + 0.45), "$\\vec{F}_{у1}$", size=0)
    f(ax, on_incline(al, b2 - w / 2 + 0.1, h + 0.1), (-u[0], -u[1]), 0.5, None, lw=1.6)
    it(ax, *on_incline(al, b2 - 0.7, h + 0.45), "$\\vec{F}_{у2}$", size=0)
    f(ax, on_incline(al, b2 + w / 2, r), u, 0.55, "$\\vec{T}_1$", side=(-0.1, 0.25), ha="center", va="bottom", lw=1.6)
    f(ax, (xM, 1.7), (0, 1), 0.65, "$\\vec{T}_2$", side=(0.1, -0.1), lw=1.6)
    f(ax, (xM, 1.0), (0, -1), 0.8, "$M\\vec{g}$", side=(0.1, 0.1), lw=1.6)
    acc(ax, on_incline(al, 0.6, 0.4), u, 0.6, "$\\vec{a}$", side=(0.0, 0.2), ha="center", va="bottom")
    acc(ax, (xM + 0.75, 2.2), (0, -1), 0.6, "$\\vec{a}$", side=(0.1, 0.1))
    axes_xy(ax, on_incline(al, 0.6, 1.9), u, nrm, L=0.7)
    finish(fig, ax, name)


spring_incline("t26_spring_incline", False)
spring_incline("t26_spring_incline_s0", True)


def load_block(name, sol):
    fig, ax = canvas((6.2, 4.8) if sol else (3.4, 4.4))
    ceiling(ax, -0.7, 0.7, 4.0)
    P = (0, 3.0)
    r = 0.5
    wire(ax, (0, 4.0), P, lw=1.4)
    wire(ax, (-r, P[1]), (-r, 1.3), lw=1.2)
    wire(ax, (r, P[1]), (r, 0.9), lw=1.2)
    pul(ax, P, r)
    block(ax, -r - 0.4, 0.7, 0.8, 0.6, None)
    block(ax, r - 0.4, 0.3, 0.8, 0.6, None)
    block(ax, r - 0.2, 0.9, 0.4, 0.3, None, fc=METAL)
    if not sol:
        it(ax, -r, 1.0, "M", size=0)
        it(ax, r, 0.6, "M", size=0)
        it(ax, r + 0.3, 1.05, "m", ha="left", size=0)
        finish(fig, ax, name)
        return
    f(ax, (-r, 1.3), (0, 1), 0.9, "$\\vec{T}_1$", side=(-0.1, -0.15), ha="right", lw=1.6)
    f(ax, (-r, 0.7), (0, -1), 0.9, "$M\\vec{g}$", side=(-0.1, 0.1), ha="right", lw=1.6)
    acc(ax, (-1.6, 0.8), (0, 1), 0.6, "$\\vec{a}_1$", side=(-0.1, -0.1), ha="right")
    f(ax, (r + 0.25, 0.9), (0, 1), 0.9, "$\\vec{T}_2$", side=(0.1, -0.15), lw=1.6)
    f(ax, (r, 0.3), (0, -1), 1.05, "$(M + m)\\vec{g}$", side=(0.1, 0.15), lw=1.6)
    acc(ax, (1.5, 1.1), (0, -1), 0.6, "$\\vec{a}_2$", side=(0.1, 0.1))
    # отдельно — груз m
    X = 3.6
    block(ax, X - 0.3, 1.0, 0.6, 0.4, None, fc=METAL)
    f(ax, (X, 1.2), (0, 1), 0.9, "$\\vec{N}$", side=(0.1, -0.1), lw=1.6)
    f(ax, (X, 1.2), (0, -1), 1.0, "$m\\vec{g}$", side=(0.1, 0.1), lw=1.6)
    acc(ax, (X + 1.0, 1.6), (0, -1), 0.6, "$\\vec{a}_2$", side=(0.1, 0.1))
    axes_xy(ax, (X + 2.0, -0.4), None, (0, 1), Ly=1.0)
    caption(ax, X, -0.1, "груз m")
    finish(fig, ax, name)


load_block("t26_load_on_block", False)
load_block("t26_load_on_block_s0", True)


def rest_min(name, sol):
    fig, ax = canvas((6.4, 4.0) if sol else (5.6, 3.4))
    al = R30
    ground(ax, -0.5, 5.6)
    Ls = 5.0
    top = on_incline(al, Ls, 0)
    wire(ax, (0, 0), top, lw=LW)
    wire(ax, top, (top[0], 0), lw=1.6)
    arc(ax, (0, 0), 0.7, 0, 30, "α", lr=0.95, size=0)
    r = 0.22
    P = on_incline(al, Ls + 0.4, r)
    wire(ax, top, P, lw=2.4)
    sb, w, h = 2.2, 0.9, 0.55
    c = on_incline(al, sb, h / 2)
    rblock(ax, c, w, h, al)
    wire(ax, on_incline(al, sb + w / 2, r), on_incline(al, Ls + 0.4, r), lw=1.2)
    xm = P[0] + r
    wire(ax, (xm, P[1]), (xm, 1.4), lw=1.2)
    pul(ax, P, r)
    block(ax, xm - 0.18, 0.8, 0.36, 0.6, None)
    u = (math.cos(al), math.sin(al))
    nrm = (-math.sin(al), math.cos(al))
    if not sol:
        it(ax, *c, "M", size=0)
        it(ax, xm + 0.3, 1.1, "m", ha="left", size=0)
        p = on_incline(al, 1.2, 0)
        wire(ax, p, (p[0] - 0.5, p[1] + 0.25), lw=0.9)
        it(ax, p[0] - 0.55, p[1] + 0.3, "μ", ha="right", va="bottom", size=0)
        finish(fig, ax, name)
        return
    f(ax, c, nrm, 0.9, "$\\vec{N}$", side=(-0.05, 0.12), ha="right", va="bottom", lw=1.6)
    f(ax, c, (0, -1), 1.0, "$M\\vec{g}$", side=(0.1, 0.0), lw=1.6)
    f(ax, on_incline(al, sb - w / 2, 0.06), (-u[0], -u[1]), 0.55, "$\\vec{F}_{тр}$", side=(-0.1, 0.05), ha="right",
      lw=1.6)
    f(ax, on_incline(al, sb + w / 2, r), u, 0.8, "$\\vec{T}_1$", side=(-0.2, 0.25), ha="center", va="bottom", lw=1.6)
    f(ax, (xm, 1.4), (0, 1), 0.6, "$\\vec{T}_2$", side=(0.1, -0.1), lw=1.6)
    f(ax, (xm, 0.8), (0, -1), 0.6, "$m\\vec{g}$", side=(0.1, 0.1), lw=1.6)
    axes_xy(ax, on_incline(al, 0.3, 1.5), u, nrm, L=0.7, xl="x₁", yl="y₁")
    axes_xy(ax, (xm + 1.0, 1.8), None, (0, -1), Ly=0.8, yl="y₂")
    finish(fig, ax, name)


rest_min("t26_incline_rest_min_mass", False)
rest_min("t26_incline_rest_min_mass_s0", True)


def wedge(name, sol):
    fig, ax = canvas((6.6, 4.0) if sol else (5.8, 3.0))
    al = R30
    ground(ax, -0.4, 5.8)
    top = incline(ax, 0, 5.0, al, fc=FILL)
    arc(ax, (0, 0), 0.8, 0, 30, "α", lr=1.05, size=0)
    sb, w, h = 3.4, 0.6, 0.36
    c = on_incline(al, sb, h / 2)
    rblock(ax, c, w, h, al, fc=METAL)
    u = (math.cos(al), math.sin(al))
    nrm = (-math.sin(al), math.cos(al))
    f(ax, (5.0, 0.9), (1, 0), 0.9, "$\\vec{F}$", side=(-0.35, 0.25), ha="center", va="bottom")
    if not sol:
        it(ax, 3.8, 0.9, "M", size=0)
        it(ax, *on_incline(al, sb, h + 0.25), "m", size=0)
        finish(fig, ax, name)
        return
    it(ax, 1.8, 0.35, "M", size=0)
    f(ax, c, nrm, 0.9, "$\\vec{N}_1$", side=(-0.05, 0.12), ha="right", va="bottom", lw=1.6)
    f(ax, c, (0, -1), 0.85, "$m\\vec{g}$", side=(-0.1, -0.1), ha="right", lw=1.6)
    f(ax, on_incline(al, sb + w / 2, 0.05), u, 0.7, "$\\vec{F}_{тр1}$", side=(0.0, 0.25), ha="center", va="bottom",
      lw=1.6)
    p = on_incline(al, sb - 0.1, 0)
    f(ax, p, (-nrm[0], -nrm[1]), 0.8, "$\\vec{P}$", side=(0.1, -0.05), lw=1.6)
    f(ax, on_incline(al, sb - w / 2, 0), (-u[0], -u[1]), 0.7, "$\\vec{F}_{тр2}$", side=(-0.05, -0.1), ha="right",
      va="top", lw=1.6)
    cm = (4.35, 0.75)
    f(ax, cm, (0, 1), 1.0, None, lw=1.6)
    it(ax, cm[0] - 0.1, cm[1] + 1.0, "$\\vec{N}_2$", ha="right")
    f(ax, cm, (0, -1), 0.6, "$M\\vec{g}$", side=(0.1, 0.1), lw=1.6)
    dot(ax, *cm, r=0.05)
    acc(ax, (5.3, 2.6), (1, 0), 0.6, "$\\vec{a}$", side=(0.1, 0))
    axes_xy(ax, (-0.9, -0.7), (1, 0), (0, 1), L=0.8)
    finish(fig, ax, name)


wedge("t26_wedge_block", False)
wedge("t26_wedge_block_s0", True)


# ───────────── движение по окружности ─────────────

def disk_spring(name, friction_out):
    fig, ax = canvas((6.2, 3.8))
    wire(ax, (0, -1.0), (0, 1.5), lw=4)
    ax.add_patch(Arc((0, 1.25), 0.7, 0.22, theta1=200, theta2=520, color=INK, lw=1.4))
    arrow(ax, (0.3, 1.22), (0.36, 1.3), color=INK, lw=1.4, ms=12)
    it(ax, -0.4, 1.35, "ν", ha="right", size=0)
    ax.add_patch(Rectangle((0, -0.35), 4.0, 0.35, fc="white", ec=INK, lw=1.8, zorder=2))
    ax.add_patch(Rectangle((-1.0, -0.35), 1.0, 0.35, fc="none", ec=INK, lw=1.4, ls=DASH, zorder=2))
    c = (3.0, 0.35)
    block(ax, 2.6, 0, 0.8, 0.7, None, fc=METAL)
    wire(ax, (0, c[1]), (0.25, c[1]), lw=1.5)
    spring_line(ax, (0.25, c[1]), (2.6, c[1]), coils=6, amp=0.16)
    f(ax, c, (0, 1), 1.0, "$\\vec{N}$", side=(0.1, -0.1), lw=1.6)
    f(ax, c, (0, -1), 1.1, "$m\\vec{g}$", side=(0.1, 0.1), lw=1.6)
    f(ax, (2.6, 0.6), (-1, 0), 0.9, None, lw=1.6)
    it(ax, 2.1, 0.75, "$\\vec{F}_{упр}$", va="bottom", size=0)
    if friction_out:
        f(ax, (3.4, 0.03), (1, 0), 0.6, "$\\vec{F}_{тр}$", side=(0.1, 0.05), va="bottom", lw=1.6)
    else:
        f(ax, (2.6, 0.03), (-1, 0), 0.6, None, lw=1.6)
        it(ax, 2.3, -0.45, "$\\vec{F}_{тр}$", va="top", size=0)
    acc(ax, (2.4, 1.55), (-1, 0), 0.8, "$\\vec{a}_ц$", side=(-0.1, 0), ha="right")
    axes_xy(ax, (5.4, -0.9), (-1, 0), (0, 1), L=1.0, Ly=1.8)
    finish(fig, ax, name)


disk_spring("t26_spring_on_disk_s0", True)
disk_spring("t26_spring_on_disk_s1", False)


def hill(name, sol):
    fig, ax = canvas((5.6, 5.0) if sol else (4.8, 4.4))
    Rr = 3.0
    ax.add_patch(Arc((0, 0), 2 * Rr, 2 * Rr, theta1=0, theta2=180, color=INK, lw=1.8))
    ax.add_patch(Arc((0, 0), 2 * Rr, 1.2, theta1=180, theta2=360, color=INK, lw=1.4))
    ax.add_patch(Arc((0, 0), 2 * Rr, 1.2, theta1=0, theta2=180, color=INK, lw=1.0, ls=DASH))
    hx = 0.8 * Rr
    rr = 0.6 * Rr
    ax.add_patch(Arc((0, hx), 2 * rr, 0.6, theta1=180, theta2=360, color=INK, lw=1.4))
    ax.add_patch(Arc((0, hx), 2 * rr, 0.6, theta1=0, theta2=180, color=INK, lw=1.0, ls=DASH))
    dl(ax, (0, -1.0), (0, Rr + 0.8))
    Pt = (rr, hx)
    O = (0, 0)
    dot(ax, *O, r=0.05)
    it(ax, -0.12, -0.1, "O", ha="right", va="top", size=0)
    wire(ax, O, Pt, lw=1.2)
    dl(ax, O, (Rr, 0), color=INK, lw=0.9)
    it(ax, 0.55 * Pt[0] + 0.15, 0.55 * Pt[1] - 0.05, "R", ha="left", va="top", size=0)
    arc(ax, O, 0.55, 0, math.degrees(math.atan2(hx, rr)), "α", lr=0.78, size=-1)
    dot(ax, *Pt, r=0.07)
    dim(ax, (-0.3, 0.02), (-0.3, hx), "x", off=(-0.12, 0), ha="right", va="center")
    if sol:
        dot(ax, 0, hx, r=0.05)
        dl(ax, (0, hx), Pt, color=INK, lw=0.9)
        it(ax, rr / 2, hx + 0.08, "r", va="bottom", size=0)
        s = 1.0
        f(ax, Pt, (0.6, 0.8), 1.0 * s, "$\\vec{N}$", side=(0.08, 0.05), lw=1.6)
        f(ax, Pt, (-0.8, 0.6), 0.8 * s, "$\\vec{F}_{тр}$", side=(-0.05, 0.12), ha="right", va="bottom", lw=1.6)
        f(ax, Pt, (0, -1), 1.28 * s, "$m\\vec{g}$", side=(0.1, 0.1), lw=1.6)
        acc(ax, (Pt[0] - 0.15, Pt[1] - 0.45), (-1, 0), 0.7, "$\\vec{a}$", side=(-0.1, 0), ha="right")
        axes_xy(ax, (Pt[0] + 1.6, hx - 2.0), (-1, 0), (0, 1), L=0.7)
    finish(fig, ax, name)


hill("t26_bike_hill", False)
hill("t26_bike_hill_s0", True)


def hemisphere(name, after):
    fig, ax = canvas((6.4, 4.0))
    Rr = 3.0
    ca = 2 / 3
    al = math.acos(ca)
    D = (Rr * math.sin(al), Rr * ca)
    ground(ax, -3.8, 4.6)
    ax.add_patch(Arc((0, 0), 2 * Rr, 2 * Rr, theta1=0, theta2=180, color=INK, lw=LW))
    wire(ax, (0, 0), (0, Rr), lw=1.0, color=INK)
    wire(ax, (0, 0), D, lw=1.0, color=INK)
    arc(ax, (0, 0), 0.7, 90 - math.degrees(al), 90, "α", lr=0.95, size=-1)
    rblock(ax, (0, Rr + 0.12), 0.45, 0.24, 0, fc=FILL)
    it(ax, 0, Rr + 0.45, "m", va="bottom", size=0)
    tang = (math.cos(al), -math.sin(al))
    rblock(ax, (D[0] + 0.12 * math.sin(al), D[1] + 0.12 * ca), 0.4, 0.24, -al, fc=FILL)
    if not after:
        dl(ax, (0, D[1]), D)
        dim(ax, (-0.3, 0.02), (-0.3, D[1]), "h", off=(-0.12, 0), ha="right", va="center")
        f(ax, D, (math.sin(al), ca), 0.9, "$\\vec{N}$", side=(0.08, 0.05), lw=1.6)
        f(ax, D, (0, -1), 1.0, "$m\\vec{g}$", side=(-0.1, 0.05), ha="right", lw=1.6)
        acc(ax, D, (-math.sin(al), -ca), 0.9, "$\\vec{a}_ц$", side=(-0.1, 0.05), ha="right")
        acc(ax, (D[0] + 0.9, D[1] + 0.6), tang, 0.7, "$\\vec{v}$", side=(0.1, 0.05))
        axes_xy(ax, (-3.6, 2.8), tang, (-math.sin(al), -ca), L=0.8)
        finish(fig, ax, name)
        return
    v, k = math.sqrt(2 * 10 * 2.5 / 3), Rr / 2.5
    vx, vy = v * ca, v * math.sin(al)
    tt = [i / 50 * 0.36 for i in range(51)]
    ax.plot([D[0] + k * vx * t for t in tt], [max(0, D[1] - k * (vy * t + 5 * t * t)) for t in tt], color=MUTED, lw=1.2,
            ls=DASH)
    s = 0.33
    p0 = (D[0] + 0.15, D[1] + 0.25)
    arrow(ax, p0, (p0[0] + vx * s, p0[1]), color=ACCENT, lw=1.6, ms=14)
    arrow(ax, p0, (p0[0], p0[1] - vy * s), color=ACCENT, lw=1.6, ms=14)
    arrow(ax, p0, (p0[0] + vx * s, p0[1] - vy * s), color=ACCENT, lw=2.0, ms=16)
    dl(ax, (p0[0] + vx * s, p0[1]), (p0[0] + vx * s, p0[1] - vy * s))
    dl(ax, (p0[0], p0[1] - vy * s), (p0[0] + vx * s, p0[1] - vy * s))
    it(ax, p0[0] + vx * s / 2, p0[1] + 0.12, "$\\vec{v}_{0x}$", va="bottom", size=0)
    it(ax, p0[0] - 0.08, p0[1] - vy * s / 2, "$\\vec{v}_{0y}$", ha="right", size=0)
    it(ax, p0[0] + vx * s + 0.1, p0[1] - vy * s - 0.05, "$\\vec{v}_0$", ha="left", va="top", size=0)
    arc(ax, p0, 0.45, -math.degrees(al), 0, "α", lr=0.65, size=-1)
    axes_xy(ax, p0, (1, 0), (0, -1), L=1.9, Ly=1.2)
    dim(ax, (4.1, 0.02), (4.1, D[1]), "h", off=(0.12, 0), ha="left", va="center")
    dl(ax, (p0[0] + 1.9, D[1]), (4.3, D[1]))
    f(ax, (-3.2, 3.0), (0, -1), 0.7, "$\\vec{g}$", side=(0.1, 0.25), color=MUTED, lw=1.6)
    finish(fig, ax, name)


hemisphere("t26_hemisphere_fall_time_s0", False)
hemisphere("t26_hemisphere_fall_time_s1", True)

# Тело на вращающемся диске: трение покоя направлено к оси
fig, ax = canvas((5.0, 3.0))
ground(ax, -2.6, 2.0)
dl(ax, (-2.3, -0.6), (-2.3, 2.0), color=INK)
ax.add_patch(Arc((-2.3, 1.7), 0.7, 0.22, theta1=200, theta2=520, color=INK, lw=1.4))
arrow(ax, (-2.0, 1.67), (-1.94, 1.75), color=INK, lw=1.4, ms=12)
it(ax, -2.75, 1.75, "ω", ha="right", size=0)
txt(ax, -2.3, -0.75, "ось", va="top", size=-2)
block(ax, -0.5, 0, 1.0, 0.6, None)
f(ax, (0, 0.3), (0, 1), 1.0, "$\\vec{N}$", side=(0.1, -0.1), lw=1.6)
f(ax, (0, 0.3), (0, -1), 1.0, "$m\\vec{g}$", side=(0.1, 0.1), lw=1.6)
f(ax, (-0.5, 0.04), (-1, 0), 0.8, "$\\vec{F}_{тр}$", side=(-0.05, 0.08), ha="right", va="bottom", lw=1.6)
acc(ax, (-0.1, 1.6), (-1, 0), 0.7, "$\\vec{a}_ц$", side=(-0.1, 0), ha="right")
finish(fig, ax, "t26_disk_friction_s0")
print("ok")
