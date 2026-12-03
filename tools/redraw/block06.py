"""Блок 6: ЕГЭ №23–25 (условия и рисунки к решениям). Результат — tools/redraw/preview/ (имена как в images/)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import (ACCENT, FILL, FONT, INK, LW, METAL, MUTED, Arc, Circle, Ellipse, Polygon, Rectangle,  # noqa: E402
                 arrow, battery, canvas, cap, dim, diode, dot, finish, force, hatch_line, meter, out, resistor,
                 term, txt, wire)
from style import Plot, _num  # noqa: E402


def rng(a, b, s):
    n = round((b - a) / s)
    return [round(a + i * s, 6) for i in range(n + 1)]


def it(ax, x, y, s, ha="center", va="center", size=1, **kw):
    """Курсивная подпись (обозначение величины)."""
    txt(ax, x, y, s, ha=ha, va=va, size=size, style="italic", **kw)


def spring2(ax, p1, p2, coils=7, amp=0.13, lead=0.15, lw=1.7, color=INK, ls="-"):
    """Пружина между двумя точками."""
    L = math.dist(p1, p2)
    ux, uy = (p2[0] - p1[0]) / L, (p2[1] - p1[1]) / L
    nx, ny = -uy, ux
    pts = [p1, (p1[0] + ux * lead, p1[1] + uy * lead)]
    body = L - 2 * lead
    for i in range(coils * 2):
        s = lead + body * (i + 0.5) / (coils * 2)
        a = amp if i % 2 == 0 else -amp
        pts.append((p1[0] + ux * s + nx * a, p1[1] + uy * s + ny * a))
    pts += [(p2[0] - ux * lead, p2[1] - uy * lead), p2]
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, lw=lw, ls=ls, zorder=2)


def cross(ax, x, y, r=0.17, color=INK):
    """⊗ — вектор от наблюдателя."""
    ax.add_patch(Circle((x, y), r, fc="white", ec=color, lw=1.6, zorder=4))
    d = r * 0.7
    ax.plot([x - d, x + d], [y - d, y + d], color=color, lw=1.6, zorder=5)
    ax.plot([x - d, x + d], [y + d, y - d], color=color, lw=1.6, zorder=5)


def odot(ax, x, y, r=0.17, color=INK):
    """⊙ — вектор к наблюдателю."""
    ax.add_patch(Circle((x, y), r, fc="white", ec=color, lw=1.6, zorder=4))
    dot(ax, x, y, r=0.055, color=color)


def mid_arrow(ax, p1, p2, frac=0.55, color=ACCENT, ms=20):
    m = (p1[0] + (p2[0] - p1[0]) * frac, p1[1] + (p2[1] - p1[1]) * frac)
    e = (m[0] + (p2[0] - p1[0]) * 0.01, m[1] + (p2[1] - p1[1]) * 0.01)
    arrow(ax, m, e, color=color, lw=0, ms=ms)


def ray(ax, p1, p2, frac=0.55, dashed=False):
    wire(ax, p1, p2, color=ACCENT, lw=LW, ls=(0, (5, 4)) if dashed else "-")
    if not dashed:
        mid_arrow(ax, p1, p2, frac)


def star(ax, x, y, label=None, dx=0.12, dy=0.12, ha="left", va="bottom"):
    ax.plot(x, y, marker=(8, 2, 0), ms=13, color=INK, mew=1.6, zorder=7)
    dot(ax, x, y, r=0.045)
    if label:
        it(ax, x + dx, y + dy, label, ha=ha, va=va)


def half_v(ax, x, y_cut, y_end, lw=2.2):
    wire(ax, (x, y_cut), (x, y_end), lw=lw)
    arrow(ax, (x, y_cut + (y_end - y_cut) * 0.7), (x, y_end), lw=lw, ms=18)


def lens_v(ax, x, y1, y2, lw=2.2):
    """Тонкая собирающая линза — отрезок со стрелками наружу."""
    ym = (y1 + y2) / 2
    arrow(ax, (x, ym), (x, y2), lw=lw, ms=18)
    arrow(ax, (x, ym), (x, y1), lw=lw, ms=18)


# ═════════════ ЕГЭ №23 ═════════════

# p(T) в запаянном сосуде: прямая через начало координат, p = 2·10⁴ Па при 300 К
p = Plot((290, 340), (1.8, 2.4), size=(6.6, 4.4), x0=290, y0=1.8, grid_x=rng(290, 330, 10),
         grid_y=rng(1.8, 2.4, 0.2), aspect="auto")
p.axes("T, К", "p, 10⁴ Па", origin=None)
p.xticks([290, 300, 310, 320, 330])
p.yticks([1.8, 2.0, 2.2, 2.4], ["1,8", "2,0", "2,2", "2,4"])
p.line([(290, 2.0 * 290 / 300), (336, 2.0 * 336 / 300)])
p.finish(out("t23_pT_graph_moles"))


def psat_plot(name, a, b, tmax, ylim, ystep, ylab_step, xlab_step, xgrid, point=None):
    """Давление насыщенного пара pнп(t) = a·e^(bt), гПа."""
    p = Plot((0, tmax), (0, ylim), size=(6.2, 5.6), grid_x=rng(0, tmax, xgrid), grid_y=rng(0, ylim, ystep),
             aspect="auto")
    p.axes("t, °C", "pн.п., гПа")
    p.xticks(rng(xlab_step, tmax, xlab_step))
    p.yticks(rng(ylab_step, ylim, ylab_step))
    t_end = min(tmax + 1.5, math.log(ylim / a) / b)
    p.curve(lambda t: a * math.exp(b * t), 0, t_end)
    if point:
        t0 = point
        y0 = a * math.exp(b * t0)
        p.guide(t0, y0)
        p.point(t0, y0)
        p.ax.text(t0, -ylim * 0.012, "", ha="center")
    p.finish(out(name))
    return p


# Влажность после испарения воды в вакууме: при 36 °C pнп = 70 гПа (так в решении)
B1 = math.log(70 / 8) / 36
psat_plot("t23_vacuum_humidity", 8, B1, 40, 120, 10, 10, 10, 5, point=36)

# Масса пара в комнате: при 16 °C pнп = 20 гПа (2 кПа)
B2 = math.log(4) / 24
psat_plot("t23_room_vapor_mass", 20 / math.exp(16 * B2), B2, 40, 84, 4, 20, 10, 2)

# p ~ V: прямая через начало координат, 1 → 2
p = Plot((0, 3.6), (0, 3.6), size=(5.2, 4.6), aspect="auto")
p.axes("V", "p")
p.line([(0, 0), (1, 1)], color=MUTED, lw=1.2, dashed=True)
p.line([(1, 1), (3, 3)])
p.arrow_mid((1, 1), (3, 3))
p.guide(1, 1)
p.guide(3, 3)
p.xticks([1, 3], ["V₁", "V₂"], mark=False)
p.yticks([1, 3], ["p₁", "p₂"], mark=False)
p.point(1, 1, "1", dx=-0.1, dy=0.08, ha="right", color=INK)
p.point(3, 3, "2", dx=0.0, dy=0.1, ha="center", color=INK)
p.finish(out("t23_pV_line_work"))

# ═════════════ ЕГЭ №24 ═════════════


def bottle(ax, vertical=True):
    """Бутылка с пробкой в горлышке. Возвращает центр пробки."""
    pts = [(-0.8, 0), (-0.8, 1.7), (-0.32, 2.3), (-0.32, 3.4)]
    right = [(-x, y) for x, y in pts[::-1]]
    outline = pts + right
    if not vertical:
        outline = [(-y, x) for x, y in outline]
    xs, ys = zip(*outline)
    ax.plot(xs, ys, color=INK, lw=LW, zorder=3)
    ax.plot([outline[0][0], outline[-1][0]], [outline[0][1], outline[-1][1]], color=INK, lw=LW, zorder=3)
    if vertical:
        ax.add_patch(Rectangle((-0.3, 3.0), 0.6, 0.55, fc=MUTED, ec=INK, lw=1.6, zorder=4))
        return (0, 3.27)
    ax.add_patch(Rectangle((-3.55, -0.3), 0.55, 0.6, fc=MUTED, ec=INK, lw=1.6, zorder=4))
    return (-3.27, 0)


fig, ax = canvas((3.6, 5.0))
cx, cy = bottle(ax, True)
force(ax, -0.12, 3.0, 0, -1.0, None, color=ACCENT)
force(ax, 0.12, 3.0, 0, -1.0, None, color=ACCENT)
txt(ax, -0.42, 2.55, "$m\\vec{g}$", ha="right", size=1)
txt(ax, 0.42, 2.55, "$\\vec{F}_{тр}$", ha="left", size=1)
it(ax, 0, 3.95, "$p_0$")
it(ax, 0, 0.8, "$p_2$")
finish(fig, ax, "t24_bottle_cork_s0")

fig, ax = canvas((5.6, 2.6))
cx, cy = bottle(ax, False)
force(ax, -3.55, 0, -1.0, 0, "$\\vec{F}$", lx=0.05, ly=0.3, ha="left", va="bottom", color=ACCENT)
force(ax, -3.0, 0, 1.0, 0, None, color=ACCENT)
txt(ax, -2.5, 0.45, "$\\vec{F}_{тр}$", va="bottom", size=1)
it(ax, -4.3, -0.45, "$p_0$")
it(ax, -0.8, 0, "$p_1$")
finish(fig, ax, "t24_bottle_cork_s1")


def cycle(name, sol):
    """Изобара 1→2 (V₂ = 2V₁), изохора 2→3, адиабата 3→1 (одноатомный газ: pV^(5/3) = const)."""
    p1, V1, V2 = 3.0, 1.0, 2.0
    p3 = p1 * (V1 / V2) ** (5 / 3)
    p = Plot((0, 2.6), (0, 3.6), size=(5.2, 4.8), aspect="auto")
    p.axes("V", "p")
    p.line([(V1, p1), (V2, p1)])
    p.line([(V2, p1), (V2, p3)])
    p.curve(lambda v: p1 * (V1 / v) ** (5 / 3), V2, V1)
    p.arrow_mid((V1, p1), (V2, p1))
    p.arrow_mid((V2, p1), (V2, p3))
    vm = 1.45
    p.arrow_mid((vm + 0.01, p1 * (V1 / (vm + 0.01)) ** (5 / 3)), (vm, p1 * (V1 / vm) ** (5 / 3)), frac=0.5)
    p.point(V1, p1, "1", dx=-0.06, dy=0.08, ha="right", color=INK)
    p.point(V2, p1, "2", dx=0.06, dy=0.08, color=INK)
    p.point(V2, p3, "3", dx=0.08, dy=-0.05, va="top", color=INK)
    if sol:
        p.guide(V1, p1)
        p.guide(V2, p3, to_y=False)
        p.xticks([V1, V2], ["V₁", "V₂ = V₃"], mark=False)
        p.yticks([p1], ["p₁ = p₂"], mark=False)
    p.finish(out(name))


cycle("t24_cycle_work_ratio", False)
cycle("t24_cycle_efficiency", False)
cycle("t24_cycle_work_ratio_s0", True)

# ═════════════ ЕГЭ №25 ═════════════


def plates_h(ax, x1, x2, y, sign, h=0.22):
    """Горизонтальная пластина конденсатора с зарядами."""
    ax.add_patch(Rectangle((x1, y - h / 2), x2 - x1, h, fc=METAL, ec=INK, lw=1.6, zorder=3))
    n = int((x2 - x1) / 0.45)
    for i in range(n):
        x = x1 + (x2 - x1) * (i + 0.5) / n
        txt(ax, x, y, sign, size=0, fontweight="bold")


# Капелька ртути: верхняя пластина «−», нижняя «+», поле вверх, qE уравновешивает mg
fig, ax = canvas((5.2, 3.6))
plates_h(ax, 0, 4, 2.4, "−")
plates_h(ax, 0, 4, 0, "+")
ax.add_patch(Circle((2, 1.2), 0.14, fc=INK, zorder=5))
force(ax, 2, 1.32, 0, 0.75, "$q\\vec{E}$", lx=0.1, ly=-0.1, color=ACCENT)
force(ax, 2, 1.08, 0, -0.75, "$m\\vec{g}$", lx=0.1, ly=0.12, color=ACCENT)
it(ax, 2.35, 1.2, "q", ha="left")
force(ax, 4.6, 0.6, 0, 1.1, "$\\vec{E}$", lx=0.1, ly=-0.1, color=INK, lw=1.8)
dim(ax, (-0.35, 0.11), (-0.35, 2.29), "d", off=(-0.15, 0), ha="right", va="center")
arrow(ax, (5.3, 2.4), (5.3, 0.2), color=MUTED, lw=1.2, ms=12)
it(ax, 5.42, 0.25, "y", ha="left", color=MUTED)
finish(fig, ax, "t25_mercury_drop_s0")

# Четыре конденсатора: (C₁ ∥ C₃) последовательно с (C₂ ∥ C₄)
fig, ax = canvas((4.6, 3.2))
Y1, Y2 = 2.6, 1.2
wire(ax, (0, 0), (0, Y1), (0.9, Y1))
wire(ax, (1.1, Y1), (2.9, Y1))
wire(ax, (3.1, Y1), (4, Y1), (4, 0), (2.09, 0))
wire(ax, (0, Y2), (0.9, Y2))
wire(ax, (1.1, Y2), (2.9, Y2))
wire(ax, (3.1, Y2), (4, Y2))
wire(ax, (2, Y1), (2, Y2))
wire(ax, (0, 0), (1.91, 0))
for x, y, nm in ((1, Y1, "$C_1$"), (3, Y1, "$C_2$"), (1, Y2, "$C_3$"), (3, Y2, "$C_4$")):
    cap(ax, x, y, h=0.55)
    it(ax, x + 0.15, y + 0.32, nm, ha="left", va="bottom")
for q in ((2, Y1), (2, Y2), (0, Y2), (4, Y2)):
    dot(ax, *q)
battery(ax, 2, 0)
it(ax, 2.2, -0.3, "ℰ, r", ha="left", va="top")
finish(fig, ax, "t25_four_capacitors")


def deflect(name, sol):
    """Частица влетает посередине между пластинами (верхняя «+», нижняя «−»)."""
    fig, ax = canvas((6.4, 3.6) if sol else (6.0, 2.8))
    L, d = 5.0, (2.8 if sol else 2.0)
    plates_h(ax, 0, L, d, "+")
    plates_h(ax, 0, L, 0, "−")
    x0, y0 = -0.4 if not sol else 0.0, d / 2
    if not sol:
        ax.add_patch(Circle((x0, y0), 0.16, fc=FILL, ec=INK, lw=1.6, zorder=5))
        it(ax, x0 - 0.2, y0 - 0.15, "m", ha="right", va="top")
        force(ax, x0 + 0.16, y0, 0.75, 0, "$\\vec{v}$", lx=-0.3, ly=0.25, ha="center", va="bottom", color=INK,
              lw=1.8)
        wire(ax, (x0 + 0.95, y0), (L, y0), color=MUTED, lw=1.2, ls=(0, (5, 4)))
        finish(fig, ax, name)
        return
    arrow(ax, (x0, y0), (L + 0.5, y0), color=MUTED, lw=1.2, ms=12)
    it(ax, L + 0.45, y0 - 0.12, "x", va="top", color=MUTED)
    arrow(ax, (x0, y0), (x0, d + 0.9), color=MUTED, lw=1.2, ms=12)
    it(ax, x0 - 0.15, d + 0.85, "y", ha="right", color=MUTED)
    xs = [L * i / 60 for i in range(61)]
    ax.plot(xs, [y0 + 0.85 * (x / L) ** 2 for x in xs], color=ACCENT, lw=LW, zorder=4)
    ax.add_patch(Circle((x0, y0), 0.15, fc=FILL, ec=INK, lw=1.6, zorder=5))
    it(ax, x0 - 0.25, y0 - 0.1, "m", ha="right", va="top")
    force(ax, x0 + 0.15, y0, 0.7, 0, "$\\vec{v}$", lx=-0.3, ly=-0.12, ha="center", va="top", color=INK, lw=1.8)
    force(ax, x0 + 0.02, y0 + 0.15, 0, 0.6, "$\\vec{F}_{эл}$", lx=0.1, ly=-0.12, color=ACCENT)
    force(ax, 1.1, y0 + 0.1, 0, 0.55, "$\\vec{a}$", lx=0.1, ly=-0.12, color=INK, lw=1.8)
    force(ax, 2.4, d - 0.11, 0, -0.9, "$\\vec{E}$", lx=0.1, ly=0.3, color=INK, lw=1.6)
    wire(ax, (-0.9, d - 0.11), (0, d - 0.11), color=MUTED, lw=1.0, ls=(0, (4, 3)))
    wire(ax, (-0.9, 0.11), (0, 0.11), color=MUTED, lw=1.0, ls=(0, (4, 3)))
    dim(ax, (-0.75, 0.11), (-0.75, d - 0.11), "d", off=(-0.15, 0), ha="right", va="center")
    wire(ax, (0, -0.11), (0, -0.75), color=MUTED, lw=1.0, ls=(0, (4, 3)))
    wire(ax, (L, -0.11), (L, -0.75), color=MUTED, lw=1.0, ls=(0, (4, 3)))
    dim(ax, (0, -0.6), (L, -0.6), "L", off=(0, -0.1), va="top")
    finish(fig, ax, name)


deflect("t25_electron_deflection", False)
deflect("t25_dust_min_speed", False)
deflect("t25_electron_deflection_s0", True)
deflect("t25_dust_min_speed_s0", True)


def curved(name, sol):
    """Конденсатор с пластинами-дугами (центр справа сверху), источник частиц справа внизу."""
    fig, ax = canvas((6.4, 5.2))
    O = (3.0, 4.0)
    Rin, Rmid, Rout = 2.55, 3.0, 3.45
    for R in (Rin, Rout):
        ax.add_patch(Arc(O, 2 * R, 2 * R, theta1=180, theta2=270, color=MUTED, lw=6, zorder=3))
    ax.add_patch(Arc(O, 2 * Rmid, 2 * Rmid, theta1=180, theta2=270, color=INK, lw=1.2, ls=(0, (5, 4)), zorder=2))
    arrow(ax, (O[0] - Rmid, O[1]), (O[0] - Rmid, O[1] + 0.75), lw=1.4, ms=14)
    # источник частиц и вход в зазор
    ax.add_patch(Rectangle((4.2, 0.55), 1.4, 0.9, fc=METAL, ec=INK, lw=1.6, zorder=3))
    txt(ax, 4.9, 1.0, "И. Ч.", size=-1)
    arrow(ax, (4.15, 1.0), (3.35, 1.0), lw=1.6, ms=15)
    # провода к клеммам U: внутренняя пластина — «+», внешняя — «−»
    xi, xo = O[0] - Rin, O[0] - Rout
    wire(ax, (xi, O[1]), (xi, 5.1), (5.5, 5.1), lw=1.6)
    wire(ax, (xo, O[1]), (xo, 5.7), (5.5, 5.7), lw=1.6)
    for y, s in ((5.1, "+"), (5.7, "−")):
        term(ax, 5.6, y)
        txt(ax, 5.85, y, s, ha="left")
    it(ax, 6.2, 5.4, "U", ha="left")
    if not sol:
        a = math.radians(222)
        arrow(ax, O, (O[0] + Rmid * math.cos(a), O[1] + Rmid * math.sin(a)), lw=1.6, ms=15)
        it(ax, O[0] + 1.6 * math.cos(a) - 0.25, O[1] + 1.6 * math.sin(a) + 0.2, "R", ha="right", va="bottom")
        dot(ax, *O, r=0.06)
        finish(fig, ax, name)
        return
    dot(ax, *O, r=0.06)
    for deg in (188, 250, 264):
        a = math.radians(deg)
        txt(ax, O[0] + (Rin - 0.3) * math.cos(a), O[1] + (Rin - 0.3) * math.sin(a), "+", fontweight="bold")
    for deg in (188, 240, 262):
        a = math.radians(deg)
        txt(ax, O[0] + (Rout + 0.3) * math.cos(a), O[1] + (Rout + 0.3) * math.sin(a), "−", fontweight="bold")
    a = math.radians(215)
    e = (O[0] + Rmid * math.cos(a), O[1] + Rmid * math.sin(a))
    ax.add_patch(Circle(e, 0.12, fc=FILL, ec=INK, lw=1.4, zorder=6))
    wire(ax, O, e, color=MUTED, lw=1.0, ls=(0, (4, 3)))
    it(ax, O[0] + 1.6 * math.cos(a) - 0.1, O[1] + 1.6 * math.sin(a) + 0.18, "R", ha="right", va="bottom")
    t = (math.sin(a), -math.cos(a))           # касательная — по ходу движения (к выходу сверху)
    force(ax, e[0] - 0.1 * t[0], e[1] - 0.1 * t[1], 0.9 * t[0], 0.9 * t[1], "$\\vec{v}$", lx=-0.1, ly=0.05,
          ha="right", va="bottom", color=INK, lw=1.8)
    n_in = (-math.cos(a), -math.sin(a))      # к центру
    force(ax, e[0] + 0.12 * n_in[0], e[1] + 0.12 * n_in[1], 0.8 * n_in[0], 0.8 * n_in[1], "$\\vec{F}$", lx=0.1,
          ly=-0.15, ha="left", va="top", color=ACCENT)
    a2 = math.radians(229)
    e2 = (O[0] + (Rin + 0.08) * math.cos(a2), O[1] + (Rin + 0.08) * math.sin(a2))
    force(ax, e2[0], e2[1], 0.75 * math.cos(a2), 0.75 * math.sin(a2), "$\\vec{E}$", lx=0.15, ly=0.05,
          ha="left", va="center", color=INK, lw=1.6)
    finish(fig, ax, name)


curved("t25_curved_capacitor", False)
curved("t25_curved_capacitor_s0", True)

# Ион: разгон напряжением U, затем однородное поле B (к наблюдателю)
fig, ax = canvas((6.6, 3.0))
ax.add_patch(Rectangle((0, 0.6), 1.5, 1.1, fc=METAL, ec=INK, lw=1.6, zorder=3))
txt(ax, 0.75, 0.25, "Источник\nионов", size=-2, va="top")
for x in (1.95, 2.55):
    wire(ax, (x, 0.45), (x, 1.05), lw=2.6)
    wire(ax, (x, 1.25), (x, 1.85), lw=2.6)
    wire(ax, (x, 0.45), (x, 0.05), lw=1.4)
    term(ax, x, -0.05)
txt(ax, 1.95, -0.35, "+", va="top")
txt(ax, 2.55, -0.35, "−", va="top")
it(ax, 2.25, 0.25, "U")
arrow(ax, (1.55, 1.15), (3.45, 1.15), lw=1.8, ms=16)
wire(ax, (3.5, -0.1), (3.5, 2.3), color=MUTED, lw=1.2, ls=(0, (2, 3)))
for i in range(3):
    for j in range(3):
        odot(ax, 3.95 + 0.6 * i, 0.4 + 0.75 * j)
it(ax, 5.75, 1.9, "$\\vec{B}$", ha="left")
finish(fig, ax, "t25_ion_magnetic")


def ohm(name, sol):
    """Источник (ℰ, r) с вольтметром, амперметр, ключ K, реостат R с ползунком."""
    fig, ax = canvas((5.4, 4.0))
    wire(ax, (0, 0.6), (0, 3), (1.7, 3))
    meter(ax, 2.0, 3, "A")
    wire(ax, (2.3, 3), (3.1, 3))
    dot(ax, 3.1, 3, r=0.06)
    dot(ax, 3.8, 3, r=0.06)
    if sol:
        wire(ax, (3.1, 3), (3.8, 3))
    else:
        wire(ax, (3.1, 3), (3.68, 3.35))
    it(ax, 3.45, 2.75, "K", va="top")
    wire(ax, (3.8, 3), (4.8, 3), (4.8, 1.5), (3.6, 1.5), (3.6, 1.15))
    arrow(ax, (3.6, 1.2), (3.6, 0.82), lw=1.6, ms=15)
    resistor(ax, 3.6, 0.6, w=1.1, h=0.42, fc=METAL)
    it(ax, 3.6, 0.2, "R", va="top")
    wire(ax, (0, 0.6), (0.92, 0.6))
    battery(ax, 1.0, 0.6, plus="right")
    wire(ax, (1.08, 0.6), (3.05, 0.6))
    for x in (0.4, 1.6):
        dot(ax, x, 0.6)
    wire(ax, (0.4, 0.6), (0.4, -0.4), (0.7, -0.4))
    meter(ax, 1.0, -0.4, "V")
    wire(ax, (1.3, -0.4), (1.6, -0.4), (1.6, 0.6))
    if sol:
        it(ax, -0.2, 1.0, "ℰ, r", ha="right")
        txt(ax, 0.8, 1.0, "−", va="bottom")
        txt(ax, 1.2, 1.0, "+", va="bottom")
        for p1, p2, lx, ly in (((2.1, 0.6), (2.5, 0.6), 0, 0.2), ((4.1, 1.5), (4.4, 1.5), 0, 0.2),
                               ((3.0, 3), (2.6, 3), 0, 0.22), ((0, 2.0), (0, 1.6), -0.22, 0)):
            arrow(ax, p1, p2, color=ACCENT, lw=0, ms=18)
            it(ax, (p1[0] + p2[0]) / 2 + lx, (p1[1] + p2[1]) / 2 + ly, "I", size=0)
    else:
        it(ax, 0.75, 1.05, "ℰ, r", ha="right", va="bottom")
    finish(fig, ax, name)


ohm("t25_ohm_full_graph", False)
ohm("t25_ohm_full_graph_s0", True)


def burnt(name, sol):
    """(R₁ ∥ R₂) последовательно с (R₃ ∥ R₄); в решении R₂ перегорел."""
    fig, ax = canvas((5.0, 3.0))
    yt, yb = 1.6, 0.6
    wire(ax, (0.6, yt), (0.6, yb) if not sol else (0.6, yt))
    wire(ax, (0.6, yt), (1.0, yt))
    resistor(ax, 1.55, yt, fc=METAL)
    wire(ax, (2.1, yt), (2.9, yt))
    resistor(ax, 3.45, yt, fc=METAL)
    wire(ax, (4.0, yt), (4.4, yt), (4.4, yb), (4.0, yb))
    resistor(ax, 3.45, yb, fc=METAL)
    wire(ax, (2.9, yb), (2.5, yb), (2.5, yt))
    if not sol:
        wire(ax, (2.5, yb), (2.1, yb))
        resistor(ax, 1.55, yb, fc=METAL)
        wire(ax, (1.0, yb), (0.6, yb))
        it(ax, 1.55, yb - 0.3, "$R_2$", va="top")
        dot(ax, 0.6, (yt + yb) / 2)
        wire(ax, (0.6, (yt + yb) / 2), (0, (yt + yb) / 2), (0, -0.4), (2.41, -0.4))
        dot(ax, 2.5, yb)
    else:
        wire(ax, (0.6, yt), (0, yt), (0, -0.4), (2.41, -0.4))
    dot(ax, 2.5, yt)
    dot(ax, 4.4, (yt + yb) / 2)
    wire(ax, (4.4, (yt + yb) / 2), (5.0, (yt + yb) / 2), (5.0, -0.4), (2.59, -0.4))
    battery(ax, 2.5, -0.4)
    it(ax, 2.5, -0.85, "ℰ, r", va="top")
    it(ax, 1.55, yt + 0.3, "$R_1$", va="bottom")
    it(ax, 3.45, yt + 0.3, "$R_3$", va="bottom")
    it(ax, 3.45, yb - 0.3, "$R_4$", va="top")
    finish(fig, ax, name)


burnt("t25_burnt_resistor", False)
burnt("t25_burnt_resistor_s0", True)


def diode_fig(name, r1, with_diode):
    """A сверху, B снизу; ветвь R₁ (с диодом, пропускающим ток вверх — к A) и ветвь R₂."""
    fig, ax = canvas((4.0, 4.0))
    term(ax, 0, 3)
    term(ax, 0, 0)
    it(ax, -0.2, 3.15, "A", ha="right", va="bottom")
    it(ax, -0.2, -0.15, "B", ha="right", va="top")
    wire(ax, (0.09, 3), (3, 3), (3, 0), (0.09, 0))
    resistor(ax, 3, 1.5, vertical=True, fc=METAL)
    it(ax, 2.7, 1.5, "$R_2$", ha="right")
    if r1:
        dot(ax, 1.2, 3)
        dot(ax, 1.2, 0)
        if with_diode:
            wire(ax, (1.2, 3), (1.2, 2.5))
            diode(ax, 1.2, 2.35, "up", s=0.32)
            wire(ax, (1.2, 2.2), (1.2, 0))
        else:
            wire(ax, (1.2, 3), (1.2, 0))
        resistor(ax, 1.2, 1.2, vertical=True, fc=METAL)
        it(ax, 0.9, 1.2, "$R_1$", ha="right")
    finish(fig, ax, name)


diode_fig("t25_diode_circuit", True, True)
diode_fig("t25_diode_circuit_s0", False, False)
diode_fig("t25_diode_circuit_s1", True, False)


def key_cap(ax, x0, mode):
    """ℰ, r слева (+ сверху); R₁ и R₂ последовательно; конденсатор от средней точки —
    к ключу K (mode="key"), к верхнему проводу (mode="top") или к нижнему (mode="bottom")."""
    xk = x0 + 3.6
    wire(ax, (x0, 0), (x0, 1.91))
    battery(ax, x0, 2.0, vertical=True, plus="top")
    wire(ax, (x0, 2.09), (x0, 4), (x0 + 1.6 if mode == "bottom" else xk, 4))
    it(ax, x0 - 0.45, 2.35, "ℰ, r", ha="right", va="bottom")
    xr = x0 + 1.6
    dot(ax, xr, 4)
    dot(ax, xr, 2)
    dot(ax, xr, 0)
    wire(ax, (xr, 4), (xr, 0))
    resistor(ax, xr, 3.0, w=1.1, h=0.42, vertical=True, fc=METAL)
    resistor(ax, xr, 1.0, w=1.1, h=0.42, vertical=True, fc=METAL)
    it(ax, xr - 0.35, 3.0, "$R_1$", ha="right")
    it(ax, xr - 0.35, 1.0, "$R_2$", ha="right")
    wire(ax, (x0, 0), (xr if mode == "top" else xk, 0))
    wire(ax, (xr, 2), (xr + 0.8, 2))
    cap(ax, xr + 0.9, 2, h=0.6)
    it(ax, xr + 0.9, 1.55, "C", va="top")
    if mode == "key":
        wire(ax, (xr + 1.0, 2), (xk - 0.5, 2))
        dot(ax, xk - 0.5, 2, r=0.06)
        wire(ax, (xk - 0.5, 2), (xk - 0.02, 2.35))
        dot(ax, xk, 2.4, r=0.06)
        dot(ax, xk, 1.6, r=0.06)
        wire(ax, (xk, 2.4), (xk, 4))
        wire(ax, (xk, 1.6), (xk, 0))
        txt(ax, xk + 0.15, 2.45, "1", ha="left")
        txt(ax, xk + 0.15, 1.55, "2", ha="left")
        it(ax, xk - 0.55, 2.35, "K", ha="right", va="bottom")
    elif mode == "top":
        wire(ax, (xr + 1.0, 2), (xk, 2), (xk, 4))
    else:
        wire(ax, (xr + 1.0, 2), (xk, 2), (xk, 0))


fig, ax = canvas((4.6, 4.4))
key_cap(ax, 0, "key")
finish(fig, ax, "t25_key_capacitor_charge")

fig, ax = canvas((8.6, 4.8))
key_cap(ax, 0, "top")
key_cap(ax, 5.2, "bottom")
txt(ax, 1.8, -0.5, "Рис. а", va="top")
txt(ax, 7.0, -0.5, "Рис. б", va="top")
finish(fig, ax, "t25_key_capacitor_charge_s0")

# Источник и реостат
fig, ax = canvas((3.8, 2.6))
battery(ax, 0, 1.0, vertical=True, plus="top")
it(ax, -0.45, 1.3, "ℰ, r", ha="right", va="bottom")
wire(ax, (0, 1.09), (0, 2.0), (1.6, 2.0), (1.6, 1.45), (1.85, 1.45))
arrow(ax, (1.8, 1.45), (2.08, 1.45), lw=1.6, ms=15)
resistor(ax, 2.3, 1.0, w=1.3, h=0.4, vertical=True, fc=METAL)
wire(ax, (2.3, 0.35), (2.3, 0), (0, 0), (0, 0.91))
it(ax, 2.75, 1.0, "R", ha="left")
finish(fig, ax, "t25_rheostat_equal_power")

# ВАХ лампы: через (6 В; 1,4 А) и (12 В; 2 А)
P_EXP = math.log(2 / 1.4) / math.log(2)
A_COEF = 2 / 12 ** P_EXP
p = Plot((0, 12), (0, 2.0), size=(5.4, 6.0), grid_x=rng(0, 12, 2), grid_y=rng(0, 2.0, 0.2), aspect="auto")
p.axes("U, В", "I, А")
p.xticks([2, 4, 6, 8, 10, 12])
p.yticks(rng(0.2, 2.0, 0.2), [_num(v) if True else "" for v in rng(0.2, 2.0, 0.2)])
p.curve(lambda u: A_COEF * u ** P_EXP, 0, 12)
p.finish(out("t25_lamp_vac"))

# Проекция индукции на перпендикуляр к рамке: 0,6 → −0,4 Тл за 4 с, затем до 0,2 Тл к 10 с
p = Plot((0, 10), (-0.4, 0.6), size=(6.0, 4.6), grid_x=rng(0, 10, 2), grid_y=rng(-0.4, 0.6, 0.2), aspect="auto")
p.axes("t, с", "Bₙ, Тл", yneg=-0.5)
p.xticks([2, 4, 6, 8, 10])
p.yticks([-0.4, -0.2, 0.2, 0.4, 0.6], ["−0,4", "−0,2", "0,2", "0,4", "0,6"])
p.line([(0, 0.6), (4, -0.4), (10, 0.2)])
for q in ((0, 0.6), (4, -0.4), (10, 0.2)):
    p.point(*q)
p.finish(out("t25_frame_heat"))

# Кольцо с конденсатором в разрыве; поле от наблюдателя
fig, ax = canvas((4.2, 3.8))
R = 1.4
ax.add_patch(Arc((0, 0), 2 * R, 2 * R, theta1=20, theta2=340, color=INK, lw=LW))
e1 = (R * math.cos(math.radians(20)), R * math.sin(math.radians(20)))
wire(ax, e1, (1.75, e1[1]), (1.75, 0.09))
wire(ax, (e1[0], -e1[1]), (1.75, -e1[1]), (1.75, -0.09))
cap(ax, 1.75, 0, h=0.6, vertical_plates=False, gap=0.18)
it(ax, 2.15, 0.15, "C", ha="left")
a = math.radians(65)
arrow(ax, (-R * math.cos(a), -R * math.sin(a)), (R * math.cos(a), R * math.sin(a)), color=MUTED, lw=1.3, ms=13,
      style="<|-|>")
it(ax, -0.3, 0.25, "D", color=MUTED)
cross(ax, -1.2, 1.55)
it(ax, -1.5, 1.55, "$\\vec{B}$", ha="right")
finish(fig, ax, "t25_ring_capacitor")


def b_lines(ax, xs, y1, y2):
    for x in xs:
        arrow(ax, (x, y1), (x, y2), color=ACCENT, lw=1.3, ms=13)


# Проводник на двух пружинах в вертикальном поле: вид спереди и вид сбоку
fig, ax = canvas((8.6, 4.4))
b_lines(ax, [-0.4, 1.2, 2.7, 4.3], 3.9, 0.3)
hatch_line(ax, 0, 4.0, 3.9, 4.0, side=1)
for x in (0.3, 3.6):
    spring2(ax, (x, 4.0), (x, 2.55), coils=6)
ax.add_patch(Rectangle((0.1, 2.25), 3.7, 0.3, fc=METAL, ec=INK, lw=1.6, zorder=4))
arrow(ax, (1.4, 2.4), (2.4, 2.4), lw=1.6, ms=15, z=6)
it(ax, 1.9, 2.65, "I", va="bottom")
dim(ax, (0.1, 1.85), (3.8, 1.85), "L", off=(0, -0.1), va="top")
it(ax, 4.45, 0.6, "$\\vec{B}$", ha="left")
txt(ax, 1.95, -0.2, "Вид спереди", va="top", size=-1)
X0 = 6.6
b_lines(ax, [X0 + 1.0, X0 + 1.8], 3.9, 0.3)
hatch_line(ax, X0 - 0.6, 4.0, X0 + 0.6, 4.0, side=1)
spring2(ax, (X0, 4.0), (X0, 2.55), coils=6, color=MUTED, ls=(0, (3, 2)), lw=1.2)
ax.add_patch(Circle((X0, 2.4), 0.15, fc="white", ec=MUTED, lw=1.2, ls=(0, (3, 2)), zorder=3))
al = math.radians(45)
end = (X0 - 1.7 * math.sin(al), 4.0 - 1.7 * math.cos(al))
spring2(ax, (X0, 4.0), end, coils=6)
cross(ax, end[0] - 0.12, end[1] - 0.12, r=0.17)
it(ax, end[0] - 0.12, end[1] - 0.45, "I", va="top")
ax.add_patch(Arc((X0, 4.0), 1.6, 1.6, theta1=225, theta2=270, color=INK, lw=1.3))
it(ax, X0 - 0.38, 2.95, "α", size=0)
txt(ax, X0, -0.2, "Вид сбоку", va="top", size=-1)
finish(fig, ax, "t25_conductor_springs")

# Решение: силы на проводник (вид сбоку)
fig, ax = canvas((4.8, 3.8))
hatch_line(ax, 1.0, 3.0, 2.4, 3.0, side=1)
X0 = 1.7
wire(ax, (X0, 3.0), (X0, 1.6), color=MUTED, lw=1.0, ls=(0, (4, 3)))
end = (X0 - 2.0 * math.sin(al), 3.0 - 2.0 * math.cos(al))
wire(ax, (X0, 3.0), (X0, 1.0), color=MUTED, lw=1.0, ls=(0, (4, 3)))
spring2(ax, (X0, 3.0), end, coils=6)
ax.add_patch(Arc((X0, 3.0), 1.5, 1.5, theta1=225, theta2=270, color=INK, lw=1.3))
it(ax, X0 - 0.3, 2.05, "α", size=0)
cross(ax, *end, r=0.15)
it(ax, end[0] + 0.25, end[1] - 0.1, "I", ha="left", va="top")
force(ax, end[0] + 0.1, end[1] + 0.1, 0.55, 0.55, None, color=ACCENT)
txt(ax, end[0] + 0.35, end[1] + 0.75, "$\\vec{F}_{упр}$", ha="right", va="bottom", size=1)
force(ax, end[0] - 0.15, end[1], -1.0, 0, "$\\vec{F}_{A}$", lx=-0.1, ly=0.0, ha="right", va="center",
      color=ACCENT)
force(ax, end[0], end[1] - 0.15, 0, -0.8, "$m\\vec{g}$", lx=0.1, ly=0.1, color=ACCENT)
arrow(ax, (end[0] - 1.0, end[1] - 1.3), (end[0] - 1.6, end[1] - 1.3), color=MUTED, lw=1.2, ms=12)
it(ax, end[0] - 1.6, end[1] - 1.12, "x", va="bottom", color=MUTED)
arrow(ax, (end[0] - 1.0, end[1] - 1.3), (end[0] - 1.0, end[1] - 1.9), color=MUTED, lw=1.2, ms=12)
it(ax, end[0] - 0.85, end[1] - 1.85, "y", ha="left", color=MUTED)
force(ax, 3.4, 2.8, 0, -1.2, "$\\vec{B}$", lx=0.1, ly=0.3, color=INK, lw=1.6)
finish(fig, ax, "t25_conductor_springs_s0")

# Стержень на двух нитях в вертикальном поле (в перспективе); пунктир — отклонённое положение
fig, ax = canvas((4.8, 4.4))
A1, A2 = (0.0, 3.0), (2.6, 3.6)
wire(ax, (A1[0] - 0.2, A1[1] - 0.05), (A2[0] + 0.2, A2[1] + 0.05), lw=6, color=MUTED)
B1, B2 = (A1[0], A1[1] - 3.0), (A2[0], A2[1] - 3.0)
wire(ax, A1, B1, lw=1.8)
wire(ax, A2, B2, lw=1.8)
wire(ax, B1, B2, lw=5, color=INK)
arrow(ax, (B1[0] + 0.7, B1[1] + 0.16), (B1[0] + 1.6, B1[1] + 0.37), lw=1.6, ms=15)
it(ax, B1[0] + 1.1, B1[1] + 0.45, "I", va="bottom")
it(ax, B1[0] + 0.35, B1[1] - 0.12, "l", va="top")
sh = (0.9, -0.3)
C1, C2 = (B1[0] + sh[0], B1[1] + sh[1] + 0.1), (B2[0] + sh[0], B2[1] + sh[1] + 0.1)
wire(ax, A1, C1, lw=1.5, ls=(0, (4, 3)))
wire(ax, A2, C2, lw=1.2, ls=(0, (4, 3)), color=MUTED)
wire(ax, C1, C2, lw=2.2, ls=(0, (4, 3)))
ax.add_patch(Arc(A1, 1.4, 1.4, theta1=270, theta2=270 + math.degrees(math.atan2(sh[0], 3.0 - sh[1] - 0.1)),
                 color=INK, lw=1.3))
it(ax, A1[0] + 0.12, A1[1] - 0.95, "φ", size=0)
it(ax, A2[0] + 0.75, A2[1] - 1.4, "L", ha="left")
force(ax, 1.3, 2.8, 0, -0.9, "$\\vec{B}$", lx=0.1, ly=0.3, color=ACCENT, lw=2.0)
finish(fig, ax, "t25_rod_current_pulse")

# Решение: силы во время импульса тока (вид сбоку) и подъём стержня как маятника
fig, ax = canvas((7.0, 3.8))
hatch_line(ax, -0.5, 3.0, 0.5, 3.0, side=1)
wire(ax, (0, 3.0), (0, 1.2), lw=1.6)
ax.add_patch(Circle((0, 1.0), 0.2, fc="white", ec=INK, lw=1.6, zorder=4))
force(ax, 0, 1.2, 0, 0.9, "$2\\vec{T}$", lx=-0.1, ly=-0.2, ha="right", color=ACCENT)
force(ax, 0.2, 1.0, 0.8, 0, "$\\vec{F}_{A}$", lx=0.1, ly=0.0, color=ACCENT)
force(ax, 0, 0.8, 0, -0.9, "$m\\vec{g}$", lx=0.1, ly=0.15, color=ACCENT)
arrow(ax, (-0.8, -0.4), (1.2, -0.4), color=MUTED, lw=1.2, ms=12)
it(ax, 1.25, -0.55, "x", ha="left", va="top", color=MUTED)
X0 = 3.8
hatch_line(ax, X0 - 0.5, 3.0, X0 + 0.5, 3.0, side=1)
wire(ax, (X0, 3.0), (X0, 1.2), lw=1.2, color=MUTED, ls=(0, (4, 3)))
ax.add_patch(Circle((X0, 1.0), 0.2, fc="white", ec=INK, lw=1.6, zorder=4))
am = math.radians(40)
P = (X0 + 2.0 * math.sin(am), 3.0 - 2.0 * math.cos(am))
wire(ax, (X0, 3.0), P, lw=1.6)
ax.add_patch(Circle(P, 0.2, fc="white", ec=INK, lw=1.6, zorder=4))
ax.add_patch(Arc((X0, 3.0), 4.0, 4.0, theta1=225, theta2=315, color=MUTED, lw=1.1, ls=(0, (4, 3))))
ax.add_patch(Arc((X0, 3.0), 1.0, 1.0, theta1=270, theta2=270 + 40, color=INK, lw=1.3))
it(ax, X0 + 0.25, 2.25, "$α_{max}$", size=-2)
it(ax, X0 + 1.0, 2.2, "L", ha="left", size=0)
force(ax, X0 + 0.2, 1.0, 0.8, 0, "$\\vec{v}_0$", lx=-0.2, ly=-0.3, ha="center", va="top", color=INK, lw=1.8)
finish(fig, ax, "t25_rod_current_pulse_s0")


def sliding(name, sol):
    """Вертикальные шины, проводник сверху, между шинами — резистор R и ниже конденсатор C; поле от нас."""
    fig, ax = canvas((4.4, 5.0))
    W = 3.0
    wire(ax, (0, 4.3), (0, 0), (1.41, 0))
    wire(ax, (W, 4.3), (W, 0), (1.59, 0))
    cap(ax, 1.5, 0, h=0.6)
    it(ax, 1.75, 0.3, "C", ha="left", va="bottom")
    dot(ax, 0, 1.4)
    dot(ax, W, 1.4)
    wire(ax, (0, 1.4), (W, 1.4))
    resistor(ax, 1.5, 1.4, w=1.1, h=0.4, fc=METAL)
    it(ax, 2.25, 1.7, "R", ha="left", va="bottom")
    ax.add_patch(Rectangle((-0.05, 3.45), W + 0.1, 0.25, fc=METAL, ec=INK, lw=1.6, zorder=4))
    cross(ax, 0.75 if sol else 0.9, 2.75)
    it(ax, 0.75 if sol else 0.9, 2.35, "$\\vec{B}$", va="top")
    if not sol:
        dim(ax, (0, 4.6), (W, 4.6), "l", off=(0, 0.1))
        wire(ax, (0, 4.3), (0, 4.75), color=MUTED, lw=1.0)
        wire(ax, (W, 4.3), (W, 4.75), color=MUTED, lw=1.0)
        finish(fig, ax, name)
        return
    cross(ax, 0.3, 2.75, color=ACCENT)
    it(ax, 0.3, 2.35, "$\\vec{B}_i$", va="top", color=ACCENT)
    force(ax, 1.5, 3.7, 0, 0.9, "$\\vec{F}_{A}$", lx=0.12, ly=-0.15, color=ACCENT)
    force(ax, 1.5, 3.45, 0, -0.9, "$m\\vec{g}$", lx=0.12, ly=0.15, color=ACCENT)
    dot(ax, 1.5, 3.575, r=0.06)
    arrow(ax, (0, 2.45), (0, 2.85), color=ACCENT, lw=0, ms=18)
    it(ax, -0.2, 2.65, "$I_i$", ha="right")
    arrow(ax, (W, 2.85), (W, 2.45), color=ACCENT, lw=0, ms=18)
    it(ax, W + 0.2, 2.65, "$I_i$", ha="left")
    finish(fig, ax, name)


sliding("t25_sliding_rod_capacitor", False)
sliding("t25_sliding_rod_capacitor_s0", True)

# Разрезанная линза. Масштаб: 1 ед. = 4 см. F = 5 см, d = 6 см, половины раздвинуты на r = 4 см.
K = 0.25
F_, D_, R_ = 5 * K, 6 * K, 4 * K
Fimg = 30 * K                    # f = dF/(d − F) = 30 см
H = R_ / 2


def half_lens(ax, y_cut, up, h=1.9, w=0.22):
    s = 1 if up else -1
    pts = [(w * math.cos(t), y_cut + s * h * math.sin(t)) for t in [math.pi * i / 40 for i in range(41)]]
    ax.add_patch(Polygon(pts, closed=True, fc=FILL, ec=INK, lw=1.6, zorder=4))


fig, ax = canvas((6.0, 4.4))
wire(ax, (-D_ - 0.6, 0), (2.4, 0), lw=1.4)
half_lens(ax, H, True)
half_lens(ax, -H, False)
star(ax, -D_, 0, "S", dx=0.0, dy=0.15, ha="center")
for y in (H, -H):
    wire(ax, (0.2, y), (1.6, y), color=MUTED, lw=1.0, ls=(0, (4, 3)))
dim(ax, (1.4, -H), (1.4, H), "r", off=(0.12, 0), ha="left", va="center")
wire(ax, (-D_, 0), (-D_, -2.3), color=MUTED, lw=1.0, ls=(0, (4, 3)))
wire(ax, (0, -2.0), (0, -2.3), color=MUTED, lw=1.0, ls=(0, (4, 3)))
dim(ax, (-D_, -2.2), (0, -2.2), "d", off=(0, 0.08))
finish(fig, ax, "t25_split_lens")


def split_solution(name, full):
    k = 0.32
    F_, D_, Fimg, H = 5 * k, 6 * k, 30 * k, 2 * k
    fig, ax = canvas((8.4, 6.4))
    wire(ax, (-D_ - 0.6, 0), (Fimg + 0.8, 0), lw=1.4)
    for y in (H, -H):
        wire(ax, (-D_ - 0.6, y), (Fimg + 0.8, y), color=MUTED, lw=1.0, ls=(0, (4, 3)))
    half_v(ax, 0, H, 2.9)
    half_v(ax, 0, -H, -2.9)
    S = (-D_, 0)
    star(ax, *S, "S", dx=-0.12, dy=-0.15, ha="right", va="top")
    imgs = []
    for s in (1, -1):
        c = (0, s * H)                         # оптический центр половины
        yi = s * H + (0 - s * H) * (-Fimg / D_)  # изображение: увеличение −f/d относительно оси половины
        img = (Fimg, yi)
        imgs.append(img)
        ray(ax, S, (Fimg, yi + (0 if True else 0)), frac=0.3)
        if full:
            hit = (0, s * 2.5)
            ray(ax, S, hit, frac=0.55)
            ray(ax, hit, img, frac=0.5)
            for fx in (-F_, F_):
                ax.plot([fx, fx], [s * H - 0.07, s * H + 0.07], color=INK, lw=1.5)
            it(ax, F_ + 0.05, s * H - s * 0.12, "F", ha="left", va="top" if s > 0 else "bottom", size=-2)
    star(ax, *imgs[0], "S′", dx=0.15, dy=0.05, ha="left")
    star(ax, *imgs[1], "S″", dx=0.15, dy=-0.05, ha="left", va="top")
    if full:
        yd = imgs[1][1] - 0.5
        for x in (-D_, 0, Fimg):
            wire(ax, (x, yd - 0.15), (x, yd + 0.3 if x else -2.9), color=MUTED, lw=1.0, ls=(0, (4, 3)))
        dim(ax, (-D_, yd), (0, yd), "d", off=(0, 0.08))
        dim(ax, (0, yd), (Fimg, yd), "f", off=(0, 0.08))
        dim(ax, (Fimg + 0.5, imgs[1][1]), (Fimg + 0.5, imgs[0][1]), "l", off=(0.12, 0.6), ha="left", va="center")
        dim(ax, (Fimg * 0.55, -H), (Fimg * 0.55, H), "r", off=(0.12, 0), ha="left", va="center")
    else:
        dim(ax, (Fimg + 0.5, H), (Fimg + 0.5, imgs[0][1]), "h", off=(0.12, 0), ha="left", va="center")
        dim(ax, (-D_ - 0.35, 0), (-D_ - 0.35, H), "H", off=(-0.12, 0), ha="right", va="center")
    finish(fig, ax, name)


split_solution("t25_split_lens_s0", True)
split_solution("t25_split_lens_s1", False)


def triangle(name, sol):
    """Треугольник: прямой угол B на 2F, катет BA = c на оси (A ближе к линзе), угол при A — α."""
    k = 1.0
    fig, ax = canvas((7.6, 3.4) if not sol else (9.6, 4.0))
    xB, xA = -4 * k, -3.35 * k
    hC = (xA - xB) * math.tan(math.radians(60))
    right = 5.6 * k if sol else 4.0 * k
    wire(ax, (-4.6 * k, 0), (right, 0), lw=1.4)
    lens_v(ax, 0, -1.6, 1.6)
    for x, nm in ((-4 * k, "2F"), (-2 * k, "F"), (2 * k, "F")) + (((4 * k, "2F"),) if sol else ()):
        ax.plot([x, x], [-0.07, 0.07], color=INK, lw=1.5)
        if not (sol and x == 4 * k):
            it(ax, x - 0.05 if nm == "2F" else x, -0.15, nm, ha="right" if nm == "2F" else "center", va="top",
               size=-1)
    it(ax, 0.15, -0.15, "O", ha="left", va="top", size=-1)
    ax.add_patch(Polygon([(xB, 0), (xA, 0), (xB, hC)], fc=FILL, ec=INK, lw=1.8, zorder=4))
    ax.add_patch(Arc((xA, 0), 0.6, 0.6, theta1=120, theta2=180, color=INK, lw=1.3, zorder=5))
    it(ax, xA - 0.42, 0.18, "α", size=-1)
    it(ax, (xA + xB) / 2 + 0.05, -0.15, "c", ha="left", va="top", size=-1)
    if not sol:
        finish(fig, ax, name)
        return
    it(ax, xB - 0.1, 0.12, "B", ha="right", va="bottom", size=0)
    it(ax, xA + 0.1, 0.12, "A", ha="left", va="bottom", size=0)
    it(ax, xB - 0.1, hC, "C", ha="right", size=0)
    dA = -xA
    fA = dA * 2 / (dA - 2)
    xB2, xA2 = 4 * k, fA
    Cp = (xB2, -hC)
    ray(ax, (xB, hC), (0, hC), frac=0.5)
    ray(ax, (0, hC), Cp, frac=0.45)
    ray(ax, (xB, hC), Cp, frac=0.3)
    ax.add_patch(Polygon([(xB2, 0), (xA2, 0), Cp], fc=FILL, ec=INK, lw=1.8, zorder=4))
    ax.add_patch(Rectangle((xB2, -0.18), 0.18, 0.18, fc="none", ec=INK, lw=1.0, zorder=5))
    ang = math.degrees(math.atan2(-hC, xB2 - xA2)) % 360
    ax.add_patch(Arc((xA2, 0), 0.6, 0.6, theta1=180, theta2=ang, color=INK, lw=1.3, zorder=5))
    it(ax, xA2 - 0.45, -0.22, "β", size=-1)
    it(ax, xB2 - 0.1, 0.12, "B′", ha="right", va="bottom", size=0)
    it(ax, xB2 - 0.12, -0.12, "2F", ha="right", va="top", size=-1)
    it(ax, xA2 + 0.1, 0.12, "A′", ha="left", va="bottom", size=0)
    it(ax, Cp[0] + 0.12, Cp[1] - 0.05, "C′", ha="left", va="top", size=0)
    for x in (xA, xA2):
        wire(ax, (x, 0), (x, -1.9), color=MUTED, lw=1.0, ls=(0, (4, 3)))
    dim(ax, (xA, -1.75), (0, -1.75), "d", off=(0, 0.08))
    dim(ax, (0, -1.75), (xA2, -1.75), "f", off=(0, 0.08))
    finish(fig, ax, name)


triangle("t25_triangle_lens", False)
triangle("t25_triangle_lens_s0", True)
print("ok")
