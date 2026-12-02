"""Общие детали рисунков (с блока 5): провода, источники, лампы, диоды, ключи, электрометр, сосуды, силы."""
import math
import os

import matplotlib.pyplot as plt  # noqa: F401
from matplotlib.patches import Arc, Circle, Ellipse, Polygon, Rectangle  # noqa: F401
from style import ACCENT, FILL, FONT, INK, LW, MUTED, Circuit, canvas, save, vec  # noqa: F401

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "preview")
WATER = FILL
OIL = "#fde68a"
METAL = "#cbd5e1"


def out(name):
    return os.path.join(OUT, name + ".png")


def circ_on(ax):
    c = Circuit.__new__(Circuit)
    c.ax, c.fig = ax, ax.figure
    ax.set_aspect("equal")
    ax.axis("off")
    return c


def wire(ax, *pts, color=INK, lw=LW, ls="-", z=1):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, lw=lw, ls=ls, solid_capstyle="round", zorder=z)


def dot(ax, x, y, r=0.07, color=INK):
    ax.add_patch(Circle((x, y), r, fc=color, ec=color, zorder=6))


def term(ax, x, y):
    ax.add_patch(Circle((x, y), 0.09, fc="white", ec=INK, lw=1.8, zorder=6))


def arrow(ax, p1, p2, color=INK, lw=1.6, ms=16, style="-|>", z=5):
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], alpha=0)      # чтобы стрелка учитывалась в границах рисунка
    ax.annotate("", xy=p2, xytext=p1, arrowprops=dict(arrowstyle=style, color=color, lw=lw, mutation_scale=ms,
                                                      shrinkA=0, shrinkB=0), zorder=z)


def txt(ax, x, y, s, ha="center", va="center", size=0, **kw):
    kw.setdefault("zorder", 7)
    ax.text(x, y, s, ha=ha, va=va, fontsize=FONT + size, **kw)


def battery(ax, x, y, vertical=False, plus="left"):
    """Источник: длинная тонкая пластина — «+». plus: left/right (горизонтально) или top/bottom.
    Провода подводить к x ± 0.09 (или y ± 0.09)."""
    s = -1 if plus in ("left", "bottom") else 1
    if vertical:
        ax.plot([x - 0.36, x + 0.36], [y + s * 0.08] * 2, color=INK, lw=LW, zorder=3)
        ax.plot([x - 0.18, x + 0.18], [y - s * 0.08] * 2, color=INK, lw=LW * 2.4, zorder=3)
    else:
        ax.plot([x + s * 0.08] * 2, [y - 0.36, y + 0.36], color=INK, lw=LW, zorder=3)
        ax.plot([x - s * 0.08] * 2, [y - 0.18, y + 0.18], color=INK, lw=LW * 2.4, zorder=3)


def resistor(ax, x, y, w=1.1, h=0.4, vertical=False, fc="white"):
    if vertical:
        w, h = h, w
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc=fc, ec=INK, lw=LW, zorder=3))


def lamp(ax, x, y, r=0.3):
    ax.add_patch(Circle((x, y), r, fc="white", ec=INK, lw=LW, zorder=3))
    d = r * 0.707
    for s in (1, -1):
        ax.plot([x - d, x + d], [y - s * d, y + s * d], color=INK, lw=1.6, zorder=4)


def meter(ax, x, y, letter, r=0.3):
    ax.add_patch(Circle((x, y), r, fc="white", ec=INK, lw=LW, zorder=3))
    txt(ax, x, y, letter, size=1)


def diode(ax, x, y, direction="down", s=0.28):
    """Диод: треугольник указывает направление, в котором ток проходит."""
    d = {"down": (0, -1), "up": (0, 1), "right": (1, 0), "left": (-1, 0)}[direction]
    px, py = -d[1], d[0]
    tip = (x + d[0] * s * 0.5, y + d[1] * s * 0.5)
    base = (x - d[0] * s * 0.5, y - d[1] * s * 0.5)
    tri = [(base[0] + px * s * 0.6, base[1] + py * s * 0.6), (base[0] - px * s * 0.6, base[1] - py * s * 0.6), tip]
    ax.add_patch(Polygon(tri, fc="white", ec=INK, lw=LW, zorder=3))
    ax.plot([tip[0] + px * s * 0.6, tip[0] - px * s * 0.6], [tip[1] + py * s * 0.6, tip[1] - py * s * 0.6],
            color=INK, lw=LW, zorder=3)


def cap(ax, x, y, gap=0.2, h=0.7, vertical_plates=True):
    if vertical_plates:
        for dx in (-gap / 2, gap / 2):
            ax.plot([x + dx] * 2, [y - h / 2, y + h / 2], color=INK, lw=LW + 0.8, zorder=3)
    else:
        for dy in (-gap / 2, gap / 2):
            ax.plot([x - h / 2, x + h / 2], [y + dy] * 2, color=INK, lw=LW + 0.8, zorder=3)


def coil(ax, x1, x2, y, n=4):
    w = (x2 - x1) / n
    for i in range(n):
        ax.add_patch(Arc((x1 + w * (i + 0.5), y), w, w * 1.5, theta1=0, theta2=180, color=INK, lw=LW))


def slider(ax, x, y_from, y_to):
    arrow(ax, (x, y_from), (x, y_to), lw=1.6, ms=15)


def hatch_line(ax, x1, y1, x2, y2, side=1, step=0.22, L=0.2, lw=1.1, trim=False):
    """Линия опоры с косой штриховкой (side=1 — штрихи с левой стороны направления x1→x2)."""
    ax.plot([x1, x2], [y1, y2], color=INK, lw=LW, zorder=2)
    n = max(1, int(math.hypot(x2 - x1, y2 - y1) / step))
    ux, uy = (x2 - x1) / math.hypot(x2 - x1, y2 - y1), (y2 - y1) / math.hypot(x2 - x1, y2 - y1)
    nx, ny = -uy * side, ux * side
    for i in range(1 if trim else 0, n if trim else n + 1):
        px, py = x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n
        ax.plot([px, px + (nx - ux) * L * 0.7], [py, py + (ny - uy) * L * 0.7], color=INK, lw=lw, zorder=1)


def force(ax, x, y, dx, dy, label=None, lx=0.08, ly=0.0, ha="left", va="center", color=INK, lw=2.2):
    ax.plot([x, x + dx], [y, y + dy], alpha=0)
    vec(ax, x, y, x + dx, y + dy, color=color, lw=lw)
    if label:
        txt(ax, x + dx + lx, y + dy + ly, label, ha=ha, va=va, size=1)


def dim(ax, p1, p2, label, off=(0, 0.15), ha="center", va="bottom", color=MUTED):
    arrow(ax, p1, p2, color=color, lw=1.2, ms=11, style="<|-|>")
    txt(ax, (p1[0] + p2[0]) / 2 + off[0], (p1[1] + p2[1]) / 2 + off[1], label, ha=ha, va=va, style="italic")


def electrometer(ax, x, y, angle=0, num=None):
    """Электрометр: корпус-круг, стержень с шаром, стрелка (angle — отклонение от вертикали, градусы)."""
    ax.add_patch(Circle((x, y), 0.72, fc="#f8fafc", ec=INK, lw=LW, zorder=2))
    for k in range(9):
        a = math.radians(200 + k * 6)
        ax.plot([x + 0.5 * math.cos(a), x + 0.6 * math.cos(a)], [y + 0.5 * math.sin(a), y + 0.6 * math.sin(a)],
                color=INK, lw=1.0, zorder=3)
    wire(ax, (x, y + 0.72), (x, y + 1.05), lw=2.4, z=3)
    ax.add_patch(Circle((x, y + 1.25), 0.22, fc="white", ec=INK, lw=LW, zorder=4))
    wire(ax, (x, y - 0.35), (x, y + 0.72), lw=1.4, z=3)
    a = math.radians(angle)
    ax.plot([x - 0.55 * math.sin(a), x + 0.55 * math.sin(a)], [y - 0.55 * math.cos(a), y + 0.55 * math.cos(a)],
            color=ACCENT, lw=2.4, zorder=4)
    dot(ax, x, y, r=0.05)
    wire(ax, (x, y - 0.72), (x, y - 1.15), lw=4, z=2)
    wire(ax, (x - 0.55, y - 1.15), (x + 0.55, y - 1.15), lw=4, z=2)
    if num:
        txt(ax, x, y - 1.45, num, va="top", size=1)


def vessel(ax, x1, x2, y0, top, level, fc=WATER, lw=LW + 1.2):
    ax.add_patch(Rectangle((x1, y0), x2 - x1, level - y0, fc=fc, ec="none", zorder=0))
    wire(ax, (x1, top), (x1, y0), (x2, y0), (x2, top), lw=lw, color="#64748b", z=2)


def finish(fig, ax, name, pad=0.35):
    ax.relim()
    ax.autoscale_view()
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    ax.set_xlim(x0 - pad, x1 + pad)
    ax.set_ylim(y0 - pad, y1 + pad)
    save(fig, out(name))
