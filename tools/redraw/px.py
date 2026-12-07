"""Рисование в пикселях оригинала (ось y вниз): ровные стыки, стрелки точно в точку, подписи без наложений.

Холст: fig, ax = new(w, h) — координаты как в оригинале шириной w. Для широких оригиналов (w > 1687)
масштаб подбирается так, чтобы линии и шрифты были такими же, как на картинках шириной 1687.
"""
import math

from matplotlib.patches import Arc, Circle, Ellipse, FancyArrowPatch, Polygon

import devices as dv
from style import ACCENT, FILL, FONT, MUTED

D = dv.DARK
BLUE = ACCENT
FILLC = FILL
GREY = MUTED
LW = 2.2


def new(box, k=1.0, pad=30):
    """Холст по рамке box = (x0, y0, x1, y1) в пикселях оригинала (+ поля pad).
    k > 1 — оригинал нарисован крупнее обычного: линии и шрифты увеличиваются в k раз относительно пикселей."""
    import matplotlib.pyplot as plt
    x0, y0, x1, y1 = box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad
    scale = 150 * k
    fig, ax = plt.subplots(figsize=((x1 - x0) / scale, (y1 - y0) / scale))
    fig.subplots_adjust(0, 0, 1, 1)
    fig._px = True
    fig._box = (x0, y0, x1, y1)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y1, y0)
    ax.set_aspect("equal")
    ax.axis("off")
    ax._k = k
    return fig, ax


def _k(ax):
    return getattr(ax, "_k", 1.0)


def line(ax, pts, color=D, lw=LW, ls="-", z=2, cap="round"):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, lw=lw, ls=ls, zorder=z, solid_capstyle=cap, solid_joinstyle="round",
            dash_capstyle="butt")


def dash(ax, pts, color=GREY, lw=1.8, z=1, on=7, off=5):
    k = _k(ax)
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, lw=lw, ls=(0, (on, off)), zorder=z, dash_capstyle="butt",
            solid_joinstyle="round")


def arrow(ax, p0, p1, color=D, lw=2.4, ms=20, z=6, style="-|>"):
    """Стрелка из p0 в p1; остриё ровно в p1."""
    a = FancyArrowPatch(p0, p1, arrowstyle=style, color=color, lw=lw, mutation_scale=ms, shrinkA=0, shrinkB=0,
                        zorder=z, joinstyle="miter", capstyle="butt")
    ax.add_patch(a)
    return a


def vec(ax, p0, d, L, label=None, at=None, color=D, fs=None, lw=2.4, ms=20, z=6, ha="center", va="center"):
    """Вектор из p0 в направлении d (градусы, 0 — вправо, 90 — вверх) длиной L; подпись в точке at."""
    a = math.radians(d)
    p1 = (p0[0] + L * math.cos(a), p0[1] - L * math.sin(a))
    arrow(ax, p0, p1, color=color, lw=lw, ms=ms, z=z)
    if label is not None and at is not None:
        tx(ax, at, label, fs=fs, color=color, ha=ha, va=va)
    return p1


def tx(ax, at, s, fs=None, color=D, ha="center", va="center", z=8, **kw):
    ax.text(at[0], at[1], s, ha=ha, va=va, fontsize=FONT + 8 if fs is None else fs, color=color, zorder=z, **kw)


def dot(ax, p, r=6, color=D, z=7):
    ax.add_patch(Circle(p, r, fc=color, ec="none", zorder=z))


def ball(ax, c, r, fc=FILLC, ec=D, lw=LW, z=5, ls="-"):
    ax.add_patch(Circle(c, r, fc=fc, ec=ec, lw=lw, zorder=z, ls=ls))


def poly(ax, pts, fc=FILLC, ec=D, lw=LW, z=3, closed=True):
    ax.add_patch(Polygon(pts, closed=closed, fc=fc, ec=ec, lw=lw, zorder=z, joinstyle="round"))


def rect(ax, x, y, w, h, fc=FILLC, ec=D, lw=LW, z=3):
    poly(ax, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], fc=fc, ec=ec, lw=lw, z=z)


def rrect(ax, c, w, h, ang, fc=FILLC, ec=D, lw=LW, z=3):
    """Прямоугольник с центром c, повёрнутый на ang градусов (против часовой на экране)."""
    a = math.radians(ang)
    ux, uy = math.cos(a), -math.sin(a)
    vx, vy = -uy, ux                       # «вниз» по экрану относительно бруска
    pts = []
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        pts.append((c[0] + sx * w / 2 * ux + sy * h / 2 * vx, c[1] + sx * w / 2 * uy + sy * h / 2 * vy))
    poly(ax, pts, fc=fc, ec=ec, lw=lw, z=z)
    return pts


def hatch(ax, x0, x1, y, below=True, step=16, L=16, lw=LW, hlw=1.6, color=D, z=2, slant=1.0):
    """Опора: линия y от x0 до x1 и штрихи (снизу — below=True, сверху — False), все внутри отрезка."""
    line(ax, [(x0, y), (x1, y)], color=color, lw=lw, z=z, cap="butt")
    s = 1 if below else -1
    x = x0 + L * slant + 1                    # штрих идёт влево — начинаем так, чтобы не вылезал за край
    while x <= x1 - 1:
        ax.plot([x, x - L * slant], [y, y + s * L], color=color, lw=hlw, zorder=z, solid_capstyle="butt")
        x += step


def vhatch(ax, x, y0, y1, left=False, step=16, L=16, lw=LW, hlw=1.6, color=D, z=2):
    """Вертикальная стенка x от y0 до y1 со штрихами справа (или слева)."""
    line(ax, [(x, y0), (x, y1)], color=color, lw=lw, z=z, cap="butt")
    s = -1 if left else 1
    y = y0 + 1
    while y <= y1 - L - 1:
        ax.plot([x, x + s * L], [y, y + L], color=color, lw=hlw, zorder=z, solid_capstyle="butt")
        y += step


def hatch_seg(ax, p0, p1, side=1, step=16, L=16, lw=LW, hlw=1.6, color=D, z=2):
    """Наклонная опора p0–p1 со штрихами по одну сторону (side=±1), штрихи под 45° к линии."""
    line(ax, [p0, p1], color=color, lw=lw, z=z, cap="butt")
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    nx, ny = -uy * side, ux * side
    t = L / 1.414 + 1
    while t <= n - 1:
        x, y = p0[0] + ux * t, p0[1] + uy * t
        ax.plot([x, x + (nx - ux) * L / 1.414], [y, y + (ny - uy) * L / 1.414], color=color, lw=hlw, zorder=z,
                solid_capstyle="butt")
        t += step


def angle(ax, c, r, a1, a2, color=D, lw=1.8, z=4):
    """Дуга угла от a1 до a2 (градусы, как в математике: 0 — вправо, против часовой)."""
    ax.add_patch(Arc(c, 2 * r, 2 * r, theta1=-a2, theta2=-a1, color=color, lw=lw, zorder=z))


def right_angle(ax, c, d1, d2, s=16, color=D, lw=1.6, z=4):
    """Значок прямого угла в точке c между направлениями d1, d2 (градусы)."""
    a1, a2 = math.radians(d1), math.radians(d2)
    p1 = (c[0] + s * math.cos(a1), c[1] - s * math.sin(a1))
    p2 = (c[0] + s * math.cos(a2), c[1] - s * math.sin(a2))
    p3 = (p1[0] + p2[0] - c[0], p1[1] + p2[1] - c[1])
    line(ax, [p1, p3, p2], color=color, lw=lw, z=z, cap="butt")


def dim(ax, p0, p1, label=None, at=None, color=D, fs=None, lw=1.8, ms=16):
    arrow(ax, p0, p1, color=color, lw=lw, ms=ms, style="<|-|>", z=4)
    if label is not None:
        tx(ax, at, label, fs=fs, color=color)


def ellipse(ax, c, w, h, fc="none", ec=D, lw=LW, z=3, ls="-"):
    ax.add_patch(Ellipse(c, w, h, fc=fc, ec=ec, lw=lw, zorder=z, ls=ls))


def ceiling(ax, x0, x1, y, **kw):
    hatch(ax, x0, x1, y, below=False, **kw)


def spring(ax, p0, p1, coils=8, amp=12, lead=14, lw=1.8, color=D, z=3):
    """Пружина-зигзаг от p0 до p1 с прямыми выводами lead."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    nx, ny = -uy, ux
    pts = [p0, (p0[0] + ux * lead, p0[1] + uy * lead)]
    body = n - 2 * lead
    m = coils * 2
    for i in range(1, m):
        t = lead + body * i / m
        s = amp if i % 2 else -amp
        pts.append((p0[0] + ux * t + nx * s, p0[1] + uy * t + ny * s))
    pts += [(p1[0] - ux * lead, p1[1] - uy * lead), p1]
    line(ax, pts, color=color, lw=lw, z=z)
